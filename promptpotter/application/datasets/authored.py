from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, NamedTuple

from pydantic import BaseModel, ValidationError

from promptpotter import connectors
from promptpotter.application.datasets.tabular_ingest import _dedup_terms, read_answer_terms_file
from promptpotter.application.optimizer_manifest import ManifestSelection, select_optimizer
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.campaign import Environment, RunSpec
from promptpotter.domain.campaign_config import CAMPAIGN_RULE, CampaignConfig
from promptpotter.domain.checkin_draft import DatasetBasis, DraftFile
from promptpotter.domain.dataset_source import Source
from promptpotter.domain.draft_edit import CampaignLayer
from promptpotter.domain.layer_fold import UNBOUNDED, Folded, Layer, fold_layers, patch_between, untyped_rule
from promptpotter.domain.pipeline_parsing import merge_node_blocks
from promptpotter.domain.pipeline_schema import ParamLayer
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.store.dataset_access import (
    DEFAULTS_FILE,
    DEFINITION_FILE,
    MATERIALIZED_PANEL,
    MATERIALIZED_PANEL_FILE,
    DatasetFraming,
    DefinitionDocuments,
    DefinitionLayer,
    ResolvedDataset,
    campaign_defaults,
    claim_own_definition,
    dataset_framing,
    definition_layers,
    definition_section,
    is_dataset_dir,
    own_definition,
    read_dataset_framing,
    read_dataset_origin,
    render_framing_file,
    resolve_dataset,
    tenant_dataset,
)
from promptpotter.infrastructure.store.io import parse_yaml
from promptpotter.infrastructure.store.read_model import read_file
from promptpotter.infrastructure.store.root import DatasetRoots, Root
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import (
    REFUSED_BY,
    FileKind,
    FileUnreadableError,
    InputAuthor,
    OperatorInputError,
    validation_reason,
)


def dataset_campaign_block(dataset: DatasetDefinition) -> dict[str, Any]:
    """The ``campaign`` section with every layer laid on; the minted ``campaign.json`` is another schema."""
    return ConfigLayers(dataset.campaign_layers, {}).block()


def campaign_file_block(path: Path) -> dict[str, Any]:
    """A definition FILE's own ``campaign`` section, laid over nothing; a file holding none is refused, never empty."""
    if (parsed := read_file(path, lambda raw: parse_yaml(raw) or {}, FileKind.STORED_CONFIG)) is None:
        raise OperatorInputError(f"there is no file {str(path)!r}")
    if "campaign" not in parsed:
        raise FileUnreadableError(FileKind.STORED_CONFIG, path=str(path), reason="it has no `campaign` section")
    block = parsed["campaign"]
    if not isinstance(block, dict):
        raise FileUnreadableError(FileKind.STORED_CONFIG, path=str(path), reason="`campaign` must be a mapping")
    return block


def validated_campaign_config(block: Mapping[str, Any], *, path: Path) -> CampaignConfig:
    try:
        return CampaignConfig.model_validate(block)
    except ValidationError as exc:
        raise FileUnreadableError(
            FileKind.STORED_CONFIG, path=str(path), reason=validation_reason(exc, shown=3)
        ) from exc


def load_dataset_campaign_config(dataset: DatasetDefinition) -> CampaignConfig:
    return validated_campaign_config(dataset_campaign_block(dataset), path=dataset.directory / DEFINITION_FILE)


def defaults_config(root: Root) -> CampaignConfig:
    """`defaults.yaml`'s campaign, whole: the value of every knob no layer above it sets."""
    return validated_campaign_config(campaign_defaults(root), path=root.install_datasets_root / DEFAULTS_FILE)


# What the target runs on and is graded by: the declaration's environment, every other key its loop.
_ENVIRONMENT_KEYS = frozenset({"pipeline_overlay", "exclude_nodes", "task_framing", "evaluator"})


def declare_run(config: CampaignConfig, *, root: Root, dataset_hash: str, connector: str) -> RunSpec:
    """Every door's config becomes ONE spec: the fold patch it lays over today's defaults, which it files whole."""
    defaults = defaults_config(root)
    named = patch_between(CAMPAIGN_RULE, _unbudgeted(defaults), _unbudgeted(config))
    budget, standing = config.optimization.budget, defaults.optimization.budget
    return RunSpec(
        dataset_hash=dataset_hash,
        run_seed=config.run_seed if "run_seed" in named else None,
        loop={k: v for k, v in named.items() if k not in _ENVIRONMENT_KEYS | {"run_seed"}},
        # An axis the defaults bound and the config cleared runs with none: the declaration lifts it.
        budget=Budget(**dict.fromkeys(standing.named - budget.named, UNBOUNDED)).over(
            budget.only(
                a for a in budget.named if a not in standing.named or getattr(budget, a) != getattr(standing, a)
            )
        ),
        environment=Environment(connector=connector, target={k: v for k, v in named.items() if k in _ENVIRONMENT_KEYS}),
        bench_defaults=defaults.model_dump(mode="json"),
    )


def effective_config(declaration: RunSpec, root: Root) -> CampaignConfig:
    """The ONE derivation of what a declaration runs: its patch laid over the defaults it filed. Today's supply a knob
    added since, whole, and never a key of one it filed: an evaluator's new part is no part of an older campaign's."""
    today, filed = defaults_config(root).model_dump(mode="json"), declaration.bench_defaults
    budget = declaration.whole_budget.model_dump()
    standing = {**today, **filed, "optimization": {**today["optimization"], **filed["optimization"], "budget": budget}}
    seed = {} if declaration.run_seed is None else {"run_seed": declaration.run_seed}
    sent = {**declaration.loop, **declaration.environment.target, **seed}
    laid = fold_layers(CAMPAIGN_RULE, [Layer("default", standing), Layer("campaign", sent)])
    return CampaignConfig.model_validate(laid.document)


def _unbudgeted(config: CampaignConfig) -> dict[str, Any]:
    """*config* as a fold document, less its budget: a declaration states the budget's axes apart."""
    return config.model_dump(mode="json", exclude={"optimization": {"budget"}})


class OuterArm(NamedTuple):
    """An L4 seat's arm: the edit it lays over the seat's campaign, and who wrote it."""

    edit: Mapping[str, Any]
    author: InputAuthor


class ConfigLayers(NamedTuple):
    """A run's config as a door hands it to the mint: its basis, the layers it is laid over (`defaults.yaml`'s, then the
    dataset's), the door's edit, the keys it SETS, and an L4 seat's arm over them (`pipeline_resolve.py::laid_config`
    lays each). `folded`, `block` and `config` are the door's own two layers, arm-free: only a seat lays an arm
    (`inner/spawn.py::_laid_seat`), and its layers reach `laid_config` alone, never a draft's block (`mint.py`), a
    draft's halves (`pipeline_resolve.py::DraftSource`) or a loop's config (`presentation/teleprompter.py`)."""

    basis: tuple[Layer[ParamLayer], ...]
    campaign: Mapping[str, Any]
    outer_arm: OuterArm | None = None

    @classmethod
    def of(cls, root: Root, dataset: DatasetDefinition, stated: CampaignLayer | None) -> ConfigLayers:
        return cls(dataset.campaign_layers, {}) if stated is None else cls.stating(root, stated)

    @classmethod
    def stating(cls, root: Root, stated: CampaignLayer) -> ConfigLayers:
        return cls.over_defaults(root, stated.model_dump(mode="json", exclude_unset=True))

    @classmethod
    def over_defaults(cls, root: Root, edit: Mapping[str, Any]) -> ConfigLayers:
        """*edit* laid over `defaults.yaml` alone, as a definition is."""
        return cls((Layer("default", campaign_defaults(root)),), edit)

    def over(self, optimization: Mapping[str, Any]) -> ConfigLayers:
        """*optimization*, sent beside the edit in one act: one patch, laid as one, each ``null`` typed kept in it, so it
        clears what the basis lays over the defaults."""
        layers = [Layer("campaign", self.campaign), Layer("campaign", {"optimization": dict(optimization)})]
        return self._replace(campaign=fold_layers(CAMPAIGN_RULE, layers, as_patch=True, one_act=True).document)

    def addressed(self) -> dict[str, Any]:
        """The edit, naming the optimizer its `nodes` are typed for: its own, else the one its basis runs."""
        loop = self.campaign.get("optimization") or {}
        if not loop.get("nodes") or loop.get("optimizer") is not None:
            return dict(self.campaign)
        runs = self.folded().document["optimization"]["optimizer"]
        return {**self.campaign, "optimization": {**loop, "optimizer": runs}}

    def folded(self) -> Folded[ParamLayer]:
        """What a ``null`` takes off, `defaults.yaml`'s shows through: every layer's fold, laid over it once more."""
        layers: list[Layer[ParamLayer]] = [*self.basis, Layer("campaign", self.campaign)]
        laid = fold_layers(CAMPAIGN_RULE, layers)
        whole = fold_layers(CAMPAIGN_RULE, [*self.basis[:1], replace(layers[-1], patch=laid.document)])
        return Folded(whole.document, {**whole.stamps, **laid.stamps})

    def block(self) -> dict[str, Any]:
        """Both layers' keys, the edit last: what an upload's Start records as its definition's
        ``campaign``, so a later campaign on it starts where this one did."""
        return self.folded().document

    def config(self, root: Root) -> CampaignConfig:
        """Both layers laid; the optimizer it names must select under *root*."""
        return selected_config(self.folded().document, root)[0]


def selected_config(
    document: Mapping[str, Any], root: Root, *, author: InputAuthor = InputAuthor.OPERATOR
) -> tuple[CampaignConfig, ManifestSelection]:
    """*document* read and its optimizer selected; a refusal is *author*'s, who laid its last layer."""
    try:
        out = CampaignConfig.model_validate(document)
    except ValidationError as exc:
        raise REFUSED_BY[author](validation_reason(exc, shown=1), code="campaign_config_invalid") from exc
    return out, select_optimizer(out.optimization, root, author=author)


@dataclass(frozen=True)
class DatasetDefinition(ResolvedDataset):
    """A resolved dataset with the definition it read, once: every read past the seam takes it."""

    pipeline: dict[str, Any]
    # Root first, `defaults.yaml`'s stamped `default`; folded by `campaign_config.py::CAMPAIGN_RULE`.
    campaign_layers: tuple[Layer[ParamLayer], ...]
    source: Source | None
    # Every answer is one of a fixed set, the labels its rows hold; unstated, they are open.
    fixed_answers: bool
    panel: dict[str, Any] | None
    # The deepest layer declaring a panel key: a local path the panel names resolves against it.
    panel_dir: Path | None
    # What ``pipeline.connector`` names (`connector_of`), read once where the definition is.
    owner: Connector | None
    # The side files, read with it: ``origin.yaml`` by node, ``task.md``, ``answer_terms.txt``.
    origin: dict[str, dict[str, str]]
    framing: DatasetFraming
    answer_terms: tuple[str, ...]

    @property
    def connector(self) -> str:
        """The owner's name, ``""`` where none is declared."""
        return "" if self.owner is None else self.owner.name

    @property
    def endpoint(self) -> str | None:
        """``pipeline.endpoint``: which of its connector's named addresses it runs on (`Endpoint`)."""
        return named if isinstance(named := self.pipeline.get("endpoint"), str) else None


def campaign_framing(
    stores: Stores, campaign_config: CampaignConfig, dataset: DatasetDefinition | None
) -> TaskDecomposition:
    return TaskDecomposition() if campaign_config.task_framing == "off" else committed_task_context(stores, dataset)


def committed_task_context(stores: Stores, dataset: DatasetDefinition | None) -> TaskDecomposition:
    """A PURE read, so identity may use it: a decomposition needs the cycle a mint is still computing.
    An upload's own framing wins; an install's yields to the one this tenant decomposed or edited,
    which the read-only tier cannot hold. A blank record is absent; one over budget is refused here."""
    if dataset is None:
        return TaskDecomposition()
    committed = dataset.framing.framing
    decomposed = stores.tenant_datasets.load_task_context(dataset.name)
    tiers = (committed, decomposed) if dataset.tier == "yours" else (decomposed, committed)
    framing = next((held for held in tiers if held), TaskDecomposition())
    framing.check_budget(source=f"{dataset.name}'s committed framing")
    return framing


def connector_of(pipeline: Mapping[str, Any]) -> Connector | None:
    """The connector *pipeline* names, ``None`` where it names none; one this PROCESS lacks raises,
    since its panel and identity are unreadable, never empty."""
    named = pipeline.get("connector")
    return connectors.CONNECTORS.get(str(named)) if named else None


def with_node_templates(pipeline: Mapping[str, Any]) -> dict[str, Any]:
    connector = connector_of(pipeline)
    nodes = pipeline.get("nodes") or {}
    if connector is None or not nodes:
        return dict(pipeline)
    templates = connector.node_templates
    return {
        **pipeline,
        "nodes": {
            n: merge_node_blocks({n: dict(templates[n])}, {n: block})[n] if n in templates else block
            for n, block in nodes.items()
        },
    }


def read_dataset_definition(dataset: ResolvedDataset) -> DatasetDefinition | None:
    if not is_dataset_dir(dataset.directory):
        return None
    return parse_definition(
        dataset,
        definition_layers(dataset),
        origin=read_dataset_origin(dataset),
        framing=read_dataset_framing(dataset),
        answer_terms=read_answer_terms_file(dataset.directory),
    )


def parse_definition(
    dataset: ResolvedDataset,
    layers: Sequence[tuple[Path, Mapping[str, Any]]],
    *,
    origin: dict[str, dict[str, str]],
    framing: DatasetFraming,
    answer_terms: tuple[str, ...],
) -> DatasetDefinition:
    """Per section, root first: ``pipeline`` replaces its top-level keys and merges its nodes,
    ``campaign`` layers depth-first, ``source`` folds untyped, the deepest ``fixed_answers`` stands, ``panel`` by ``panel_rule`` (the
    ``card`` is the listing's, `listing_card`); its connector's node templates lie under the nodes (`with_node_templates`).
    A layer that is no definition layer raises ``FileUnreadableError`` by its path."""
    top: dict[str, Any] = {}
    nodes: dict[str, Any] = {}
    campaign: list[Layer[ParamLayer]] = []
    defaults = dataset.install_root / DEFAULTS_FILE
    sources: list[Layer[str]] = []
    panels: list[Layer[str]] = []
    panel_dir: Path | None = None
    fixed_answers = False
    for path, layer in layers:
        pipeline = definition_section(layer, "pipeline")
        nodes = merge_node_blocks(nodes, pipeline.get("nodes") or {})
        top |= {k: v for k, v in pipeline.items() if k != "nodes"}
        stamp: ParamLayer = "default" if path == defaults else "dataset"
        campaign.append(Layer(stamp, definition_section(layer, "campaign")))
        sources.append(Layer("source", definition_section(layer, "source")))
        fixed_answers = layer.get("fixed_answers", fixed_answers)
        if "panel" in layer:
            panels.append(Layer("panel", definition_section(layer, "panel")))
            panel_dir = path.parent
    if nodes:
        top["nodes"] = nodes
    owner = connector_of(top)
    panel = fold_layers(owner.panel_rule, panels).document if owner and owner.owns_panel else None
    return DatasetDefinition(
        dataset.name,
        dataset.directory,
        dataset.tier,
        dataset.tier_root,
        dataset.install_root,
        with_node_templates(top),
        tuple(campaign),
        Source.of(fold_layers(untyped_rule, sources).document),
        fixed_answers,
        panel or None,
        panel_dir,
        owner,
        origin,
        framing,
        answer_terms,
    )


@dataclass(frozen=True)
class RunnableDefinition(DatasetDefinition):
    owner: Connector


def runnable_definition(dataset: ResolvedDataset) -> RunnableDefinition:
    """One naming its backend; raises typed: a bare ``ValueError`` becomes a 500 the webapp retries forever."""
    return _runnable(read_dataset_definition(dataset), dataset)


def _runnable(definition: DatasetDefinition | None, dataset: ResolvedDataset) -> RunnableDefinition:
    if definition is None or definition.owner is None:
        raise OperatorInputError(
            f"pipeline.connector missing or empty in {dataset.directory / DEFINITION_FILE}",
            code="pipeline_config_invalid",
            details={"dataset_dir": str(dataset.directory)},
        )
    return RunnableDefinition(**vars(definition))


def draft_definition(stores: Stores, draft: DraftFile, documents: DefinitionDocuments | None) -> RunnableDefinition:
    """What a check-in's Start runs on before anything lands: a reused dataset's definition, its
    answer terms the draft's where the account owns it; an upload's parsed from *documents*, what
    `dataset_access.py::write_own_definition` writes, so it equals its read-back."""
    terms, roots = _dedup_terms(draft.answer_terms), stores.dataset_roots
    if isinstance(draft.basis, DatasetBasis):
        read = runnable_definition(resolve_dataset(roots, draft.basis.dataset))
        owned = bool(terms) and own_definition(roots, read.name) is not None
        return replace(read, answer_terms=terms) if owned else read
    assert documents is not None, "an upload's Start writes its definition's documents"
    # The writer's own claim, asked before the mint's refusals: a held name is refused as itself,
    # and one the account holds is new to this upload unless its own earlier landing wrote it.
    own = own_definition(roots, draft.slug)
    held = None if own is None else read_dataset_definition(own)
    new = held is not None and held.source != Source.of(documents.source)
    claim_own_definition(roots, draft.slug, new=new)
    return documents_definition(roots, documents, answer_terms=terms)


def documents_definition(
    roots: DatasetRoots, documents: DefinitionDocuments, *, answer_terms: tuple[str, ...] = ()
) -> RunnableDefinition:
    """*documents* read as their file will be, before it is written: one its reader would refuse, or
    that names no backend, raises here and leaves nothing on disk."""
    dataset = tenant_dataset(documents.slug, roots.own / documents.slug, roots.install)
    leaf = dataset.directory / DEFINITION_FILE
    try:
        DefinitionLayer.model_validate(documents.sections)
    except ValidationError as exc:
        raise OperatorInputError(
            f"the definition of {documents.slug} is refused, nothing written: {validation_reason(exc, shown=3)}",
            code="pipeline_config_invalid",
        ) from exc
    framing = render_framing_file(documents.description, documents.framing)
    parsed = parse_definition(
        dataset,
        [*((p, layer) for p, layer in definition_layers(dataset) if p != leaf), (leaf, documents.sections)],
        origin=documents.origin,
        framing=dataset_framing(framing.encode("utf-8")),
        # A landing without terms leaves the file an earlier one wrote.
        answer_terms=answer_terms or read_answer_terms_file(dataset.directory),
    )
    return _runnable(parsed, dataset)


@dataclass(frozen=True)
class PanelRead:
    # The connector's `experiment_model`.
    experiment: BaseModel
    # Where the panel was read: a local path it names resolves against it.
    directory: Path


def _declared_panel(stores: Stores, dataset: DatasetDefinition) -> tuple[dict[str, Any], Path] | None:
    materialized = stores.tenant_datasets.materialized_panel_dir(dataset.name)
    held = read_file(
        materialized / MATERIALIZED_PANEL_FILE, lambda raw: MATERIALIZED_PANEL.validate_python(parse_yaml(raw))
    )
    if held is not None:
        return held, materialized
    if dataset.panel is None or dataset.panel_dir is None:
        return None
    return dataset.panel, dataset.panel_dir


def dataset_experiment(stores: Stores, dataset: DatasetDefinition, connector: Connector) -> PanelRead | None:
    """A panel a source recipe materialized into the tenant tier, else the definition's own. One
    materialized on no machine yet is ``None``, not an error; a malformed one is."""
    if not connector.owns_panel:
        return None
    if (declared := _declared_panel(stores, dataset)) is None:
        return None
    panel, directory = declared
    return PanelRead(connector.experiment(stores, panel), directory)
