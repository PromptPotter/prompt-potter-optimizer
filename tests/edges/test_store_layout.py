"""A path segment, a draft or a banked edit stays in its own tenant's directory
(`promptpotter/infrastructure/store/layout.py`)."""

import asyncio
import contextlib
import dataclasses
from collections.abc import Callable
from datetime import date
from pathlib import Path

import pytest
from factories import fact_root, workspace

from edges.security_world import _session_of, _who
from promptpotter.application import account
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.datasets.draft_campaign import owned_draft
from promptpotter.application.datasets.ingest import ingest_draft
from promptpotter.application.library import LibraryAuthored, library
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import EditDraftCampaignPayload, IngestUploadPayload
from promptpotter.domain.cycle_paths import CycleHop, WorkspaceDir
from promptpotter.domain.dataset_name import validate_dataset_name
from promptpotter.domain.draft_edit import EditDraftPatch, SnippetVersion
from promptpotter.domain.prompt_block import ACCOUNT_PACK, Authored, BlockPack, PromptPart, Snippet, snippet_id
from promptpotter.infrastructure.identity.oidc import OIDCSessionStore
from promptpotter.infrastructure.store.io import write_json
from promptpotter.infrastructure.store.layout import campaign_root_dir_for, cycle_dir_for
from promptpotter.shared.errors import NotFoundError
from promptpotter.shared.identity import OWNER_COMMAND_CAPABILITIES

pytestmark = pytest.mark.usefixtures("served_home")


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
def test_an_edit_banked_in_one_accounts_block_pack_is_no_snippet_of_anothers() -> None:
    installed = fact_root().block_packs / "shared" / "pack.json"
    installed.parent.mkdir(parents=True)
    seed = Snippet(
        text="Think it through.",
        suits=frozenset({PromptPart.THINKING_STYLE}),
        tags=(),
        provenance=Authored(
            kind="authored",
            author="host",
            date=date(2026, 1, 1),
            experiment="setup",
            version=1,
            supersedes=None,
            notes=None,
        ),
    )
    installed.write_text(BlockPack(works={}, snippets=(seed,)).model_dump_json(), "utf-8")
    ada, eve = (
        workspace(dataclasses.replace(_who(u), capabilities=OWNER_COMMAND_CAPABILITIES)) for u in ("ada-id", "eve-id")
    )
    # Written in a check-in draft of ada's, as its prompt edit carries it.
    drafted = asyncio.run(ingest_draft(stores=ada, blob=b"q,a\nx,y\n", filename="t.csv"))
    edit = "Think it through, one step at a time."
    patch = EditDraftPatch(
        origin_prompts={"llm_only": {"persona": edit}},
        snippet_versions=[SnippetVersion(supersedes=snippet_id(seed.text), text=edit)],
    )
    banked = EditDraftCampaignPayload(draft_id=drafted.draft_id, patch=patch)
    asyncio.run(CommandDispatcher(ada).dispatch(CommandCall(banked, door=Door.HOST)))
    by_ada = {s.text: s for s in library(ada.block_packs).snippets}
    authored = by_ada[edit].provenance
    assert isinstance(authored, LibraryAuthored), "a banked edit reads as cited"
    assert (authored.supersedes, authored.version) == (snippet_id(seed.text), 2), (
        "a banked edit lost the snippet it supersedes"
    )
    assert [s.text for s in library(eve.block_packs).snippets] == [seed.text], (
        "one account's edit reached another account's library"
    )
    assert eve.block_packs.missing([ACCOUNT_PACK]) == [ACCOUNT_PACK], (
        "a run naming its account's pack drew another account's"
    )


@pytest.mark.usefixtures("offline")
def test_a_draft_is_its_tenant_directorys_whichever_door_of_the_account_made_it() -> None:
    # The terminal's `--tenant ada-id` acts as ada in ada's account; another account's is not (bl4.B3).
    ada, eve = (
        workspace(dataclasses.replace(_who(u), capabilities=OWNER_COMMAND_CAPABILITIES)) for u in ("ada-id", "eve-id")
    )
    drafted = asyncio.run(ingest_draft(stores=ada, blob=b"q,a\nx,y\n", filename="t.csv"))
    terminal = workspace(account.registered_or_default_identity(fact_root(), "ada-id"))
    assert owned_draft(terminal, drafted.draft_id).slug == drafted.slug, (
        "the terminal in an account lost a draft that account's browser made"
    )
    with pytest.raises(NotFoundError):
        owned_draft(eve, drafted.draft_id)
