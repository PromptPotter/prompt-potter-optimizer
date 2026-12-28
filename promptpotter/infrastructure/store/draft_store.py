import shutil
from collections.abc import Iterator
from contextlib import contextmanager, suppress
from pathlib import Path

from promptpotter.config.paths import long_form
from promptpotter.domain.checkin_draft import DraftFile
from promptpotter.domain.cycle_paths import WorkspaceDir
from promptpotter.domain.strict_model import filed_json
from promptpotter.infrastructure.store.io import (
    HeldLock,
    make_dirs,
    rmtree_robust,
    stamp,
    take_lock,
    unlink_robust,
    write_bytes,
)
from promptpotter.infrastructure.store.layout import CycleLayout, draft_claim_path, draft_dir_for, draft_dirs
from promptpotter.infrastructure.store.read_model import read_file
from promptpotter.shared.errors import ConflictError, NotFoundError

DRAFT_FILE = "draft.json"


class DraftStore:
    """A draft's one owner is its CLAIM, an OS lock a dead process holds none of: a write, a discard and a second Start
    refuse while it is held. Let go by `retire`, which takes its file along."""

    def __init__(self, base_dir: WorkspaceDir):
        self._base_dir = base_dir

    def draft_dir(self, draft_id: str) -> Path:
        return draft_dir_for(self._base_dir, draft_id)

    def ledger(self, draft_id: str) -> Path:
        return CycleLayout(self.draft_dir(draft_id)).ledger

    def draft_ids(self) -> list[str]:
        return [p.name for p in draft_dirs(self._base_dir) if (p / DRAFT_FILE).is_file()]

    def hold(self, draft_id: str) -> HeldLock:
        if (lock := take_lock(draft_claim_path(self._base_dir, draft_id), wait_s=0)) is None:
            raise ConflictError(
                f"draft {draft_id!r} is held by a Start or a command on it; retry once that ends.", code="draft_held"
            )
        return lock

    def claim(self, draft_id: str) -> HeldLock:
        """Taken first, then the draft asked for: a discard that won the race leaves nothing to mint."""
        claim = self.hold(draft_id)
        if self.read_draft(draft_id) is None:
            claim.retire()
            raise NotFoundError(f"draft {draft_id!r} not found.", code="draft_not_found")
        return claim

    def write_draft(self, draft: DraftFile) -> Path:
        """Under its claim, or a fresh id: a keep makes its draft's dir, as no write under it does."""
        make_dirs((path := self.draft_dir(draft.draft_id) / DRAFT_FILE).parent)
        write_bytes(path, filed_json(draft, indent=2).encode("utf-8"))
        return path

    def read_draft(self, draft_id: str) -> DraftFile | None:
        return read_file(
            self.draft_dir(draft_id) / DRAFT_FILE, lambda raw: DraftFile.model_validate_json(raw).at(draft_id)
        )

    def copy_onto(self, draft_id: str, cycle_dir: Path) -> None:
        """A mint's cycle opens on what the draft billed, laid out as a cycle's: its first lines."""
        make_dirs(cycle_dir.parent)
        kept_out = shutil.ignore_patterns(DRAFT_FILE)
        shutil.copytree(long_form(self.draft_dir(draft_id)), long_form(cycle_dir), ignore=kept_out)
        stamp(cycle_dir)

    def drop(self, draft_id: str) -> None:
        """Under its claim. Unlisted first, so a crash leaves no second Start: `sweep` takes the rest."""
        unlink_robust(self.draft_dir(draft_id) / DRAFT_FILE)
        rmtree_robust(self.draft_dir(draft_id))

    @contextmanager
    def discarding(self, draft_id: str) -> Iterator[None]:
        """The draft claimed for the block and gone at its end: what was commanded on it is the account log's."""
        claim = self.hold(draft_id)
        try:
            yield
        finally:
            self.drop(draft_id)
            claim.retire()

    def sweep(self) -> None:
        """What a press killed past its framing's answer left: a paid ledger no draft names and no press claims."""
        for left in draft_dirs(self._base_dir):
            if self.ledger(left.name).is_file() and not (left / DRAFT_FILE).is_file():
                with suppress(ConflictError), self.discarding(left.name):
                    pass
