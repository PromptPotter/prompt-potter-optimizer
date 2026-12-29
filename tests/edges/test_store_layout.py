"""A path segment, or a draft, stays in its own tenant's directory
(`promptpotter/infrastructure/store/layout.py`)."""

import asyncio
import contextlib
import dataclasses
from collections.abc import Callable
from pathlib import Path

import pytest
from factories import workspace

from edges.security_world import _session_of, _who
from promptpotter.application.datasets.draft_campaign import owned_draft
from promptpotter.application.datasets.ingest import ingest_draft
from promptpotter.domain.command_payloads import IngestUploadPayload
from promptpotter.domain.cycle_paths import CycleHop, WorkspaceDir
from promptpotter.domain.dataset_name import validate_dataset_name
from promptpotter.infrastructure.identity.oidc import OIDCSessionStore
from promptpotter.infrastructure.store.io import write_json
from promptpotter.infrastructure.store.layout import campaign_root_dir_for, cycle_dir_for
from promptpotter.shared.errors import NotFoundError
from promptpotter.shared.identity import OWNER_COMMAND_CAPABILITIES


def test_a_segment_that_could_leave_its_directory_names_no_path_at_any_door(tmp_path: Path) -> None:
    # A climb, a newline, a drive, a device or a trailing dot; a cookie's planted session file
    # stands where an unchecked one would land.
    ws = WorkspaceDir(tmp_path)
    sessions_dir = tmp_path / "sessions"
    sessions = OIDCSessionStore(sessions_dir)
    doors: dict[str, Callable[[str], object]] = {
        "campaign dir": lambda name: campaign_root_dir_for(ws, name),
        "cycle dir": lambda name: cycle_dir_for(ws, CycleHop(campaign_id="ok", cycle_id=name)),
        "dataset name": lambda name: validate_dataset_name(name.lower()),
        "upload slug": lambda name: IngestUploadPayload(slug=name.lower(), blob=b"q,a\nx,y\n"),
    }
    for name in ("../escape", "abc\n", "D:x", "CON", "abc."):
        for door, named in doors.items():
            with pytest.raises((ValueError, NotFoundError)):
                named(name)
                pytest.fail(f"{door} took {name!r}")
        planted = sessions_dir / f"{name}.json"
        if planted.parent == sessions_dir:
            with contextlib.suppress(OSError):
                write_json(planted, _session_of("planted").model_dump(mode="json"))
        assert sessions.read(name) is None, f"the cookie {name!r} read a session file"


@pytest.mark.usefixtures("offline")
def test_one_accounts_draft_opens_in_no_other_account() -> None:
    ada, eve = (
        workspace(dataclasses.replace(_who(u), capabilities=OWNER_COMMAND_CAPABILITIES)) for u in ("ada-id", "eve-id")
    )
    drafted = asyncio.run(ingest_draft(ada, IngestUploadPayload(blob=b"q,a\nx,y\n", filename="t.csv"), "press"))
    with pytest.raises(NotFoundError):
        owned_draft(eve, drafted.draft_id)
        pytest.fail("one account's draft opened in another account (bl4.B3)")
