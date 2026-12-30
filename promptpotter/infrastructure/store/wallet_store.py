"""An account's three wallet files: what the host grants it on the box's keys, the keys it holds,
and what its sends were charged; and the install's one, `SpentCouponStore`'s.

None holds a balance: what the coupon has left is a fold of the charges
(`store/account_spend.py::account_bill`), never a counter beside them.
"""

import json
import os
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path

from pydantic import Field, SecretStr

from promptpotter.config.paths import jobs_dir, short_form
from promptpotter.domain.money_fold import Claimants, Money
from promptpotter.domain.records.money import (
    BankedSpend,
    Bill,
    BillsLanded,
    CallPrice,
    ChargeLine,
    Granted,
    Hold,
    Release,
    ReplayMetered,
    SpentBefore,
)
from promptpotter.domain.spend import NO_BILLS, Bills, Budget, KeySource
from promptpotter.domain.strict_model import FrozenModel, filed_dump, filed_json
from promptpotter.infrastructure.holders import hold_released
from promptpotter.infrastructure.identity import sealing
from promptpotter.infrastructure.identity.grants import IdentityPaths
from promptpotter.infrastructure.store.doc import Doc
from promptpotter.infrastructure.store.io import read_lines, unlink_robust, write_json, write_lock
from promptpotter.infrastructure.store.lines import Log, read_file
from promptpotter.infrastructure.store.read_model import LedgerIndex, money_on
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


class SpentCoupons(FrozenModel):
    """`identity/spent_coupons.json`: a row per account id's fingerprint, sorted by it, so a row's place never says when
    it was filed."""

    # Of the box key every fingerprint here is made under (`sealing.key_id`), stated from the first opening on.
    key_id: str
    spent: dict[str, BankedSpend]


class SpentCouponStore(Doc[SpentCoupons]):
    """What a deleted account's coupon had paid, kept past it (`account_holdings.py::delete_account`): the next account
    of its sign-in opens on it (`account_holdings.py::arrive`), and only that one's own deletion moves the row."""

    def __init__(self, projects_root: Path) -> None:
        super().__init__(IdentityPaths(projects_root).spent_coupons, SpentCoupons)
        self._projects_root = projects_root

    def of(self, user_id: str) -> BankedSpend | None:
        """Asks the box key at every opening, a row or none, so an install that can hold none opens no account; the first
        opening files which key it is, and every later one, and every deletion, is held to that."""
        if (held := self.load()) is None:
            self.keep(user_id, NO_BILLS)
            return None
        return held.spent.get(sealing.fingerprint(self._key(held), user_id))

    def keep(self, user_id: str, spent: Bills) -> None:
        """*spent* laid over the account's row; none stands where it is nothing."""
        with self.editing() as held:
            key = self._key(held)
            rows = {} if held is None else {**held.spent}
            rows.pop(account := sealing.fingerprint(key, user_id), None)
            if spent:
                rows[account] = BankedSpend.of(spent)
            self.save(SpentCoupons(key_id=sealing.key_id(key).hex(), spent=dict(sorted(rows.items()))))

    def _key(self, held: SpentCoupons | None) -> bytes:
        """The box key; another than *held* names is refused as a lost one is."""
        key = _held_or_first_key(self._projects_root)
        if held is not None and held.key_id != sealing.key_id(key).hex():
            reason = "it was opened under another box key"
            raise FileUnreadableError(FileKind.SEALED_KEYS, path=str(self.path), reason=reason)
        return key


def _held_or_first_key(projects_root: Path) -> bytes:
    """The box key; made only on an install where no file rests under one: else it was lost."""
    path = sealing.key_path(projects_root.parent)
    if (key := sealing.held_key(path)) is not None:
        return key
    under = (*projects_root.glob(f"*/{API_KEYS_FILE}"), IdentityPaths(projects_root).spent_coupons)
    if resting := sum(file.exists() for file in under):
        reason = f"no box key, while {resting} file(s) rest under one"
        raise FileUnreadableError(FileKind.SEALED_KEYS, path=str(path), reason=reason)
    return sealing.made_key(path)


class TenantApiKeyStore:
    """One key per id, `provider` or `provider/name`; read on every send's resolution, so a removal binds the next
    send. An account holding none has no file."""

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
        write_json(self.path, filed_dump(sealed_keys(_held_or_first_key(self.path.parents[1]), self.tenant, keys)))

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
    between them, and room is read and taken in one (`take`). A hold is fsynced before its send, since one lost
    under-charges; a bill or release is flushed: lost to a crash, its call counts at its bound, as one with no bill
    does."""

    def __init__(self, account_dir: Path) -> None:
        self.account_dir = account_dir
        self._log = Log[ChargeLine](
            account_dir / CHARGES_FILE,
            lambda line: filed_json(line).encode(),
            durable=lambda line: isinstance(line, Hold | Granted),
        )

    @property
    def path(self) -> Path:
        return self._log.path

    @property
    def folded(self) -> Money:
        """Its lines folded, no job's liveness asked: one view until a line lands (`MoneyFold.value`)."""
        return money_on(self.path)

    def money(self) -> Money:
        """THE account's money now, every reader's that reads past its own job: its lines folded, each job no longer in
        flight ended with what stands under it, its end filed or not (`Money.leased`)."""
        jobs = jobs_dir(self.account_dir.parent)
        return self.folded.leased(lambda job_id: hold_released(jobs, job_id))

    def ready(self) -> None:
        """What an admission reads off a book this process holds nothing of, read before its gate is waited on: under it
        the lines landed since alone are."""
        money_on(self.path)
        LedgerIndex.of(self.path).view(Claimants)

    def take[T](self, decide: Callable[[], tuple[Sequence[Hold], T]]) -> T:
        """THE door through which room is taken: *decide* reads the book and answers what it takes, filed in the same
        write, so no other process takes the room between; what it raises files nothing. A call's hold, an admission's
        hold and claim, a set-limits' every move of a ceiling, a purse and its runs' holds."""
        answers: list[T] = []

        def taken() -> list[ChargeLine]:
            lines, answer = decide()
            answers.append(answer)
            return [*lines]

        self._log.append_made(taken, durable=True)
        return answers[0]

    def close_ended(self) -> None:
        """Files the end of each job the box log alone ended (`JobRegistry.end_orphan`, `cancel_queued`), under the
        admission gate its caller holds, since a job's hold is filed before its first line."""
        jobs = jobs_dir(self.account_dir.parent)
        for job_id in self.folded.jobs:
            if hold_released(jobs, job_id):
                self.release(job_id)

    def file(self, *lines: Hold | ReplayMetered) -> None:
        """*lines* filed in one write, taking no room: a claim landed on a fork, the bench's set-aside, a replay's
        meter."""
        self._log.append(*lines)

    def file_claim(self, job_id: str, ledger: Path, purse: Budget) -> None:
        """*job_id*'s claim of the cycle *ledger* is, at the *purse* its run joined with, none naming none: it makes the
        job the cycle's holder (`holders.py::holder_of`)."""
        self._log.append(self.folded.refiling(Hold.claim(job_id, self.held_on(ledger), purse)))

    def land(self, draft: Path, onto: Path) -> None:
        self._log.append(BillsLanded(ledger=self.held_on(draft), onto=self.held_on(onto)))

    def settle(
        self, hold_id: str, key_source: KeySource, priced: Sequence[tuple[CallPrice, int]], *, refused: bool = False
    ) -> list[Bill]:
        """A call's close, in one append: its bills, each naming its part, or its release where nothing billed, naming
        the key its provider *refused*."""
        bills = [
            Bill(hold_id=hold_id, part=n, key_source=key_source, price=p, tokens=t) for n, (p, t) in enumerate(priced)
        ]
        closing: list[ChargeLine] = [*bills] or [Release(hold_id=hold_id, refused=key_source if refused else None)]
        self._log.append(*closing)
        return bills

    def grant(self, face: Budget, *, afresh: bool) -> CouponGrant:
        """THE door that moves the coupon: its face filed on the book, which every coupon read takes it off
        (`Money.granted`), then restated in `grant.json`, so a crash between leaves the file stale, never the book. It
        keeps the window the book draws from (its whole life, so from its first line, where no grant stands); *afresh*
        starts it now, so nothing the account was charged before counts against *face*."""
        kept = GrantStore(self.account_dir)
        with kept.editing():
            standing, lines = self.folded.granted, read_lines(self.path)
            ever = json.loads(lines[0])["timestamp"] if lines else utcnow_iso()
            since = utcnow_iso() if afresh else ever if standing is None else standing.since
            self._log.append(Granted(face=face, since=since))
            kept.save(grant := CouponGrant(face=face, granted_at=since))
        return grant

    def begin(self, before: BankedSpend, *, at: str) -> None:
        """An account opening *at*'s first line, laid once: a book that holds a line is an opening's cut short, or one
        whose user file was lost, and stands."""
        line = SpentBefore(spent=before, timestamp=at)
        self._log.append_made(lambda: () if read_lines(self.path) else (line,), durable=True)

    def release(self, hold_id: str) -> None:
        self._log.append(Release(hold_id=hold_id))

    def claimer(self, ledger: Path) -> str | None:
        """The job whose claim of the cycle *ledger* is this book filed last (`money_fold.py::Claimants`): the
        cycle's holder while that job is in flight (`holders.py::holder_of`)."""
        return LedgerIndex.of(self.path).view(Claimants).get(self.held_on(ledger))

    def held_on(self, ledger: Path) -> str:
        return Path(os.path.relpath(short_form(ledger), short_form(self.account_dir))).as_posix()
