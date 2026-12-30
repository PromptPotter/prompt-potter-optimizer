"""Which datasets a new campaign may start from HERE, and which of them a check-in can open.

What the deployment OFFERS (`settings.DATASET_OFFER`) binds every account but the host's. Whether a
CHECK-IN can open one binds the draft alone: a draft is a table of labelled rows, so a
verifier-graded bank launches from `new`. The listing and the draft both read the one row ladder
(`loaders.held_bank`), and no row is read before the extra its connector runs through is installed.
"""

import re
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, assert_never

from promptpotter.application.datasets.authored import (
    DatasetDefinition,
    RunnableDefinition,
    load_dataset_campaign_config,
    runnable_definition,
)
from promptpotter.application.datasets.loaders import builds_bank, cut_bank, held_bank, opened_bank
from promptpotter.application.datasets.origin_readiness import column_gaps
from promptpotter.application.datasets.tabular_ingest import read_kept_table
from promptpotter.application.scoring.formula.compiler import fitness_rows
from promptpotter.application.scoring.formula.matchers import refuse_gold_outside_contract
from promptpotter.config.settings import settings
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.campaign import Campaign
from promptpotter.domain.checkin_draft import DatasetBasis, DraftFile, ForkBasis, UploadBasis
from promptpotter.domain.connector import BackendUnreachableError
from promptpotter.domain.dataset_start import StartBlock, unstartable
from promptpotter.domain.scoring import ScoringFormulaError
from promptpotter.infrastructure.dataset_hub import source_extra
from promptpotter.infrastructure.store.dataset_access import (
    DEFINITION_READ_ERRORS,
    dataset_not_found,
    install_dataset,
    is_dataset_dir,
    own_definition,
    resolve_dataset,
)
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import (
    ConflictError,
    FileKind,
    FileUnreadableError,
    NotFoundError,
    PotterError,
    fault_said,
)
from promptpotter.shared.extras import Extra, MissingExtraError, install_hint, installed, missing


def offered(stores: Stores, name: str) -> bool:
    offer = settings.dataset_offer
    return (
        offer is None or name in offer or stores.identity.host or own_definition(stores.dataset_roots, name) is not None
    )


def offered_dataset(stores: Stores, name: str) -> RunnableDefinition:
    """Where a NEW campaign's dataset resolves, read: an unoffered one does not exist, as a 404."""
    if not offered(stores, name):
        raise dataset_not_found(stores.dataset_roots, name)
    return runnable_definition(resolve_dataset(stores.dataset_roots, name))


def campaign_dataset(stores: Stores, campaign: Campaign) -> RunnableDefinition:
    return runnable_definition(resolve_dataset(stores.dataset_roots, campaign.dataset_name))


def labelled_rows(samples: Sequence[Sample]) -> list[dict[str, str]]:
    asked = [s for s in samples if s.query and not s.taken_out]
    return [{"query": s.query, "ground_truth": truth} for s in asked if (truth := s.ground_truth)]


def _rows_block(bank: Bank) -> StartBlock | None:
    """The one reading of whether a check-in can hold these rows."""
    if bank.verifier_graded:
        return StartBlock.VERIFIER_GRADED
    return None if labelled_rows(bank.samples) else StartBlock.EMPTY


def _absent(extra: Extra | None) -> Extra | None:
    return extra if extra is not None and not installed(extra) else None


def _held_block(dataset: DatasetDefinition, held: Bank | None) -> StartBlock | None:
    """Over the rows the account HOLDS; one not held opens on a fetch, which needs a source and
    the extra that source reads through."""
    if held is not None:
        return _rows_block(held)
    if not builds_bank(dataset):
        return StartBlock.EMPTY
    return None if _absent(source_extra(dataset.source)) is None else StartBlock.MISSING_EXTRA


@dataclass(frozen=True, slots=True)
class DatasetReading:
    """What the listing serves of one dataset: never its rows, which stay with the draft."""

    n_held: int | None
    block: StartBlock | None
    # What refused it, where a refusal says why its rows could not be read.
    refused: PotterError | None = None


def dataset_reading(stores: Stores, name: str) -> DatasetReading:
    """A SURVEY: one unreadable dataset lists as blocked by that, never as startable or absent."""
    resolved = resolve_dataset(stores.dataset_roots, name)
    try:
        dataset = runnable_definition(resolved)
        # Asked before any row is read: reading a panel may import the very extra that is absent.
        if _absent(dataset.owner.extra) is not None:
            return DatasetReading(None, StartBlock.MISSING_EXTRA)
        held = held_bank(stores, dataset)
        refuse_gold_outside_contract(fitness_rows(load_dataset_campaign_config(dataset)), held)
        block = _held_block(dataset, held)
    except BackendUnreachableError:
        return DatasetReading(None, StartBlock.BACKEND_UNREACHABLE)
    except (*DEFINITION_READ_ERRORS, ConflictError, ScoringFormulaError) as refused:
        return DatasetReading(None, StartBlock.UNREADABLE, refused)
    except (ValueError, OSError) as fault:
        unread = FileUnreadableError(FileKind.BANK, path=name, reason=fault_said(fault)[0])
        return DatasetReading(None, StartBlock.UNREADABLE, unread)
    return DatasetReading(None if held is None else len(held.asked), block)


def checkin_bank(stores: Stores, dataset: RunnableDefinition) -> Bank:
    """The bank a check-in opens on, refused with the reason the listing serves."""
    if (extra := _absent(dataset.owner.extra)) is not None:
        raise MissingExtraError(extra, missing(extra))
    held = held_bank(stores, dataset)
    if (block := _held_block(dataset, held)) is StartBlock.MISSING_EXTRA and (extra := source_extra(dataset.source)):
        raise MissingExtraError(extra, missing(extra))
    if block is not None:
        raise unstartable(dataset.name, block)
    bank = opened_bank(stores, dataset)
    if (block := _rows_block(bank)) is not None:
        raise unstartable(dataset.name, block)
    return bank


def upload_source(draft: DraftFile, upload: UploadBasis) -> dict[str, Any]:
    """The definition names the kept upload and the cut; the rows stay in the upload alone."""
    cut = {"recipe": "table", "upload": upload.kept, "query": draft.column_query, "truth": draft.column_ground_truth}
    said = {"keeps": list(draft.keeps), "leaves_out": list(draft.given_away), "shown": list(draft.shown)}
    return cut | {key: named for key, named in said.items() if named}


def quoted(text: str, inputs: Sequence[str]) -> tuple[re.Pattern[str], tuple[int, ...]]:
    """What finds each of the rows' *inputs* *text* quotes, and those rows, from 1. A quote stands apart, no word beside
    it, so a text keeps its own words where the inputs are terms; one word alone is none."""
    held = sorted((cell for cell in {*inputs} if len(cell.split()) > 1 and cell in text), key=len, reverse=True)
    quotes = re.compile(rf"(?<!\w)(?<!\w )(?:{'|'.join(map(re.escape, held)) or '(?!)'})(?! ?\w)")
    told = {*quotes.findall(text)}
    return quotes, tuple(number for number, cell in enumerate(inputs, start=1) if cell in told)


def draft_bank(stores: Stores, draft: DraftFile, dataset: DatasetDefinition | None) -> Bank | None:
    """What the draft's Start partitions, *dataset* what its basis resolved to; ``None`` while it
    has none to read: a read never fetches a bank, nor cuts an upload by unconfirmed columns."""
    match draft.basis:
        case UploadBasis() as upload:
            if column_gaps(draft):
                return None
            return Bank.of(cut_bank(stores, upload_source(draft, upload))).stating(draft.fixed_answers)
        case DatasetBasis():
            assert dataset is not None, "a reused basis resolves its dataset"
            held = held_bank(stores, dataset)
            # What this check-in says of the answers lies over what the definition does.
            return held if held is None or draft.fixed_answers is None else held.stating(draft.fixed_answers)
        case ForkBasis():
            return None
        case _:
            assert_never(draft.basis)


def checkin_rows(stores: Stores, draft: DraftFile) -> list[dict[str, str]]:
    match draft.basis:
        case UploadBasis(kept=kept):
            return list(read_kept_table(stores.tenant_datasets.upload_path(kept)).rows)
        case DatasetBasis(dataset=name):
            read = runnable_definition(resolve_dataset(stores.dataset_roots, name))
            return labelled_rows(checkin_bank(stores, read).samples)
        case ForkBasis():
            return []
        case _:
            assert_never(draft.basis)


def _offer(root: Root) -> dict[str, RunnableDefinition]:
    """The install dataset each offered name names, read, the offer whole or refused: boot and
    deploy both. Only the install's: a research definition is never offered."""
    offer = {name: install_dataset(root.install_datasets_root, name) for name in sorted(settings.dataset_offer or ())}
    if absent := [name for name, d in offer.items() if not is_dataset_dir(d.directory)]:
        raise NotFoundError(f"DATASET_OFFER names no dataset in this install: {', '.join(absent)}")
    return {name: runnable_definition(d) for name, d in offer.items()}


def _extra(dataset: RunnableDefinition) -> Extra | None:
    """What the dataset runs through beyond core: its connector's declaration, else its source's."""
    return dataset.owner.extra or source_extra(dataset.source)


def deployment_extras(root: Root) -> set[Extra]:
    """What this deployment's settings need beyond `all`: its offer's extras, and its trace viewers'."""
    offered = {extra for dataset in _offer(root).values() if (extra := _extra(dataset))}
    return offered | ({Extra.OBSERVABILITY} if settings.TRACE_VIEWERS else set())


def offer_connectors(root: Root) -> set[str] | None:
    """The connectors the offer reaches; ``None`` where it is unset and every install dataset runs."""
    return None if settings.dataset_offer is None else {d.owner.name for d in _offer(root).values()}


def offer_faults(root: Root) -> list[str]:
    """Each offered dataset whose extra this install lacks, as a line for the boot banner."""
    return [
        f"{name}: needs the `{extra}` extra — {install_hint(extra)}"
        for name, dataset in _offer(root).items()
        if (extra := _absent(_extra(dataset))) is not None
    ]
