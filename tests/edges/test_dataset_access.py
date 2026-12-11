"""A dataset's tiers (`infrastructure/store/dataset_access.py`): which tier a name reads from, the one writer, and
what a refused or stale file serves."""

import asyncio
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any, NamedTuple

import pytest
from factories import fact_root, samples
from offline_world import Router
from rules.identity_values import _split_bank

from edges.identity_world import _DECL, _account_dataset, _minted
from promptpotter.application.datasets import ingest, loaders, startability
from promptpotter.application.datasets.authored import (
    campaign_file_block,
    dataset_campaign_block,
    read_dataset_definition,
    runnable_definition,
    validated_campaign_config,
)
from promptpotter.application.hierarchy_listing import entries_version, list_hierarchy
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.optimizer_manifest import checkin_template
from promptpotter.application.origin_listing import list_datasets, list_origins
from promptpotter.application.pipeline_resolve import declared_config, experiment_outside_run
from promptpotter.application.read_params import DatasetCellsParams
from promptpotter.application.run_stop import run_end
from promptpotter.application.views.measurement_log import cells_scope
from promptpotter.config import paths
from promptpotter.config.paths import BOX_LOG_FILE
from promptpotter.connectors import harbor as harbor_connector
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.campaign_config import CycleConfig
from promptpotter.domain.dataset_start import SourceUnreachableError, StartBlock
from promptpotter.domain.phases import StopReason
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.infrastructure.identity import grants
from promptpotter.infrastructure.store.dataset_access import (
    DEFINITION_FILE,
    FRAMING_FILE,
    DatasetCard,
    DefinitionDocuments,
    ResolvedDataset,
    list_readable_datasets,
    read_framing_file,
    resolve_dataset,
    write_own_definition,
)
from promptpotter.infrastructure.store.draft_store import DRAFT_FILE
from promptpotter.infrastructure.store.io import rewrite_lines, rmtree_robust, write_json, write_yaml
from promptpotter.infrastructure.store.layout import CampaignLayout
from promptpotter.infrastructure.store.stores import Stores, build_stores
from promptpotter.shared.errors import (
    ConflictError,
    DatasetAccessError,
    ErrorCategory,
    FileUnreadableError,
    PayloadInvalidError,
    SlugTakenError,
)
from promptpotter.shared.extras import MissingExtraError
from promptpotter.shared.identity import default_identity

_TERMNORM = {"pipeline": {"connector": "termnorm"}}


def test_a_harbor_panel_reads_its_pinned_roster_and_never_dials_out(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, built_stores: Stores, offline: Router
) -> None:
    # A Harbor panel reads its pinned roster and never dials out; upstream repinning re-cuts nothing.
    def panel_tasks(harbor_dataset: str, version: str, include: list[str]) -> list[Any]:
        write_yaml(
            built_stores.tenant_datasets.dataset_dir(harbor_dataset) / DEFINITION_FILE,
            {
                "pipeline": {"connector": "harbor", "nodes": {"agent": {"type": "agent", "config": {"model": "m"}}}},
                "panel": {
                    "harbor_dataset": harbor_dataset,
                    "harbor_dataset_version": version,
                    "tasks_include": include,
                    "agent": {"name": "terminus-2", "environment": "docker"},
                },
            },
        )
        resolved = experiment_outside_run(
            built_stores, runnable_definition(resolve_dataset(built_stores, harbor_dataset))
        )
        assert resolved is not None, f"{harbor_dataset} resolved no panel"
        return list(resolved.model_dump()["tasks"])

    for harbor_dataset, version, include in (
        ("spreadsheetbench-verified", "1.0", ["10452", "105-24"]),
        ("terminal-bench-sample", "2.0", ["regex-log"]),
    ):
        assert [t["id"] for t in panel_tasks(harbor_dataset, version, include)] == include, (
            f"{harbor_dataset} resolved another panel than its include list"
        )
    assert not offline.unrouted, f"a panel read fetched Harbor's registry: {offline.unrouted}"
    with pytest.raises(ConflictError):
        panel_tasks("unpinned", "9", ["a"])

    def published(commit: str) -> list[dict[str, Any]]:
        task = {"name": "a", "git_url": "u", "git_commit_id": commit, "path": "a"}
        return [{"name": "bench", "version": "1.0", "description": "", "tasks": [task]}]

    monkeypatch.setattr(harbor_connector, "_ROSTER_DIR", tmp_path)
    offline.registry = published("c1")
    roster = harbor_connector.pin_roster("bench", "1.0")
    assert harbor_connector.pin_roster("bench", "1.0") == roster, "an unchanged registry re-pinned"
    offline.registry = published("c2")
    with pytest.raises(PayloadInvalidError):
        harbor_connector.pin_roster("bench", "1.0")
    assert [t["git_commit_id"] for t in panel_tasks("bench", "1.0", ["a"])] == ["c1"], (
        "a repinned registry moved the panel under the name it had"
    )


def test_a_held_cut_is_keyed_on_its_recipe_and_opens_without_its_extra(
    monkeypatch: pytest.MonkeyPatch, built_stores: Stores, offline: Router
) -> None:
    # A held cut is keyed on its recipe's code too, so an edited recipe re-cuts its bank.
    write_yaml(
        built_stores.tenant_datasets.dataset_dir("hubcut") / DEFINITION_FILE,
        {
            "source": {
                "recipe": "columns",
                "hub": "org/repo",
                "rev": "c1",
                "split": "test",
                "shuffled": False,
                "query": "q",
                "truth": "t",
            },
            "pipeline": {"connector": "termnorm"},
        },
    )
    hubcut = runnable_definition(resolve_dataset(built_stores, "hubcut"))
    hub_source = hubcut.source
    assert hub_source is not None
    hub_bank = Bank.of([Sample(id=0, query="q", ground_truth="g")])
    built_stores.tenant_datasets.record_cut(loaders.cut_identity(hub_source), hub_bank)
    held_cut = loaders.held_bank(built_stores, hubcut)
    assert held_cut is not None and held_cut.dataset_hash == hub_bank.dataset_hash, "a recorded cut was not held"
    # A held bank opens without its source's extra, which only a fetch needs; one not held is
    # refused for that extra before a fetch is tried.
    write_yaml(
        built_stores.tenant_datasets.dataset_dir("hubfresh") / DEFINITION_FILE,
        {
            "source": {
                "recipe": "columns",
                "hub": "org/repo",
                "rev": "c2",
                "split": "test",
                "shuffled": True,
                "query": "q",
                "truth": "t",
            },
            "pipeline": {"connector": "termnorm"},
        },
    )
    with monkeypatch.context() as uninstalled:
        uninstalled.setattr(startability, "installed", lambda _extra: False)
        assert startability.dataset_reading(built_stores, "hubcut") == (startability.DatasetReading(1, None)), (
            "a held bank was refused for the extra only its fetch needs"
        )
        assert startability.checkin_bank(built_stores, hubcut).dataset_hash == (hub_bank.dataset_hash), (
            "a check-in on a held bank did not open on it"
        )
        fresh = startability.dataset_reading(built_stores, "hubfresh")
        assert fresh.block is StartBlock.MISSING_EXTRA, "an unheld bank listed as startable"
        hubfresh = runnable_definition(resolve_dataset(built_stores, "hubfresh"))
        with pytest.raises(MissingExtraError):
            startability.checkin_bank(built_stores, hubfresh)
    assert not offline.unrouted, f"a refused fetch reached the hub: {offline.unrouted}"
    # A hub this box cannot reach refuses the check-in typed, naming where it asked: never a 500.
    with monkeypatch.context() as unreachable:

        def no_hub(*_args: Any, **_kwargs: Any) -> Any:
            raise FileNotFoundError("Couldn't find 'org/repo' on the Hugging Face Hub")

        unreachable.setattr(loaders, "source_rows", no_hub)
        with pytest.raises(SourceUnreachableError) as refused:
            startability.checkin_bank(built_stores, hubfresh)
    assert refused.value.details == {
        "reason": StartBlock.SOURCE_UNREACHABLE.value,
        "source": "hub org/repo@c2 (FileNotFoundError)",
        "category": ErrorCategory.CONNECTION,
    }, "an unreachable hub was not refused by its source"
    # The network's, no value anyone wrote: a run it ends (a resume's fetch) stops as a backend outage does.
    assert run_end(refused.value).reason is StopReason.BACKEND_UNREACHABLE, run_end(refused.value).reason


@pytest.fixture
def tiered(tmp_path: Path, offline: Router) -> Stores:  # noqa: ARG001 -- its mints read the backend
    # A card that is not plain title and summary refuses a run and lists the dataset without one.
    install_root, research_root = tmp_path / "install", tmp_path / "research"
    for root, name, definition in (
        (install_root, "twin", _TERMNORM),
        (research_root, "twin", {"pipeline": {"connector": "promptpotter"}}),
        (research_root, "solo", _TERMNORM),
        (install_root, "carded", {**_TERMNORM, "card": {"title": "T", "summary": "Two  words."}}),
        (install_root, "miscarded", {**_TERMNORM, "card": {"title": "T"}}),
    ):
        write_yaml(root / name / DEFINITION_FILE, definition)
    tiered = build_stores(
        default_identity(), root=fact_root(), install_datasets_root=install_root, research_datasets_root=research_root
    )
    # An account's own written before the install shipped its name: a survivor, read as its own.
    write_yaml(tiered.tenant_datasets.dataset_dir("carded") / DEFINITION_FILE, _DECL)
    # A campaign on a name two tiers hold, and one whose install card an upgrade tore after its mint.
    torn = install_root / "miscarded" / DEFINITION_FILE
    card = torn.read_text(encoding="utf-8")
    write_yaml(torn, _DECL)
    for name in ("carded", "miscarded"):
        # Each on rows of its own, so each roots its own origin.
        tiered.tenant_datasets.put_bank(bank := Bank.of(samples(4, name)))
        tiered.tenant_datasets.relabel(name, bank.dataset_hash)
        _minted(tiered, name)
    torn.write_text(card, encoding="utf-8")
    return tiered


def test_a_name_reads_from_the_first_tier_holding_it(tiered: Stores) -> None:
    # An account's own, then the install's, then the research tier's.
    assert {n: resolve_dataset(tiered, n).tier for n in ("twin", "carded", "solo")} == {
        "twin": "install",
        "carded": "yours",
        "solo": "research",
    }, "a name was read from another tier than the first holding it"
    assert runnable_definition(resolve_dataset(tiered, "twin")).connector == "termnorm", "a shadowed tier answered"


def test_a_names_second_holder_blocks_no_campaign_or_origin(tiered: Stores) -> None:
    # Every campaign lists, and so does every origin.
    sidebar = list_hierarchy(
        tiered, inside=(), dataset=None, lifecycle="all", campaign_id=None, attached_only=False, depth=0
    )
    assert sorted(entry.label for entry in sidebar.entries) == ["carded", "miscarded"], (
        "a campaign on a shadowing name failed the sidebar, or hid its neighbour"
    )
    assert sorted(origin.dataset_name for origin in list_origins(tiered).origins) == ["carded", "miscarded"], (
        "the origins survey dropped an origin whose name another tier also holds"
    )


@pytest.mark.usefixtures("offline")
def test_a_root_holding_no_resolved_run_serves_its_own_refusal(built_stores: Stores) -> None:
    # Never one sentence for every refusal, so the reader learns which record to repair: a root
    # whose ledger lost the resolved run its mint appended.
    unresolved = built_stores
    _account_dataset(unresolved, "carded", samples(4, "TRUE"))
    root = _minted(unresolved, "carded").hop
    rewrite_lines(
        unresolved.campaigns.layout(root).ledger,
        lambda lines: ([ln for ln in lines if '"resolved_run"' not in ln], None),
    )
    for depth in (0, 1):
        [entry] = list_hierarchy(
            unresolved, inside=(), dataset=None, lifecycle="all", campaign_id=None, attached_only=False, depth=depth
        ).entries
        assert [line.key for line in entry.lines].count("unresolved") == 1, (
            f"depth {depth}: a root that lost its resolved run served no refusal of its own"
        )


def test_the_one_writer_refuses_a_name_another_tier_holds(tiered: Stores) -> None:
    # A compile's too, and lands nothing; an account re-writes a name it holds in place, its
    # survivor over the install's included.
    shadowed = entries_version([tiered])

    def write_own(name: str) -> Path:
        return write_own_definition(
            tiered,
            DefinitionDocuments(
                name,
                source={"recipe": "rows", "shuffled": False, "items": []},
                pipeline=_TERMNORM["pipeline"],
                campaign={},
                description="d",
                framing=TaskDecomposition(),
                origin={},
            ),
        )

    for name in ("twin", "solo", "miscarded"):
        with pytest.raises(SlugTakenError):
            write_own(name)
        assert not tiered.tenant_datasets.dataset_dir(name).exists(), f"a write landed over {name}"
    for name in ("mine", "mine", "carded"):
        write_own(name)
        assert resolve_dataset(tiered, name).tier == "yours", f"a re-write of {name} was refused"
    for name in ("carded", "mine"):
        rmtree_robust(tiered.tenant_datasets.dataset_dir(name))
    assert resolve_dataset(tiered, "carded").tier == "install", "a name lost its next holder"
    assert entries_version([tiered]) != shadowed, (
        "the sidebar's validator missed the holder a name resolves to: a 304 serves the old one on"
    )


def test_a_draft_naming_a_held_dataset_is_told_a_free_name(tmp_path: Path, tiered: Stores) -> None:
    # No tier may hold the name, an account's own included.
    research_root = tmp_path / "research"
    write_yaml(research_root / "solo-2" / DEFINITION_FILE, _TERMNORM)
    write_yaml(tiered.tenant_datasets.dataset_dir("own") / DEFINITION_FILE, _TERMNORM)
    for slug, free in (("miscarded", "miscarded-2"), ("solo", "solo-3"), ("own", "own-2")):
        with pytest.raises(SlugTakenError) as taken:
            asyncio.run(ingest.ingest_draft(stores=tiered, blob=b"a,b\n1,2\n", filename="t.csv", slug=slug))
        assert taken.value.suggested == free, f"an upload over {slug} was offered a held name"


def test_a_file_the_store_refuses_whole_is_refused_as_what_it_is_by_its_path_at_every_door(
    tmp_path: Path, tiered: Stores, built_stores: Stores, stale: _Stale
) -> None:
    # A row is a door, the file it reads torn under it: one torn file answers one way at every door,
    # never a 422 that drops it. The install card and the stale bank stand torn by their fixtures.
    (campaign,) = tiered.campaigns.list_campaigns("miscarded")
    beside, beside_id = campaign.root_hop, campaign.campaign_id
    held_bank = Bank.of([Sample(id=0, query="q", ground_truth="g")])
    tiered.tenant_datasets.put_bank(held_bank)
    manifest_file = CampaignLayout(tiered.campaigns.campaign_root_dir(beside_id)).manifest
    manifest = json.loads(manifest_file.read_bytes())
    manifest["declaration"]["spec"]["loop"]["no_such_knob"] = 1
    card = tmp_path / "install" / "miscarded" / DEFINITION_FILE
    config_file = tmp_path / "install" / "badconfig" / DEFINITION_FILE
    checkin = (paths.checkin_assets_root() / "pipeline.yaml").read_text(encoding="utf-8")
    typo = checkin.replace("{{consultation_instruction}}", "{{consultation_instruction}} {{no_such_slot}}")
    draft_file, grants_file = tiered.drafts.draft_dir("torn") / DRAFT_FILE, tmp_path / "g.json"
    blocklist, banked = tmp_path / "blocklist.json", Path(stale.path).read_bytes()
    _labelled(built_stores, "stalebank", stale.bank.dataset_hash)
    stale_scope = cells_scope(
        built_stores, "stalebank", scope="dataset", campaign_id=None, cycle_id=None, descend=(), at=None
    )  # fmt: skip

    def beside_config() -> CycleConfig:
        campaign = tiered.campaigns.load_campaign(beside_id)
        assert campaign is not None
        return declared_config(tiered, campaign)

    stored, deep = "stored_config_invalid", b"---\n" + b"[" * 5000 + b"]" * 5000 + b"\n---\nb\n"
    # Each refused by its code: the status a code is served with is its row's (`SERVED_STATUS`).
    doors: tuple[tuple[Path, bytes, Callable[[], object], str], ...] = (
        (card, card.read_bytes(), lambda: runnable_definition(resolve_dataset(tiered, "miscarded")), stored),
        (card, card.read_bytes(), lambda: dataset_campaign_block(runnable_definition(resolve_dataset(tiered, "miscarded"))), stored),
        # The loader's composer recurses: unbounded, deep front matter ends the read in no refusal.
        (tmp_path / FRAMING_FILE, deep, lambda: read_framing_file(tmp_path / FRAMING_FILE), stored),
        (config_file, b"campaign: [unclosed", lambda: campaign_file_block(config_file), stored),
        (config_file, b"campaign: 3\n", lambda: campaign_file_block(config_file), stored),
        (config_file, b"campaign:\n  optimization: 3\n", lambda: validated_campaign_config(campaign_file_block(config_file), path=config_file), stored),
        (blocklist, b'{"emails": "ada@x.com"}', lambda: grants.block_email(blocklist, "eve@x.com", actor="o", audit_path=tmp_path / "audit.jsonl"), stored),
        (grants_file, b'{"grants": 3}', lambda: grants.list_grants(grants_file), stored),
        (fact_root().home / "checkin" / "pipeline.yaml", typo.encode(), lambda: checkin_template(fact_root()), "optimizer_prompt_invalid"),
        (tiered.campaigns.layout(beside).export, b"{not an export", lambda: tiered.campaigns.read_export(beside), "export_unreadable"),
        (tiered.tenant_datasets._bank_path(held_bank.dataset_hash), b'{"items": 3}', lambda: tiered.tenant_datasets.bank(held_bank.dataset_hash), "bank_unreadable"),
        (Path(stale.path), banked, lambda: built_stores.tenant_datasets.bank(stale.bank.dataset_hash), "bank_unreadable"),
        (Path(stale.path), banked, lambda: built_stores.tenant_datasets.rows(stale.bank.dataset_hash, [35]), "bank_unreadable"),
        (Path(stale.path), banked, lambda: DatasetCellsParams(name="stalebank", limit=5).logged(stale_scope), "bank_unreadable"),
        (manifest_file, b"{not a manifest", lambda: tiered.campaigns.load_campaign(beside_id), "manifest_unreadable"),
        (manifest_file, json.dumps(manifest).encode(), beside_config, "manifest_unreadable"),
        (tiered.jobs_dir / BOX_LOG_FILE, b'{"event": "asked", "job_id": "torn"}\n', lambda: JobRegistry.attach(tiered.jobs_dir).get("torn"), "box_log_unreadable"),
        (tiered.commands.path, b"{not a filing\n", tiered.commands.book, "command_log_unreadable"),
        (draft_file, b"{not a draft", lambda: tiered.drafts.read_draft("torn"), "file_unreadable"),
    )  # fmt: skip
    for torn_file, torn, door, expected in doors:
        _refused_as(torn_file, torn, door, expected)


def test_the_listing_reads_each_card_and_never_the_research_tier(tiered: Stores) -> None:
    write_yaml(tiered.tenant_datasets.dataset_dir("own") / DEFINITION_FILE, _TERMNORM)
    rmtree_robust(tiered.tenant_datasets.dataset_dir("carded"))
    cards = {ref.dataset.name: ref.card for ref in list_readable_datasets(tiered)}
    assert cards == {"own": None, "twin": None, "carded": DatasetCard("T", "Two words."), "miscarded": None}, (
        "the listing misread a card, or listed the research tier"
    )


@pytest.fixture(scope="module")
def shipped_tiers(tmp_path_factory: pytest.TempPathFactory) -> tuple[Stores, list[set[str]]]:
    """The checkout's stores and each shipped tier's names, read once through the listing: the
    research tier as a store's install tier, since the listing never lists research."""
    with pytest.MonkeyPatch.context() as home:
        home.setenv("PROMPTPOTTER_HOME", str(tmp_path_factory.mktemp("checkout")))
        checkout = build_stores(default_identity(), root=fact_root())
        research = checkout.research_datasets_root
        assert research is not None, "this checkout lost a tier"
        as_install = build_stores(default_identity("research"), root=fact_root(), install_datasets_root=research)
    return checkout, [{ref.dataset.name for ref in list_readable_datasets(stores)} for stores in (checkout, as_install)]


def test_the_checkouts_shipped_tiers_hold_no_name_in_common(shipped_tiers: tuple[Stores, list[set[str]]]) -> None:
    # No install name is shadowed by research and no research name by the install.
    _, shipped = shipped_tiers
    assert all(shipped), "this checkout lost a tier"
    assert not set.intersection(*shipped), f"both shipped tiers hold {set.intersection(*shipped)}"


def test_an_unoffered_names_404_reads_as_an_absent_ones(monkeypatch: pytest.MonkeyPatch, tiered: Stores) -> None:
    # So the answer never says which it is.
    with monkeypatch.context() as unoffered:
        unoffered.setattr(startability, "offered", lambda _stores, _name: False)
        with pytest.raises(DatasetAccessError) as hidden:
            startability.offered_dataset(tiered, "twin")
    with pytest.raises(DatasetAccessError) as absent:
        resolve_dataset(tiered, "nowhere")
    assert str(hidden.value).replace("twin", "nowhere") == str(absent.value), (
        "an unoffered name's 404 said more, or less, than an absent one's"
    )


def _refused_as(torn_file: Path, torn: bytes, door: Callable[[], object], code: str) -> None:
    """*torn_file* torn, then *door* asked: refused as what it is, naming its path, by its code."""
    kept = torn_file.read_bytes() if torn_file.is_file() else None
    torn_file.parent.mkdir(parents=True, exist_ok=True)
    torn_file.write_bytes(torn)
    with pytest.raises(FileUnreadableError) as unread_file:
        door()
    said_of = unread_file.value
    assert (said_of.code, said_of.details["path"]) == (code, str(torn_file)), (
        f"{torn_file.name} was refused as another file, or unnamed"
    )
    if kept is None:
        torn_file.unlink()
    else:
        torn_file.write_bytes(kept)


def test_a_members_panel_lays_over_its_familys_key_by_key_at_every_depth(tmp_path: Path) -> None:
    family = {"inner_campaign": {"optimization": {"budget": {"rounds": 4}, "seed": 7}}, "tasks": [1]}
    (tmp_path / "fam" / "m").mkdir(parents=True)
    (tmp_path / "fam" / "family.yaml").write_text(
        json.dumps({"pipeline": {"connector": "promptpotter"}, "panel": family})
    )
    member = {"inner_campaign": {"optimization": {"budget": {"rounds": 2}}}, "tasks": [2]}
    (tmp_path / "fam" / "m" / "dataset.yaml").write_text(json.dumps({"panel": member}))
    read = read_dataset_definition(ResolvedDataset("fam/m", tmp_path / "fam" / "m", "research", tmp_path))
    assert read is not None and read.panel == {
        "inner_campaign": {"optimization": {"budget": {"rounds": 2}, "seed": 7}},
        "tasks": [2],
    }, "a member naming one nested key dropped the family's keys beside it"


def _recut_banks(stores: Stores) -> tuple[list[Sample], Bank, Bank]:
    # An L4 cell's bank, its held-out rows bench-only copies, and that bank re-cut: both held.
    bank, _, _ = _split_bank()
    l4_bank = [*bank[:30], *(s.model_copy(update={"held_out": True}) for s in bank[30:50])]
    drawn_bank = Bank.of(l4_bank)
    recut = Bank.of([*l4_bank[:40], l4_bank[40].model_copy(update={"query": "x"})])
    for held_bank in (drawn_bank, recut):
        stores.tenant_datasets.put_bank(held_bank)
    return l4_bank, drawn_bank, recut


class _Stale(NamedTuple):
    """A bank whose rows declare another field (read as unflagged rows, its held tail is searched)
    beside a good recut one."""

    bank: Bank
    path: str
    recut: Bank


@pytest.fixture
def stale(built_stores: Stores) -> _Stale:
    _, drawn_bank, recut = _recut_banks(built_stores)
    rows = [
        {"bench_only": True, **{k: v for k, v in row.items() if k != "held_out"}} if "held_out" in row else row
        for row in drawn_bank.banked()
    ]
    bank = Bank.of(Sample(id=i, query=f"stale {i}", ground_truth="T") for i in range(3))
    write_json(built_stores.tenant_datasets._bank_path(bank.dataset_hash), {"items": rows})
    return _Stale(bank, str(built_stores.tenant_datasets._bank_path(bank.dataset_hash)), recut)


def _labelled(stores: Stores, name: str, held_hash: str) -> None:
    write_yaml(stores.tenant_datasets.dataset_dir(name) / DEFINITION_FILE, {"pipeline": {"connector": "termnorm"}})
    stores.tenant_datasets.relabel(name, held_hash)


def test_the_listing_lists_a_stale_bank_and_a_broken_panel_unreadable_beside_the_rest(
    built_stores: Stores, stale: _Stale
) -> None:
    # The listing, a survey, lists its one dataset UNREADABLE beside the rest.
    _labelled(built_stores, "stalebank", stale.bank.dataset_hash)
    _labelled(built_stores, "goodbank", stale.recut.dataset_hash)
    # A materialized panel this build cannot read is the store's one refusal too.
    write_yaml(
        built_stores.tenant_datasets.dataset_dir("brokenpanel") / DEFINITION_FILE,
        {"pipeline": {"connector": "promptpotter"}},
    )
    panel_file = built_stores.tenant_datasets.materialized_panel_dir("brokenpanel") / "panel.yaml"
    panel_file.parent.mkdir(parents=True)
    panel_file.write_text("cells: [unclosed", encoding="utf-8")
    listed = {entry.name: entry for entry in list_datasets(built_stores)}
    for unreadable in ("stalebank", "brokenpanel"):
        assert listed[unreadable].start_block is StartBlock.UNREADABLE, f"{unreadable} listed readable"
    assert (listed["goodbank"].n_samples, listed["goodbank"].start_block) == (41, None), (
        "an unreadable dataset beside it hid a readable one"
    )


@pytest.mark.usefixtures("offline")
def test_a_dataset_picked_twice_reopens_its_one_open_check_in(built_stores: Stores) -> None:
    built_stores.tenant_datasets.put_bank(twice := Bank.of(samples(40, "TRUE", query="claim ")))
    built_stores.tenant_datasets.relabel("twice", twice.dataset_hash)
    dataset_dir = built_stores.tenant_datasets.dataset_dir("twice")
    dataset_dir.mkdir(parents=True)
    (dataset_dir / DEFINITION_FILE).write_text(
        "pipeline:\n  connector: termnorm\ncampaign:\n  scoring: label_match(predicted, ground_truth)\n",
        encoding="utf-8",
    )
    first, second = (
        asyncio.run(ingest.draft_from_dataset(stores=built_stores, dataset_name="twice")) for _ in range(2)
    )
    assert second.draft_id == first.draft_id, "a second pick minted a twin check-in"
    assert len(built_stores.drafts.draft_ids()) == 1, "a second pick kept a second draft"
