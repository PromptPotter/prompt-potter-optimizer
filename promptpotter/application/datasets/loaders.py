import annotationlib
import functools
import json
import random
import sys
import typing
from collections.abc import Callable, Container, Iterable, Mapping
from dataclasses import dataclass, replace
from decimal import Decimal
from pathlib import Path
from types import CodeType, FunctionType
from typing import Any

import httpx

from promptpotter.application.datasets.authored import DatasetDefinition, dataset_experiment, read_dataset_definition
from promptpotter.application.datasets.tabular_ingest import materialize_samples, read_kept_table
from promptpotter.connectors.protocol import PanelRecipe
from promptpotter.domain.archive_row import ArchiveEntry
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.dataset_source import (
    BANK_SEED,
    PANEL_RECIPES,
    Recipe,
    Source,
    SourceKind,
    row_value,
    stratified,
)
from promptpotter.domain.dataset_start import StartBlock, unstartable
from promptpotter.domain.pipeline_schema import PipelineSchema
from promptpotter.domain.search_point import JobSearchPoint
from promptpotter.infrastructure.dataset_hub import source_file, source_rows
from promptpotter.infrastructure.store.dataset_access import MATERIALIZED_PANEL_FILE, PANEL_STAMP_FILE, resolve_dataset
from promptpotter.infrastructure.store.io import unlink_robust, write_bytes
from promptpotter.infrastructure.store.lines import derived, read_rows
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.tenant_dataset_store import AddedRow
from promptpotter.shared.errors import DatasetAccessError, OperatorInputError, PotterError
from promptpotter.shared.hashing import ADDRESS_HEX, normalized_tree, stable_hash, top_level_defs

Row = dict[str, Any]
Drawn = tuple[str, str]


def samples_from_dicts(items: list[dict[str, Any]]) -> list[Sample]:
    return [Sample.from_dict(item, fallback_id=i) for i, item in enumerate(items)]


def kept_rows(samples: list[Sample]) -> list[Sample]:
    # No row labelled = a verifier-graded dataset, which dropping unlabelled rows would empty.
    labelled = any(s.ground_truth for s in samples)
    return [s for s in samples if s.query and (s.ground_truth or not labelled)]


def sample_dataset(dataset: list[Sample], sample_size: int) -> list[Sample]:
    """A prefix, never a draw: the bank is shuffled at creation."""
    if sample_size <= 0:
        raise ValueError(f"sp_budget_origin must be > 0, got {sample_size}")
    return dataset[:sample_size]


def _query_and_truth(row: Row) -> Drawn:
    truth = row["ground_truth"]
    # An object gold is graded field by field (`field`, `keys`, `same`): its one spelling keys the sample.
    if isinstance(truth, dict):
        truth = json.dumps(truth, ensure_ascii=False, separators=(",", ":"))
    return row["query"], truth


@dataclass(frozen=True, slots=True)
class BankLoader:
    rows: Callable[[], list[Row]]
    # `sample_dataset` takes a PREFIX, so a source-ordered bank is shuffled once, here, when its
    # definition says so (`source.shuffled`).
    shuffled: bool
    draw: Callable[[Row], Drawn] = _query_and_truth
    cap: int | None = None
    bench_tail: BankLoader | None = None
    # The columns of a row its question keeps (`source.keeps`).
    keeps: tuple[str, ...] = ()

    def load(self) -> list[Sample]:
        rows = self.rows()
        if self.shuffled:
            random.Random(BANK_SEED).shuffle(rows)
        # A sample is its content, so a source repeating a row would bank one sample twice.
        drawn: dict[tuple[Any, ...], str] = {}
        for row in rows:
            query, truth = self.draw(row)
            kept = ((name, "" if (at := row_value(row, name)) is None else _cell(at)) for name in self.keeps)
            if drawn.setdefault((query, *kept), truth) != truth:
                raise OperatorInputError(f"the source answers one query two ways: {query[:80]!r}")
        samples = [
            Sample(id=i, query=query, ground_truth=truth, kept_columns=dict(kept) or None)
            for i, ((query, *kept), truth) in enumerate(list(drawn.items())[: self.cap])
        ]
        if self.bench_tail is None:
            return samples
        return samples + [
            row.model_copy(update={"id": len(samples) + row.id, "held_out": True}) for row in self.bench_tail.load()
        ]


def _bank(src: Source, rows: Callable[[], list[Row]], draw: Callable[[Row], Drawn] = _query_and_truth) -> BankLoader:
    return BankLoader(rows, bool(src["shuffled"]), draw, cap=src.get("cap"), keeps=tuple(src.get("keeps", ())))


def _plain_number(value: float) -> str:
    # `GSM8K_ANSWER_RE` reads no exponent, which is what `repr` makes of a large or tiny float.
    return str(int(value)) if value.is_integer() else format(Decimal(repr(value)), "f")


def _cell(value: object) -> str:
    return _plain_number(value) if isinstance(value, float) else str(value)


def _columns(src: Source) -> BankLoader:
    """Two columns of a hub split: `query` and `truth` name them, `truth_prefix` leads the answer, and `where` names a
    boolean column a row must hold. A `query` holding `{column}` is a template over the row, and `data_files` picks
    files of a repo whose files share no schema. A class-label truth reads as its name. `paragraphs: {column, title,
    text}` replaces a struct column of parallel lists with its `"{title}: {text}"` paragraphs before the template is
    formatted. `stratum` cuts the split per stratum (`dataset_source.py::stratified`), and `held_per_stratum` appends that held cut as the
    bench tail."""
    query, truth, prefix = src["query"], src["truth"], src.get("truth_prefix", "")
    where, paragraphs = src.get("where"), src.get("paragraphs")

    def rows() -> list[Row]:
        return [row for row in source_rows(src, names=(truth, *src.get("keeps", ()))) if where is None or row[where]]

    def query_of(row: Row) -> str:
        if paragraphs is not None:
            lists = row[paragraphs["column"]]
            joined = "\n\n".join(
                f"{title}: {''.join(text)}"
                for title, text in zip(lists[paragraphs["title"]], lists[paragraphs["text"]], strict=True)
            )
            row = {**row, paragraphs["column"]: joined}
        return str(query).format_map(row) if "{" in str(query) else str(row[query])

    def draw(row: Row) -> Drawn:
        return query_of(row), f"{prefix}{_cell(row[truth])}"

    if "stratum" not in src.params:
        return _bank(src, rows, draw)
    cut = _bank(src, lambda: stratified(rows(), src, held=False, seed=BANK_SEED), draw)
    tail = (
        replace(cut, rows=lambda: stratified(rows(), src, held=True, seed=BANK_SEED), cap=None)
        if "held_per_stratum" in src.params
        else None
    )
    return replace(cut, bench_tail=tail)


def _table(src: Source) -> BankLoader:
    """An upload's `query` and `truth` columns, less the rows `leaves_out` numbers from 1."""
    path, left_out = Path(src.repo), frozenset(src.get("leaves_out", ()))

    def rows() -> list[Row]:
        table = read_kept_table(path)
        materialize_samples(table, query_col=src["query"], ground_truth_col=src["truth"])
        return [row for number, row in enumerate(table.rows, start=1) if number not in left_out]

    keeps = tuple(src.get("keeps", ()))
    return BankLoader(rows, False, lambda row: (row[src["query"]], row[src["truth"]]), keeps=keeps)


def numbered_rows(stores: Stores, src: Source | None, named: str) -> list[Sample]:
    """The rows of an upload its key *named* numbers, each as a question alone: `leaves_out`, which its starting prompt
    quotes, or `shown`, which its check-in's model read."""
    if src is None or not (numbers := src.get(named, ())):
        return []
    rows, keeps = read_kept_table(stores.tenant_datasets.upload_path(src.repo)).rows, src.get("keeps", ())
    left = [(rows[number - 1][src["query"]], {name: rows[number - 1][name] for name in keeps}) for number in numbers]
    return [Sample(id=0, query=query, ground_truth=None, kept_columns=kept or None) for query, kept in left]


def _rows(src: Source) -> BankLoader:
    # The rows themselves, inline: a hand-authored bank small enough to ship as its definition.
    return _bank(src, lambda: [dict(row) for row in src["items"]])


BANK_RECIPES: dict[str, Callable[[Source], BankLoader]] = {"columns": _columns, "rows": _rows, "table": _table}


def _source_identity(recipe: Callable[..., object], src: Source) -> str:
    """What *recipe* run on *src* measures: the `source:` section as data, the seed, and the code the recipe calls."""
    return stable_hash(
        [_recipe_code(recipe), BANK_SEED, src.recipe, src.kind.value, src.repo, src.rev, dict(src.params)],
        length=ADDRESS_HEX,
    )


@functools.cache
def _recipe_code(recipe: Callable[..., object]) -> str:
    """The code *recipe* calls, prose stripped, digested def by def, once per process: it runs what it imported."""
    held = functools.cache(lambda module: top_level_defs(Path(str(sys.modules[module].__file__)).read_text("utf-8")))
    # A statement binding several names is stripped once, since the strip is in place.
    normal = functools.cache(normalized_tree)
    code = []
    for module, name in sorted(_reached(recipe, set(), held)):
        if name in (defs := held(module)):
            code.append((module, name, normal(defs[name])))
        elif not name.startswith("__"):
            raise ValueError(f"`{module}.{name}` is code a recipe runs and holds no top-level def to digest")
    return stable_hash(code)


def cut_identity(src: Source) -> str:
    """A new ``rev``, a cut parameter, the seed or an edit to a def the recipe calls cuts a bank of its own."""
    return _source_identity(BANK_RECIPES[src.recipe], src)


def _repo_file(src: Source, out_dir: Path) -> None:
    """One file of a GitHub repo, verbatim, as the panel: JSON is YAML, and a byte-for-byte copy is
    what "their panel" means."""
    write_bytes(out_dir / MATERIALIZED_PANEL_FILE, source_file(src, src["path"]).encode("utf-8"))


CORE_PANEL_RECIPES: dict[str, PanelRecipe] = {
    "repo_file": PanelRecipe(_repo_file, lambda _src: None, Recipe(("path", "tasks")))
}
"""A recipe that BUILDS a connector-owned panel and the task directories it names, into the tenant
tier; a connector declares its own beside these (`Connector.panel_recipes`), one roster (`PANEL_RECIPES`)."""


def _annotated(annotation: object) -> list[type]:
    """The classes an annotation names, through `X | None` and `list[X]`."""
    if args := typing.get_args(annotation):
        return [cls for arg in args for cls in _annotated(arg)]
    return [annotation] if isinstance(annotation, type) else []


def _reached(
    value: object, seen: set[object], held: Callable[[str], Container[str]], package: str = ""
) -> set[tuple[str, str]]:
    """The `(module, top-level name)` of every def whose code *value* runs, through the globals it
    names (*held* a module's), its nested code, closures, the members and annotated classes of a class, within the
    top-level package of the first value (a dependency's version is the install's, not the recipe's)."""
    if not isinstance(value, FunctionType | type) or value in seen:
        return set()
    package = package or value.__module__.partition(".")[0]
    if value.__module__.partition(".")[0] != package:
        return set()
    seen.add(value)
    module = value.__module__
    reached = {(module, value.__qualname__.partition(".")[0])}
    if isinstance(value, type):
        parts = [getattr(m, "fget", None) or getattr(m, "__func__", m) for m in list(vars(value).values())]
    else:
        parts = [cell.cell_contents for cell in value.__closure__ or ()]
        parts += [
            cls
            for ann in annotationlib.get_annotations(value, format=annotationlib.Format.FORWARDREF).values()
            for cls in _annotated(ann)
        ]
        codes = [value.__code__]
        while codes:
            code = codes.pop()
            for name in code.co_names:
                if name in value.__globals__:
                    named = value.__globals__[name]
                    parts.append(named)
                    if name in held(module) and not isinstance(named, FunctionType | type):
                        reached.add((module, name))
            codes.extend(c for c in code.co_consts if isinstance(c, CodeType))
    return reached.union(*(_reached(part, seen, held, package) for part in parts))


def _load(stores: Stores, src: Source) -> list[Sample]:
    """What *src* cuts, each question `shown` to a check-in's model kept off the bench."""
    shown = {row.question_key for row in numbered_rows(stores, src, "shown")}
    if src.kind is SourceKind.UPLOAD:
        # The definition names the kept file; where this tenant keeps it is the store's.
        src = replace(src, repo=str(stores.tenant_datasets.upload_path(src.repo)))
    rows = BANK_RECIPES[src.recipe](src).load()
    return [row.model_copy(update={"held_out": False}) if row.question_key in shown else row for row in rows]


def cut_bank(stores: Stores, section: Mapping[str, Any]) -> list[Sample]:
    """What a ``source:`` section cuts, read before any definition names it."""
    src = Source.of(section)
    if src is None or src.recipe not in BANK_RECIPES:
        raise ValueError(f"`source:` names no bank recipe: {dict(section)}")
    return _load(stores, src)


def builds_bank(dataset: DatasetDefinition) -> bool:
    """Whether rows no read holds are built: by a fetch's recipe, or at run init off the panel its connector owns."""
    if dataset.owner is not None and dataset.owner.owns_panel:
        return True
    src = dataset.source
    return src is not None and (src.recipe in BANK_RECIPES or src.recipe in PANEL_RECIPES.rows)


def build_panel(stores: Stores, dataset: DatasetDefinition) -> None:
    """A panel recipe materializes into the tenant tier, never beside the definition — on demand,
    per account, so no account depends on another having built it. A panel is laid again unless its
    stamp (the code the recipe calls, its `source:`, what it reads beside it) is the one beside it."""
    src = dataset.source
    if src is None or (recipe := PANEL_RECIPES.rows.get(src.recipe)) is None:
        return
    panel_dir = stores.tenant_datasets.materialized_panel_dir(dataset.name)
    stamp = stable_hash([_source_identity(recipe.lay, src), recipe.reads(src)]).encode()
    stamp_file = panel_dir / PANEL_STAMP_FILE
    if stamp_file.is_file() and stamp_file.read_bytes() == stamp:
        return
    unlink_robust(stamp_file)
    try:
        recipe.lay(src, panel_dir)
    except (OSError, httpx.HTTPError) as fault:
        raise _source_unreachable(dataset, src, fault) from fault
    write_bytes(stamp_file, stamp)


def _source_unreachable(dataset: DatasetDefinition, src: Source, fault: Exception) -> Exception:
    """The source's door: a hub or a repo this box cannot reach refuses by where it asked."""
    host = "huggingface.co" if src.kind is SourceKind.HUB else "raw.githubusercontent.com"
    asked = f"{host}, {src.repo}@{src.rev} ({type(fault).__name__}): open it from this machine, then start again"
    return unstartable(dataset.name, StartBlock.SOURCE_UNREACHABLE, source=asked)


def _cut(stores: Stores, src: Source) -> Bank:
    try:
        return Bank.of(kept_rows(_load(stores, src)))
    except KeyError as absent:
        said = f"its source holds no column {absent}: correct the name under `source:` in the dataset's file."
        raise OperatorInputError(said, code="source_incomplete") from absent


def takes_rows(dataset: DatasetDefinition) -> bool:
    """Whether a person may add rows to it: a recipe cuts its own, and no connector owns them."""
    src, owner = dataset.source, dataset.owner
    return src is not None and src.recipe in BANK_RECIPES and not (owner is not None and owner.owns_panel)


def laid_rows(own: Bank, lines: Iterable[AddedRow]) -> Bank:
    """*own* under a person's *lines*, a row's last one standing: each of its rows in its own slot, the added after."""
    stated = {line.row.key: line.row for line in lines}
    later = [row for key, row in stated.items() if key not in own.position_of]
    return Bank.of([*(stated.get(s.key, s) for s in own.samples), *later]) if stated else own


def _laid(stores: Stores, dataset: DatasetDefinition, own: Bank) -> Bank:
    """THE join of a dataset's own rows and the ones a person added or took out, its answers stated."""
    if takes_rows(dataset):
        path = stores.tenant_datasets.added(dataset.name).path
        read = functools.partial(read_rows, path, AddedRow.model_validate_json)
        own = derived(("laid", path, own.dataset_hash), of=[path], compute=lambda: laid_rows(own, read()))
    return own.stating(dataset.fixed_answers)


def _edited(stores: Stores, name: str) -> tuple[str, ...]:
    """The `dataset_hash` of *name*'s own rows, then of what each edit of them left; none where nobody edited it, or it
    is gone."""
    if not (path := stores.tenant_datasets.added(name).path).is_file():
        return ()
    try:
        dataset = read_dataset_definition(resolve_dataset(stores.dataset_roots, name))
    except DatasetAccessError:
        return ()
    if dataset is None or not takes_rows(dataset) or (own := _held_rows(stores, dataset)) is None:
        return ()

    def left() -> tuple[str, ...]:
        lines = read_rows(path, AddedRow.model_validate_json)
        ends = {line.batch: end for end, line in enumerate(lines, start=1)}.values()
        return own.dataset_hash, *(laid_rows(own, lines[:end]).dataset_hash for end in ends)

    return derived(("sets", path, own.dataset_hash), of=[path], compute=left)


def sets_had(stores: Stores, name: str, digest: str) -> frozenset[str]:
    """THE answer to which sets of rows are one dataset's, each by its `dataset_hash`: every version *name* has had, where
    *digest* is one of these; else *digest* alone, as of a dataset gone or cut anew since."""
    had = _edited(stores, name)
    return frozenset(had if digest in had else {digest})


def version_of(stores: Stores, name: str, digest: str | None = None) -> int | None:
    """Which version of *name* holds the rows *digest* names, its newest where none is given: each set of rows it has
    had, counted from 1 in the order they came, so rows edited back are the version they were. ``None`` where it has had
    one alone, *digest* is none of its, or its edits do not read, which its own listing says."""
    try:
        had = _edited(stores, name)
    except PotterError:
        return None
    versions = [*dict.fromkeys(had)]
    at = digest or (had[-1] if had else None)
    return versions.index(at) + 1 if at in versions and len(versions) > 1 else None


def versioned(stores: Stores, name: str, digest: str | None = None) -> str:
    """*name* as a person reads it, with its version (`version_of`) once there are two."""
    version = version_of(stores, name, digest)
    return name if version is None else f"{name}, version {version}"


def _fetched_rows(stores: Stores, dataset: DatasetDefinition) -> Bank:
    """The ladder's last rung: it records the bank its recipe cut, and moves no label. A panel's
    bank is built at run init alone (`wiring.py::session_bank`)."""
    src = dataset.source
    if src is None or src.recipe not in BANK_RECIPES:
        return Bank.of(())
    try:
        bank = _cut(stores, src)
    except (OSError, httpx.HTTPError) as fault:
        raise _source_unreachable(dataset, src, fault) from fault
    stores.tenant_datasets.record_cut(cut_identity(src), bank)
    return bank


def held_bank(stores: Stores, dataset: DatasetDefinition) -> Bank | None:
    """No fetch, no write; a connector owning a panel answers with the bank its newest mint
    labelled ALONE (its build is run init's), since a same-named cut is another instrument; a panel
    it cannot read raises as it would at that build. ``None`` is a bank `opened_bank` cuts."""
    held = _held_rows(stores, dataset)
    return None if held is None else _laid(stores, dataset, held)


def _held_rows(stores: Stores, dataset: DatasetDefinition) -> Bank | None:
    if (connector := dataset.owner) is not None and connector.owns_panel:
        dataset_experiment(stores, dataset, connector)
        return stores.tenant_datasets.labelled(dataset.name)
    src = dataset.source
    if src is None or src.recipe not in BANK_RECIPES:
        return stores.tenant_datasets.labelled(dataset.name)
    if src.kind.local:
        kept = [stores.tenant_datasets.upload_path(src.repo)] if src.kind is SourceKind.UPLOAD else []
        try:
            return derived(("cut", *kept, cut_identity(src)), of=kept, compute=lambda: _cut(stores, src))
        except FileNotFoundError as gone:
            # A kept upload is a survivor: one gone was removed by hand, and its definition says which.
            raise unstartable(dataset.name, StartBlock.UNREADABLE, source=f"upload {src.repo}") from gone
    return stores.tenant_datasets.cut(cut_identity(src))


def opened_bank(stores: Stores, dataset: DatasetDefinition) -> Bank:
    """The bank a run on *dataset* opens on: the one held, else the one its recipe cuts now."""
    return _laid(stores, dataset, own_bank(stores, dataset))


def own_bank(stores: Stores, dataset: DatasetDefinition) -> Bank:
    """The dataset's own rows alone, which an L4 seat is an instrument on: its cell's key (`l4/cells.py::cell_key`)
    names no bank, so rows added under it would read as the same cell."""
    held = _held_rows(stores, dataset)
    return (_fetched_rows(stores, dataset) if held is None else held).stating(dataset.fixed_answers)


def archive_entry(
    search_point: JobSearchPoint,
    *,
    dataset_hash: str,
    pipeline_schema: PipelineSchema,
    cell_identity: Mapping[str, Mapping[str, Any]],
) -> ArchiveEntry:
    """*search_point* filed under *cell_identity* (`PipelineParams.keyed_by`): its id is what it sends."""
    params = search_point.pipeline_params
    node_configs = pipeline_schema.node_configs(params.keyed_by(cell_identity))
    return ArchiveEntry(
        prompt_fields_id=pipeline_schema.sp_hash(params),
        node_configs=node_configs,
        pipeline_params=params,
        dataset_hash=dataset_hash,
    )
