"""An account's three wallet files: what the host grants it on the box's keys, the keys it holds,
and what its sends were charged.

None holds a balance: what the coupon has left is a fold of the charges
(`store/account_spend.py::account_bill`), never a counter beside them.
"""

import os
from collections.abc import Mapping, Sequence
from pathlib import Path

from pydantic import Field, SecretStr

from promptpotter.config.paths import jobs_dir, short_form
from promptpotter.domain.money_fold import Claimants, Money
from promptpotter.domain.records.money import (
    BankedSpend,
    Bill,
    CallPrice,
    ChargeLine,
    Granted,
    Hold,
    Refund,
    Release,
    ReplayMetered,
)
from promptpotter.domain.spend import Budget, KeySource
from promptpotter.domain.strict_model import FrozenModel, filed_dump, filed_json
from promptpotter.infrastructure.holders import hold_released
from promptpotter.infrastructure.identity import sealing
from promptpotter.infrastructure.store.doc import Doc
from promptpotter.infrastructure.store.io import unlink_robust, write_json, write_lock
from promptpotter.infrastructure.store.read_model import LedgerIndex, Log, money_on, read_file
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import FileKind, FileUnreadableError

GRANT_FILE = "grant.json"
API_KEYS_FILE = "api_keys.json"
CHARGES_FILE = "money_book.jsonl"


class CouponGrant(FrozenModel):
    """The host's coupon for one account (`ChargeBook.grant`), replacing the box's default face in both units."""

    face: Budget = Field(description="The coupon's face per unit; an axis left unset is unbounded on the box's keys.")
    granted_at: str = Field(
        description="Where the coupon draws from: each charge at or after it counts against the "
        "face (`account_spend.py::account_bill`)."
    )


class GrantStore(Doc[CouponGrant]):
    """Absent is the box's default coupon (`settings.HOST_COUPON`); corrupt raises, never reads as it."""

    def __init__(self, account_dir: Path) -> None:
        super().__init__(account_dir / GRANT_FILE, CouponGrant)


class HeldKey(FrozenModel):
    secret: SecretStr
    added_at: str = Field(default_factory=utcnow_iso)

    @property
    def last4(self) -> str:
        return self.secret.get_secret_value()[-4:]


class SealedKey(FrozenModel):
    """A held key as it rests: its secret sealed under the box key, bound to its account, slot
    and date (`identity/sealing.py`)."""

    sealed: str
    added_at: str


class SealedKeys(FrozenModel):
    """`api_keys.json`: an account's held keys sealed, and a tag binding the whole map to it."""

    keys: dict[str, SealedKey]
    tag: str


def _mapped(tenant: str, keys: Mapping[str, SealedKey]) -> list[str]:
    return [tenant, *(f for p in sorted(keys) for f in (p, keys[p].added_at, keys[p].sealed))]


def sealed_keys(key: bytes, tenant: str, held: Mapping[str, HeldKey]) -> SealedKeys:
    keys = {
        p: SealedKey(
            sealed=sealing.seal(key, k.secret.get_secret_value(), bound=(tenant, p, k.added_at)), added_at=k.added_at
        )
        for p, k in held.items()
    }
    return SealedKeys(keys=keys, tag=sealing.file_tag(key, _mapped(tenant, keys)))


def opened_keys(key: bytes, tenant: str, file: SealedKeys) -> dict[str, HeldKey]:
    sealing.check_file_tag(key, _mapped(tenant, file.keys), file.tag)
    return {
        p: HeldKey(secret=SecretStr(sealing.unseal(key, k.sealed, bound=(tenant, p, k.added_at))), added_at=k.added_at)
        for p, k in file.keys.items()
    }


class TenantApiKeyStore:
    """One key per provider; read on every send's resolution, so a removal binds the next send.
    An account holding none has no file."""

    def __init__(self, account_dir: Path) -> None:
        self.path = account_dir / API_KEYS_FILE
        self.tenant = account_dir.name

    @property
    def box_key(self) -> Path:
        return sealing.key_path(self.path.parents[2])

    def load(self) -> dict[str, HeldKey]:
        # Optional, not tolerant: a corrupt file, or one its box key does not open, read as "no
        # keys" would bill the host's.
        return read_file(self.path, self._opened, FileKind.SEALED_KEYS) or {}

    def _opened(self, raw: bytes) -> dict[str, HeldKey]:
        file = SealedKeys.model_validate_json(raw)
        if (key := sealing.held_key(self.box_key)) is None:
            raise sealing.SealError(f"no box key at {self.box_key}")
        return opened_keys(key, self.tenant, file)

    def put(self, provider: str, secret: SecretStr) -> HeldKey:
        held = HeldKey(secret=secret)
        with write_lock(self.path):
            self._write({**self.load(), provider: held})
        return held

    def _write(self, keys: Mapping[str, HeldKey]) -> None:
        if not keys:
            unlink_robust(self.path)
            return
        key = sealing.held_key(self.box_key) or self._first_key()
        write_json(self.path, filed_dump(sealed_keys(key, self.tenant, keys)))

    def _first_key(self) -> bytes:
        """A key is made only on an install no sealed file is on: else the key was lost."""
        if held := list(self.path.parent.parent.glob(f"*/{API_KEYS_FILE}")):
            reason = f"no box key, while {len(held)} account(s) hold keys sealed under one"
            raise FileUnreadableError(FileKind.SEALED_KEYS, path=str(self.box_key), reason=reason)
        return sealing.made_key(self.box_key)

    def remove(self, provider: str) -> bool:
        """Re-sealed without *provider*; a file no box key opens is deleted by removing any key it
        lists, since none of them opens and a map short of one could not be re-tagged."""
        with write_lock(self.path):
            try:
                keys = self.load()
            except FileUnreadableError:
                file = read_file(self.path, SealedKeys.model_validate_json, FileKind.SEALED_KEYS)
                if file is None or provider not in file.keys:
                    raise
                unlink_robust(self.path)
                return True
            if provider not in keys:
                return False
            self._write({p: k for p, k in keys.items() if p != provider})
            return True


class ChargeBook:
    """Written at the send by `spend_book.py::Admission`, so no delete and no reshape of run data reads a ledger to keep
    it; its verbs build every line it holds. A verb's lines land in one locked write, so no crash or other writer lands
    between them. A hold is fsynced before its send and a refund before its landing goes on, since either lost
    under-charges or re-bills; a bill or release is flushed: lost to a crash, its hold is out while its job holds and
    costs nothing after, as a send with no bill does."""

    def __init__(self, account_dir: Path) -> None:
        self.account_dir = account_dir
        self._log = Log[ChargeLine](
            account_dir / CHARGES_FILE,
            lambda line: filed_json(line).encode(),
            durable=lambda line: isinstance(line, Hold | Refund | Granted),
        )

    @property
    def path(self) -> Path:
        return self._log.path

    @property
    def folded(self) -> Money:
        """Its lines folded, no job's liveness asked: one view until a line lands (`MoneyFold.value`)."""
        return money_on(self.path)

    def money(self) -> Money:
        """THE account's money now, every reader's that reads past its own job: its lines folded, each hold of a job no
        longer in flight dropped with every hold under it, its end filed or not (`Money.leased`)."""
        jobs = jobs_dir(self.account_dir.parent)
        return self.folded.leased(lambda job_id: hold_released(jobs, job_id))

    def ready(self) -> None:
        """What `money` and `file` take off a book this process holds nothing of, its every line, read before a gate is
        waited on: past it they take what landed since."""
        LedgerIndex.of(self.path).ready()

    def file(self, *lines: Hold | ReplayMetered | Granted) -> None:
        """*lines* filed or restated in one write: an admission's hold, claim and reshare, a set-limits' every move of
        a ceiling, its claims and its run's hold, a call's hold, a replay's meter, a grant's face."""
        if lines:
            self._log.append(*lines)

    def file_claim(self, job_id: str, ledger: Path, share: Budget, part: Budget | None = None) -> None:
        """*job_id*'s claim of the cycle *ledger* is, at *share* and *part* (`Hold.part`): unshared (a zero *share*)
        until its admission shares it, it makes the job the cycle's holder (`holders.py::holder_of`)."""
        self._log.append(self.folded.refiling(Hold.claim(job_id, self.held_on(ledger), share).restated(share, part)))

    def settle(self, hold_id: str, key_source: KeySource, priced: Sequence[tuple[CallPrice, int]]) -> list[Bill]:
        """A call's close, in one append: its bills, each naming its part, or its release where nothing billed."""
        bills = [
            Bill(hold_id=hold_id, part=n, key_source=key_source, price=p, tokens=t) for n, (p, t) in enumerate(priced)
        ]
        closing: list[ChargeLine] = [*bills] if bills else [Release(hold_id=hold_id)]
        self._log.append(*closing)
        return bills

    def grant(self, face: Budget, *, afresh: bool, opened_at: str) -> CouponGrant:
        """THE door that moves the coupon: its face filed on the book, which every coupon read takes it off
        (`Money.granted`), then restated in `grant.json`, so a crash between leaves the file stale, never the book. It
        keeps the window the book draws from (from *opened_at*, the account's opening, where no grant stands); *afresh*
        starts it now, so nothing the account was charged before counts against *face*."""
        kept = GrantStore(self.account_dir)
        with kept.editing():
            standing = self.folded.granted
            since = utcnow_iso() if afresh else opened_at if standing is None else standing.since
            self._log.append(Granted(face=face, since=since))
            kept.save(grant := CouponGrant(face=face, granted_at=since))
        return grant

    def release(self, hold_id: str) -> None:
        self._log.append(Release(hold_id=hold_id))

    def refund(self, unit: Path, refunded: BankedSpend) -> None:
        self._log.append(Refund(unit=self.held_on(unit), refunded=refunded))

    def claimer(self, ledger: Path) -> str | None:
        """The job whose claim of the cycle *ledger* is this book filed last (`money_fold.py::Claimants`): the
        cycle's holder while that job is in flight (`holders.py::holder_of`)."""
        return self.claimer_of(self.held_on(ledger))

    def claimer_of(self, held_on: str) -> str | None:
        """The job whose claim of *held_on* (a cycle's ledger relative to the account, or a campaign's name) this book filed
        last."""
        return LedgerIndex.of(self.path).view(Claimants).get(held_on)

    def held_on(self, ledger: Path) -> str:
        return Path(os.path.relpath(short_form(ledger), short_form(self.account_dir))).as_posix()
