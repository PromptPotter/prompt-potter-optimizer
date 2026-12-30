"""A cleared setting at a check-in and at a fork: a clear that reaches nothing is silent, and pays for a run."""

from offline_run import DATASET, stand_in_fetch, synthetic_rows
from world import World

from promptpotter.application.datasets.draft_campaign import owned_draft
from promptpotter.application.datasets.draft_patch import patched_draft
from promptpotter.application.datasets.fork_draft import fork_lay, fork_press
from promptpotter.application.datasets.ingest import draft_from_dataset
from promptpotter.application.pipeline_resolve import draft_pipeline
from promptpotter.domain.command_payloads import OpenDatasetDraftPayload, OpenForkDraftPayload
from promptpotter.domain.draft_edit import EditDraftPatch
from promptpotter.shared.errors import PotterError


async def test_a_clear_changes_what_runs_or_is_refused(world: World) -> None:
    stores, hop = world.stores, await world.minted()
    stand_in_fetch(stores, synthetic_rows(100))  # the declared split is larger than the world's bank
    opening = draft_from_dataset(stores, OpenDatasetDraftPayload(dataset_name=DATASET), "opening")
    draft = owned_draft(stores, (await opening).draft_id)
    at, fork = stores.campaigns.campaign_cycle(hop), {"address": hop.address, "round": 0}
    for door, key in [(d, k) for d in ("check-in", "fork") for k in ("temperature", "top_p", "model")]:
        clear = {"config": {"pipeline_overlay": {"llm_only": {key: None}}}}
        try:
            if door == "fork":
                asked = OpenForkDraftPayload.model_validate({**fork, "reason": "x", "start": clear})
                runs = fork_lay(stores, at, fork_press(stores, at, asked)).runs
            else:
                sent = EditDraftPatch.model_validate(clear)
                runs = draft_pipeline(stores, *await patched_draft(stores, draft, sent, "press"))
            said = "ran on" if key in runs.params.node("llm_only").laid_keys() else "cleared"
        except (PotterError, ValueError) as refused:
            said = "refused" if f"llm_only.{key}" in str(refused) else str(refused)
        assert said == ("cleared" if key == "temperature" else "refused"), f"{door}: {key}"  # the one key set
