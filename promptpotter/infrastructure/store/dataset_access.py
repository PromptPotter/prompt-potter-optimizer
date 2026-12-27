"""Install content carries NO capability check: gating bytes that ship protects nothing."""

import copy
import functools
import re
from collections.abc import Mapping
from dataclasses import dataclass
from itertools import count
from pathlib import Path
from typing import Annotated, Any, Literal

import yaml
from pydantic import Field, StrictBool, StringConstraints, TypeAdapter, ValidationError

from promptpotter.domain.dataset_name import validate_dataset_name
from promptpotter.domain.draft_edit import CampaignLayer
from promptpotter.domain.pipeline_schema import DEFAULT_PIPELINE
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.infrastructure.store.io import (
    parse_yaml,
    rmtree_robust,
    unlink_robust,
    write_bytes,
    write_text,
    write_yaml,
)
from promptpotter.infrastructure.store.read_model import derived, read_file
from promptpotter.infrastructure.store.root import DatasetRoots, Root
from promptpotter.shared.errors import (
    DatasetAccessError,
    FileKind,
    FileUnreadableError,
    PayloadInvalidError,
    SlugTakenError,
    validation_reason,
)

DEFINITION_FILE = "dataset.yaml"
FAMILY_FILE = "family.yaml"
DEFAULTS_FILE = "defaults.yaml"
FRAMING_FILE = "task.md"
ORIGIN_FILE = "origin.yaml"
MATERIALIZED_PANEL_FILE = "panel.yaml"
# What laid the panel beside it (`loaders.py::build_panel`): a panel whose stamp differs is laid again.
PANEL_STAMP_FILE = "panel.stamp"
# A connector panel a source recipe materialized: the experiment the connector resolves.
MATERIALIZED_PANEL: TypeAdapter[dict[str, Any]] = TypeAdapter(Annotated[dict[str, Any], Field(min_length=1)])

# Where a definition lives says what it is: an account's own upload, what the install ships, or
# research and test tooling no wheel carries (`config/paths.py::research_datasets_root`).
DatasetTier = Literal["yours", "install", "research"]


@dataclass(frozen=True)
class ResolvedDataset:
    """A dataset name resolved ONCE to the tier that holds it: every read of the dataset takes this,
    so none re-decides which directory answers, nor which layers lie under it."""

    name: str
    directory: Path
    tier: DatasetTier
    # The tier's root, below which a `family.yaml` is a layer; `None` on an account's own, which
    # no tenant can lay a family under.
    tier_root: Path | None
    # The install's tier, whose ``defaults.yaml`` every definition is laid over, whatever tier holds it.
    install_root: Path


def tenant_dataset(name: str, directory: Path, install_root: Path) -> ResolvedDataset:
    return ResolvedDataset(name, directory, "yours", None, install_root)


def install_dataset(install_root: Path, name: str) -> ResolvedDataset:
    return ResolvedDataset(name, install_root / name, "install", install_root, install_root)


def is_dataset_dir(dataset_dir: Path) -> bool:
    return (dataset_dir / DEFINITION_FILE).is_file()


def _holds_definition(directory: Path) -> bool:
    return is_dataset_dir(directory) or (directory / FAMILY_FILE).is_file()


def definition_chain(dataset: ResolvedDataset) -> list[Path]:
    """The directories a definition is laid from, root first: the install's tier (its ``defaults.yaml``,
    `campaign_defaults`'s one home), every directory strictly between the tier root and the leaf holding ``family.yaml``
    or a ``dataset.yaml``, then the leaf; a plain directory between them is a path segment, never a layer. An account's
    own has no tier root, so it is its leaf over the defaults alone: no family lies under it."""
    return [dataset.install_root, *(d for d in _between(dataset) if _holds_definition(d)), dataset.directory]


def _between(dataset: ResolvedDataset) -> list[Path]:
    root = dataset.tier_root
    return [d for d in reversed(dataset.directory.parents) if root and d.is_relative_to(root) and d != root]


def _layer_file(directory: Path, leaf: Path) -> Path:
    if directory == leaf or is_dataset_dir(directory):
        return directory / DEFINITION_FILE
    return directory / (FAMILY_FILE if (directory / FAMILY_FILE).is_file() else DEFAULTS_FILE)


def definition_files(dataset: ResolvedDataset) -> list[Path]:
    """Every file a definition reads, so a cache keyed on them sees any layer's edit."""
    return [_layer_file(d, dataset.directory) for d in definition_chain(dataset)]


def definition_places(dataset: ResolvedDataset) -> list[Path]:
    """What a definition's version stands on: each file it reads, and in each directory above it, the install's
    root included, either file that would be that one's layer, standing or not, so a wait hears a layer appear."""
    layers = (d / name for d in (dataset.install_root, *_between(dataset)) for name in (FAMILY_FILE, DEFINITION_FILE))
    return list(dict.fromkeys((*definition_files(dataset), *layers)))


class DatasetCard(FrozenModel):
    """What a listing calls the dataset: product copy the definition declares, each part non-blank text."""

    title: Annotated[str, StringConstraints(pattern=r"\S")]
    summary: Annotated[str, StringConstraints(pattern=r"\S")]


class DefinitionLayer(StrictModel):
    """One layer of a definition as its reader parses it: ``campaign`` (a retired knob refuses) and ``card`` typed;
    ``pipeline``, ``source`` and ``panel`` open mappings, typed only on the fold of every layer."""

    campaign: CampaignLayer | None = None
    card: DatasetCard | None = None
    pipeline: dict[str, Any] | None = None
    source: dict[str, Any] | None = None
    # Every answer is one of a fixed set, whose labels the solver is then shown; unsaid, a check-in asks.
    fixed_answers: StrictBool | None = None
    panel: dict[str, Any] | None = None


def definition_layer(raw: bytes) -> dict[str, Any] | None:
    """One layer of a definition, ``None`` where the file is empty; the mapping as written once it reads as one."""
    data = parse_yaml(raw)
    if data is None:
        return None
    try:
        DefinitionLayer.model_validate(data)
    except ValidationError as exc:
        raise ValueError(validation_reason(exc, shown=3)) from None
    return dict(data)


def _read_layer(path: Path) -> dict[str, Any] | None:
    """*path*'s layer, parsed once per file signature (every session open reads its definition): the
    caller's own deep copy, since the parse is shared."""
    layer = derived(
        ("definition_layer", path), of=[path], compute=lambda: read_file(path, definition_layer, FileKind.STORED_CONFIG)
    )
    return copy.deepcopy(layer)


def definition_layers(dataset: ResolvedDataset) -> list[tuple[Path, dict[str, Any]]]:
    """Each layer file read whole: one that is no definition layer is refused by its path."""
    return [(path, layer) for path in definition_files(dataset) if (layer := _read_layer(path)) is not None]


def definition_section(layer: Mapping[str, Any], key: str) -> dict[str, Any]:
    return dict(layer.get(key) or {})


def _card(section: Mapping[str, str]) -> DatasetCard:
    """A read card as a listing shows it: its title stripped, its summary on one line."""
    return DatasetCard(title=section["title"].strip(), summary=" ".join(section["summary"].split()))


def listing_card(dataset: ResolvedDataset) -> DatasetCard | None:
    """The deepest layer's ``card``, standing whole; ``None`` where none declares one."""
    if not is_dataset_dir(dataset.directory):
        return None
    cards = [layer["card"] for _, layer in definition_layers(dataset) if layer.get("card")]
    return _card(cards[-1]) if cards else None


def campaign_defaults(root: Root) -> dict[str, Any]:
    """The shipped ``campaign`` defaults every upload's draft is laid over, as every install definition is."""
    layer = _read_layer(root.install_datasets_root / DEFAULTS_FILE)
    assert layer is not None, "the wheel ships `defaults.yaml`"
    return definition_section(layer, "campaign")


def declared_pipelines(declaration: Mapping[str, Any]) -> dict[str, list[str]]:
    """A ``default`` left undeclared is every declared node in order, as the schema parser reads it."""
    nodes = declaration.get("nodes") or {}
    declared = {
        str(name): [str(step) for step in steps or []] for name, steps in (declaration.get("pipelines") or {}).items()
    }
    return ({DEFAULT_PIPELINE: [str(node) for node in nodes]} if nodes else {}) | declared


_FRONT_MATTER = re.compile(r"\A---\r?\n(.*?)^---\r?\n?", re.DOTALL | re.MULTILINE)


@dataclass(frozen=True)
class DatasetFraming:
    description: str
    # The front matter decomposed; blank where none is committed, which leaves the body to decompose.
    framing: TaskDecomposition


def dataset_framing(raw: bytes) -> DatasetFraming:
    # Newlines as a text-mode read gives them.
    text = raw.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
    m = _FRONT_MATTER.match(text)
    if m is None:
        return DatasetFraming(text.strip(), TaskDecomposition())
    try:
        fields = parse_yaml(m.group(1)) or {}
    except ValueError as exc:
        raise ValueError(f"front matter is {exc}") from exc
    if not isinstance(fields, dict):
        raise ValueError("front matter must be a mapping")
    body = text[m.end() :].strip()
    framing = TaskDecomposition.from_dict(fields)
    # Blank fields commit nothing: the shape `render_framing_file` writes, read back the same.
    if not framing:
        return DatasetFraming(body, TaskDecomposition())
    return DatasetFraming(body, TaskDecomposition.from_dict({**fields, "raw_description": body}))


def read_framing_file(path: Path | None) -> DatasetFraming:
    framing = None if path is None else read_file(path, dataset_framing, FileKind.STORED_CONFIG)
    return DatasetFraming("", TaskDecomposition()) if framing is None else framing


def read_dataset_framing(dataset: ResolvedDataset) -> DatasetFraming:
    """The dataset's own ``task.md``, else its nearest family's."""
    held = (d / FRAMING_FILE for d in reversed(definition_chain(dataset)))
    return read_framing_file(next((path for path in held if path.is_file()), None))


def check_shipped_framings(root: Root) -> None:
    """Every shipped tier's committed ``task.md`` within its budget, checked where a process door opens
    its root (`landing.py::entry_root`): one over it refuses every process, never a launch on its dataset
    at mint."""
    for tier in filter(None, (root.install_datasets_root, root.research_datasets_root)):
        _check_tier_framings(tier)


@functools.cache
def _check_tier_framings(tier: Path) -> None:
    """Once per process per tier: shipped files do not change under a running process, and L4's inner
    runs enter in-process."""
    for path in sorted(tier.rglob(FRAMING_FILE)):
        read_framing_file(path).framing.check_budget(source=path.relative_to(tier).as_posix())


def render_framing_file(description: str, framing: TaskDecomposition) -> str:
    """The one writer of ``task.md``'s shape: front matter only where a field is set."""
    body = description.strip() + "\n"
    fields = {k: v for k, v in framing.to_dict().items() if k != "raw_description" and v}
    if not fields:
        return body
    head = yaml.safe_dump(fields, sort_keys=False, allow_unicode=True, width=100)
    return f"---\n{head}---\n{body}"


_ORIGIN_LAYER: TypeAdapter[dict[str, dict[str, str]]] = TypeAdapter(dict[str, dict[str, str]])


def origin_layer(raw: bytes) -> dict[str, dict[str, str]] | None:
    """Each node's starting prompt, `{node: {field: text}}`; ``None`` where the file is empty."""
    data = parse_yaml(raw)
    if data is None:
        return None
    try:
        return _ORIGIN_LAYER.validate_python(data)
    except ValidationError as exc:
        raise ValueError(f"maps each node to its prompt's text fields: {validation_reason(exc, shown=3)}") from None


def read_dataset_origin(dataset: ResolvedDataset) -> dict[str, dict[str, str]]:
    """Starting prompts keyed by node; a family's entry is the default for a node it names."""
    out: dict[str, dict[str, str]] = {}
    for directory in definition_chain(dataset):
        origin = directory / ORIGIN_FILE
        if (layer := read_file(origin, origin_layer, FileKind.STORED_CONFIG)) is not None:
            out |= layer
    return out


def _holders(roots: DatasetRoots, name: str) -> list[ResolvedDataset]:
    """Each tier holding a definition *name*, in reading order: tenant, then install, then
    research; raises ``ValueError`` on a name no tier could hold."""
    validate_dataset_name(name)
    own, install, research = roots
    tiers = [tenant_dataset(name, own / name, install), install_dataset(install, name)]
    if research is not None:
        tiers.append(ResolvedDataset(name, research / name, "research", research, install))
    return [dataset for dataset in tiers if is_dataset_dir(dataset.directory)]


def own_definition(roots: DatasetRoots, slug: str) -> ResolvedDataset | None:
    """THE read of a name the account holds: its definition, where its own tier is the first
    holding *slug*; ``None`` for a name it does not hold, or no name at all."""
    try:
        held = _holders(roots, slug)
    except ValueError:
        return None
    return held[0] if held and held[0].tier == "yours" else None


def claim_own_definition(roots: DatasetRoots, slug: str, *, new: bool) -> None:
    """THE claim on the name of an account's definition: refused where the install or research tier holds it, since the
    account's would shadow theirs. A re-write of a name the account holds is admitted; *new* is a draft naming a dataset
    the account does not hold yet, refused where it does. The suggestion is a name no tier holds."""
    held = _holders(roots, slug)
    if held and (new or held[0].tier != "yours"):
        free = next(f"{slug}-{n}" for n in count(2) if not _holders(roots, f"{slug}-{n}"))
        raise SlugTakenError(slug, free)


@dataclass(frozen=True)
class DefinitionDocuments:
    """An account's definition as its one writer takes it (`write_own_definition`): a host's
    (`embedded_run.py::run_campaign`) or an upload's Start (`mint.py::upload_documents`)."""

    slug: str
    source: dict[str, Any]
    pipeline: dict[str, Any]
    campaign: dict[str, Any]
    description: str
    framing: TaskDecomposition
    origin: dict[str, dict[str, str]]
    fixed_answers: bool | None = None

    @property
    def sections(self) -> dict[str, Any]:
        """Its ``dataset.yaml``."""
        stated = {} if self.fixed_answers is None else {"fixed_answers": self.fixed_answers}
        return {"source": self.source, **stated, "pipeline": self.pipeline, "campaign": self.campaign}


def write_own_definition(roots: DatasetRoots, documents: DefinitionDocuments) -> Path:
    """THE writer of an account's definition, claimed over every tier (`claim_own_definition`).
    WHOLE files: no family lies under the tenant tier, only the install's defaults."""
    claim_own_definition(roots, documents.slug, new=False)
    dst = roots.own / documents.slug
    staged = dst / _STAGED_DIR
    rmtree_robust(staged)
    write_text(staged / FRAMING_FILE, render_framing_file(documents.description, documents.framing))
    if documents.origin:
        write_yaml(staged / ORIGIN_FILE, documents.origin)
    write_yaml(staged / DEFINITION_FILE, documents.sections)
    # The commit: from here the swap is laid whole, by this call or by the landing.
    staged.rename(dst / DEFINITION_SWAP_DIR)
    complete_definition_swap(dst / DEFINITION_SWAP_DIR)
    return dst


def state_fixed_answers(roots: DatasetRoots, slug: str, said: bool) -> None:
    """What a check-in said of the answers, on its one line of the definition the account holds: a person's file, whose
    comments stand."""
    path, line = roots.own / slug / DEFINITION_FILE, f"fixed_answers: {str(said).lower()}"
    text, stated = re.subn(r"(?m)^fixed_answers:.*$", line, path.read_text(encoding="utf-8"))
    write_text(path, text if stated else f"{text.rstrip()}\n{line}\n")


def delete_own_definition(roots: DatasetRoots, slug: str) -> None:
    """The definition the account holds, its side files with it; the rows it cut stay banked, as its campaigns drew them."""
    if own_definition(roots, slug) is None:
        raise dataset_not_found(roots, slug)
    rmtree_robust(roots.own / slug)


_STAGED_DIR = ".staged"
DEFINITION_SWAP_DIR = ".swap"
# Definition last: its file is what makes the directory a dataset.
_DEFINITION_SET = (FRAMING_FILE, ORIGIN_FILE, DEFINITION_FILE)


def complete_definition_swap(swap: Path) -> None:
    """Re-lays a committed swap whole, so a torn one completes on any re-run: a file it lacks goes."""
    for name in _DEFINITION_SET:
        if (swap / name).is_file():
            write_bytes(swap.parent / name, (swap / name).read_bytes())
        else:
            unlink_robust(swap.parent / name)
    rmtree_robust(swap)


def dataset_not_found(roots: DatasetRoots, name: str) -> DatasetAccessError:
    """The one 404 for a dataset *name* this caller may not start: an unoffered name reads
    exactly as an absent one, so the answer never says which."""
    return DatasetAccessError(name, research_tier=roots.research is not None)


def resolve_dataset(roots: DatasetRoots, name: str) -> ResolvedDataset:
    """The first tier holding *name*, in reading order: an account's own shadows the install's,
    which shadows the research tier's."""
    try:
        held = _holders(roots, name)
    except ValueError as exc:
        raise dataset_not_found(roots, name) from exc
    if held:
        return held[0]
    raise dataset_not_found(roots, name)


# What resolving a name to its `authored.py::runnable_definition` raises: each reader that answers it unread.
DEFINITION_READ_ERRORS = (DatasetAccessError, FileUnreadableError, PayloadInvalidError)


def definition_names(root: Path) -> list[str]:
    """Every dataset defined under *root*, by its name; a directory no name may spell is none."""
    out: list[str] = []
    for path in sorted(root.rglob(DEFINITION_FILE)):
        name = path.parent.relative_to(root).as_posix()
        try:
            validate_dataset_name(name)
        except ValueError:
            continue
        out.append(name)
    return out


@dataclass(frozen=True)
class DatasetRef:
    dataset: ResolvedDataset
    # `None` on an account's own, which declares none, and on a malformed definition, which the
    # listing's reading reports.
    card: DatasetCard | None


def list_readable_datasets(roots: DatasetRoots) -> list[DatasetRef]:
    """An account's own, then the install's named unlike them: each name once, as it resolves.
    The research tier is never listed."""
    own = definition_names(roots.own)
    shipped = definition_names(roots.install) if roots.install.is_dir() else []
    return [
        *(_dataset_ref(tenant_dataset(slug, roots.own / slug, roots.install)) for slug in own),
        *(_dataset_ref(install_dataset(roots.install, name)) for name in shipped if name not in own),
    ]


def _dataset_ref(dataset: ResolvedDataset) -> DatasetRef:
    try:
        return DatasetRef(dataset, listing_card(dataset))
    except FileUnreadableError:
        return DatasetRef(dataset, None)
