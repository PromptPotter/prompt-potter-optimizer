"""Finished runs sent to the viewers the settings name, by the door a run in flight sends itself through."""

from typing import NamedTuple

from promptpotter.infrastructure.projections.trace_sender import configured_viewers, fault_line, may_leave, send_run
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import PotterError


class SentTraces(NamedTuple):
    refusal: str | None
    # By viewer, what it took or why it stopped.
    by_viewer: dict[str, str]
    failed: bool


def send_finished(stores: Stores, campaign_id: str | None) -> SentTraces:
    if not (viewers := configured_viewers()):
        said = "no viewer is set: LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY, or MLFLOW_TRACKING_URI"
        return SentTraces(said, {}, failed=True)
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
        except PotterError:
            raise
        except Exception as fault:  # noqa: BLE001 -- a viewer's client raises its own; the next viewer is still sent
            took[kind.name], failed = f"{sent} trace(s) sent, then {fault_line(fault)}", True
        else:
            took[kind.name] = f"{sent} trace(s) sent, {len(cycles)} cycle(s) read"
    return SentTraces(None, took, failed)
