from contextlib import suppress
from functools import partial

from promptpotter.application.datasets.loaders import sets_had
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.domain.cycle_state import WALKED_ANSWERS
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.store.archive_queries import CampaignWalks
from promptpotter.infrastructure.store.measurement_archive import ArchiveFile
from promptpotter.infrastructure.store.root import inner_parts
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError, FileUnreadableError, NotFoundError


def _refuse_writers(stores: Stores) -> None:
    """Refused while a job in flight on the machine can still append (`holders.py::in_flight`): a cycle's hold is its
    job's claim, so the box log names every writer, each by its kind (`Job.what`)."""
    held = JobRegistry.attach(stores.jobs_dir).list_holding_spend()
    if writers := [f"{job.what} ({job.job_id})" for job in held]:
        raise ConflictError(
            f"{len(writers)} cycle(s) can still append to the archive ({'; '.join(writers)}), so nothing was "
            "read or written — a rewrite could lose a row one is landing. Pause and try again.",
            code="archive_writers",
        )


class ArchiveDatasets(StrictModel):
    """The labels a deletion may name: each the account's, with an answer in its archive."""

    labels: list[str]


def archive_datasets(stores: Stores) -> ArchiveDatasets:
    held = {entry.dataset_hash for entry in stores.archive.list_all()}
    named = list[str]()
    for label, now in stores.tenant_datasets.labels().items():
        # One whose added rows do not load hides no other: its own deletion refuses.
        with suppress(FileUnreadableError):
            named += [label] * bool(held & sets_had(stores, label, now))
    return ArchiveDatasets(labels=sorted(named))


class AnswersDeletion(StrictModel):
    """What deleting one dataset's answers took, or would take where not ``applied``."""

    files: int
    answers: int
    bytes: int
    applied: bool


def _refuse_stood_on(stores: Stores, gone: set[str]) -> None:
    """A campaign without the answers it walked can be neither resumed, graded nor exported, so none is left so: one of
    whose walks, or of whose inner runs', took an answer of *gone*, a replayed one too, and one whose records could not
    say."""
    campaigns = stores.campaigns
    ids = set(campaigns.list_campaign_ids())
    inner = [owner for _, owner in inner_parts(campaigns.workspace.parent, campaigns.workspace.name)]
    held = set[str]()
    for tree in (campaigns, *(campaigns.in_inner_tree(owner) for owner in inner if owner[0].campaign_id in ids)):
        walk = tree.walk_campaigns(lifecycle="all")
        walks = [CampaignWalks(tree, campaign.campaign_id) for campaign in walk.foldable]
        took = {
            one.campaign_id
            for one in walks
            if gone & (walk.read(one.campaign_id, partial(one.read, WALKED_ANSWERS)) or frozenset())
        } | walk.unreadable.keys()
        held |= {tree.inside[0].campaign_id} if took and tree.inside else took
    if held:
        said = f"{len(held)} campaign(s) stand on these answers or cannot be read. Delete them first: "
        raise ConflictError(f"{said}{', '.join(sorted(held))}.", code="answers_stood_on")


def delete_dataset_answers(stores: Stores, *, dataset: str, apply: bool = False) -> AnswersDeletion:
    _refuse_writers(stores)
    if (now := stores.tenant_datasets.hash_of(dataset)) is None:
        raise NotFoundError(f"no dataset is labelled {dataset!r}, so it scopes no measurement")
    archive, had = stores.archive, sets_had(stores, dataset, now)
    files = [
        found
        for file_key in archive.keys(ArchiveFile.CELLS)
        if (found := [(size, held.answer) for size, held in archive.sized(file_key) if held.dataset_hash in had])
    ]
    gone = {answer: size for found in files for size, answer in found}
    if gone:
        _refuse_stood_on(stores, set(gone))
    if apply:
        archive.delete_measured(had)
    return AnswersDeletion(files=len(files), answers=len(gone), bytes=sum(gone.values()), applied=apply)
