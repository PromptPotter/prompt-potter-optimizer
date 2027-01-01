"""The rows a person adds to a dataset or takes out of it (`loaders.py::held_bank` lays them over its own), each in the
set the person said, until a search reads it there or it is taken out and added again."""

import json
from collections import Counter
from functools import cache

from pydantic import Field

from promptpotter.application.datasets.authored import load_dataset_campaign_config
from promptpotter.application.datasets.loaders import laid_rows, sets_had, takes_rows, version_of
from promptpotter.application.datasets.startability import checkin_bank, labelled_rows, offered_dataset
from promptpotter.application.datasets.tabular_ingest import IngestError, Table, materialize_samples, parse_table
from promptpotter.application.scoring.formula.compiler import fitness_rows
from promptpotter.application.scoring.formula.matchers import refuse_gold_outside_contract
from promptpotter.application.session import questions_read
from promptpotter.domain.bank import Bank, Sample, sample_tag
from promptpotter.domain.bench import partition_bank
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.command_payloads import EditRowsPayload
from promptpotter.domain.dataset_source import Source
from promptpotter.domain.strict_model import StrictModel
from promptpotter.domain.units import numbered
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.tenant_dataset_store import AddedRow
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import ConflictError, OperatorInputError
from promptpotter.shared.identity import acting_principal

_SAY = (
    "Say which set the questions join, for the whole file or by a column of it: `training`, which a run searches and "
    "writes its prompts from, or `test`, which no prompt is written from and the final test asks."
)


class RowsEdited(StrictModel):
    said: str = Field(description="What the edit did to the dataset's rows, set by set, and the version it left.")


def edit_dataset_rows(stores: Stores, asked: EditRowsPayload, batch: str) -> RowsEdited:
    """A campaign already started keeps the rows it drew (`session.py::Launch.bound`), so nothing in flight refuses it."""
    if not asked.file and not asked.take_out:
        raise OperatorInputError("Name a file of rows to add, or the rows to take out.")
    if asked.file and bool(asked.joins) is bool(asked.joins_column):
        raise OperatorInputError(_SAY)
    dataset = offered_dataset(stores, asked.dataset_name)
    if not takes_rows(dataset) or (src := dataset.source) is None:
        raise OperatorInputError(f"The rows of {dataset.name} are its connector's: none is added or taken out here.")
    config, searched = load_dataset_campaign_config(dataset), questions_read(stores, dataset)
    table = parse_table(asked.file, "") if asked.file else None

    def line(row: Sample) -> AddedRow:
        return AddedRow(row=row, batch=batch, by=acting_principal(stores.identity).id, at=utcnow_iso())

    def decided() -> tuple[str, list[AddedRow]]:
        bank = checkin_bank(stores, dataset)
        standing = {row.id: row for row in bank.asked}
        if absent := [sample_tag(slot) for slot in asked.take_out if slot not in standing]:
            raise OperatorInputError(f"The dataset holds no row {', '.join(absent)}.")
        gone = [standing.pop(slot).model_copy(update={"taken_out": True}) for slot in dict.fromkeys(asked.take_out)]
        held = [row for row in standing.values() if row.added and row.held_out]
        read = [row.model_copy(update={"held_out": False}) for row in held if row.question_key in searched]
        left = laid_rows(bank, map(line, [*gone, *read]))
        new, skipped = _added(left, table, asked, src, searched, config) if table else ([], 0)
        after = laid_rows(left, map(line, new)).stating(bank.fixed_answers)
        if not labelled_rows(after.samples):
            raise OperatorInputError("That takes out every row: keep one, or add those that take their place with it.")
        refuse_gold_outside_contract(fitness_rows(config), after)
        if after.closed_labels != bank.closed_labels and not asked.force:
            _refuse_remeasured(stores, dataset.name, bank, after)
        back, test = sum(not row.added for row in new), sum(row.added and row.held_out is True for row in new)
        training, alike = len(new) - test - back, Counter(_loose(row) for row in [*left.asked, *new])
        # Whether two rows apart in case or blanks alone ask the same is a person's to say.
        near = [repr(row.query[:60]) for row in new if alike[_loose(row)] > 1]
        said = [f"{numbered(training, 'question')} added to training, {test} to the test set"] * bool(training + test)
        said += [f"{back} put back"] * bool(back) + [f"{skipped} already there, left as they were"] * bool(skipped)
        said += [f"took out {', '.join(f'{sample_tag(row.id)} {row.query[:60]!r}' for row in gone)}"] * bool(gone)
        said += [f"{len(read)} moved from the test set to the training set: a search has read them since"] * bool(read)
        same = f"{len(near)} differ from another row in case or blanks alone ({', '.join(near[:3])})"
        said += [f"{same}: where they ask the same, take one out"] * bool(near)
        said += [table.sheet] if table and table.sheet else []
        return f"{'; '.join(said)}.", [*map(line, [*gone, *read, *new])]

    # Once before its file is made, so a refusal makes none; then under the file's lock, past any edit beside it.
    said, rows = decided()

    def filed() -> list[AddedRow]:
        nonlocal said
        said, rows = decided()
        return rows

    if rows:
        stores.tenant_datasets.added(dataset.name).append_made(filed)
    version = version_of(stores, dataset.name)
    return RowsEdited(said=said if version is None else f"version {version}: {said}")


def _answer(truth: str | None) -> str:
    """What two spellings of one answer share: an object's is its fields, whatever its blanks and their order."""
    try:
        read = json.loads(truth or "")
    except ValueError:
        read = None
    return json.dumps(read, sort_keys=True) if isinstance(read, dict) else (truth or "").strip()


def _loose(row: Sample) -> tuple[str, ...]:
    return tuple(" ".join(text.casefold().split()) for text in (row.query, *(row.kept_columns or {}).values()))


def _added(
    bank: Bank, table: Table, asked: EditRowsPayload, src: Source, searched: frozenset[str], config: CampaignConfig
) -> tuple[list[Sample], int]:
    """The file's rows *bank* does not ask, each in the set said, one it holds taken out put back; how many it asks."""
    keeps = tuple(src.get("keeps", ()))
    # An upload's rows come under its own columns; any other's as a check-in shows them.
    query, truth = (src["query"], src["truth"]) if src.recipe == "table" else ("query", "ground_truth")
    if absent := {*keeps, *filter(None, [asked.joins_column])} - {*table.headers}:
        raise IngestError(reason="missing_column", message=f"The file lacks the columns {sorted(absent)}.")
    at, new, refused = {row.question_key: row for row in bank.asked}, list[Sample](), list[str]()
    gone = {(row.question_key, _answer(row.ground_truth)): row for row in bank.samples if row.taken_out}

    @cache
    def tested() -> frozenset[str]:
        """The test set with none taken out: one of the dataset's own rows put back takes no other's place."""
        whole = [row.model_copy(update={"taken_out": False}) for row in bank.samples]
        return frozenset(s.key for s in partition_bank(whole, config.dataset_split, seed=config.run_seed).bench)

    # An answer is spelled as the dataset spells it: a second spelling would be a second label.
    spelled = {_answer(row.ground_truth): row.ground_truth for row in bank.samples}
    read_rows = materialize_samples(table, query_col=query, ground_truth_col=truth)
    for number, (read, cells) in enumerate(zip(read_rows, table.rows, strict=True), start=1):
        kept, answer = {name: cells[name] for name in keeps} or None, _answer(read.ground_truth)
        gold = spelled.get(answer, read.ground_truth)
        row = Sample(id=0, query=read.query, ground_truth=gold, kept_columns=kept, added=True)
        if (there := at.get(row.question_key)) is not None:
            if _answer(there.ground_truth) != answer:
                raise OperatorInputError(
                    f"Row {number} asks {row.query[:60]!r}, which the dataset or a row above it answers "
                    f"{there.ground_truth!r}, not {row.ground_truth!r}: take the wrong one out."
                )
            continue
        joins = (cells[asked.joins_column] if asked.joins_column else asked.joins or "").strip().lower()
        if joins not in ("training", "test"):
            raise OperatorInputError(f"Row {number} names the set {joins!r}. {_SAY}")
        row.held_out = joins == "test"
        back = gone.get((row.question_key, answer))
        if row.held_out and row.question_key in searched:
            refused.append(f"row {number}, {row.query[:60]!r}")
        elif row.held_out and back is not None and not back.added and back.key not in tested():
            raise OperatorInputError(f"Row {number} is the dataset's own, of its training set: say `training`.")
        if back is not None:
            # The dataset's own keeps its rank, or what its source says of it, unless it is the training set's from here.
            held = row.held_out if back.added or not row.held_out else back.held_out
            added = back.added or (back.held_out is True and held is False)
            row = back.model_copy(update={"taken_out": False, "held_out": held, "added": added})
        new.append(row)
        at[row.question_key] = row
    if refused:
        raise OperatorInputError(
            f"{len(refused)} of these cannot join the test set, since a search or a starting prompt has read them: the "
            f"first is {refused[0]}. Say `training` for them."
        )
    return new, len(read_rows) - len(new)


def _refuse_remeasured(stores: Stores, dataset: str, bank: Bank, after: Bank) -> None:
    moved = {*(bank.closed_labels or ())} ^ {*(after.closed_labels or ())}
    had = sets_had(stores, dataset, bank.dataset_hash)
    answers = sum(len(stores.archive.population(e)) for e in stores.archive.list_all() if e.dataset_hash in had)
    raise ConflictError(
        f"This changes the dataset's fixed set of answers ({', '.join(sorted(moved)[:5])}), which every question is sent with: "
        f"it is measured again from nothing, and {answers} stored answers no longer count. Send it with `force` to go on.",
        code="dataset_remeasured",
        details={"answers": answers},
    )
