"""Finished runs sent to the viewers `TRACE_VIEWERS` names, by the door a run in flight sends itself through."""

from typing import NamedTuple

from promptpotter.infrastructure.projections.trace_sender import fault_line, may_leave, named_viewers, send_run
from promptpotter.infrastructure.store.stores import Stores


class SentTraces(NamedTuple):
    refusal: str | None
    # By viewer, what it took or why it stopped.
    by_viewer: dict[str, str]
    failed: bool


def send_finished(stores: Stores, campaign_id: str | None) -> SentTraces:
    if not (viewers := named_viewers()):
        return SentTraces("no viewer is named: set TRACE_VIEWERS to langfuse, mlflow or both", {}, failed=True)
    if not may_leave(stores):
        return SentTraces("only the host account's runs leave this install", {}, failed=True)
    campaigns = stores.campaigns
    ids = campaigns.list_campaign_ids() if campaign_id is None else [campaigns.campaign(campaign_id).campaign_id]
    cycles = [campaigns.cycle_dir(hop) for one in ids for hop in campaigns.campaign_cycle_hops(one)]
    took, failed = dict[str, str](), False
    for kind in viewers:
        sent = 0
        try:
            viewer = kind.opened()
            for cycle_dir in cycles:
                sent += send_run(stores, cycle_dir, viewer)
        except Exception as fault:  # noqa: BLE001 -- a viewer's client raises its own; the next viewer is still sent
            took[kind.name], failed = f"{sent} trace(s) sent, then {fault_line(fault)}", True
        else:
            took[kind.name] = f"{sent} trace(s) sent, {len(cycles)} cycle(s) read"
    return SentTraces(None, took, failed)
