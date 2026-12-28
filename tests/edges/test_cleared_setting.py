"""A cleared setting at a check-in and at a fork: a clear that reaches nothing is silent, and pays for a run."""

from dataclasses import replace

from offline_run import DATASET, stand_in_fetch, synthetic_rows
from world import World

from promptpotter.application.commands.launching import start_of
from promptpotter.application.datasets.draft_campaign import owned_draft
from promptpotter.application.datasets.draft_patch import patched_draft
from promptpotter.application.datasets.ingest import draft_from_dataset
from promptpotter.application.pipeline_resolve import draft_pipeline, resolved
from promptpotter.domain.command_payloads import ForkCyclePayload
from promptpotter.domain.draft_edit import EditDraftPatch
from promptpotter.shared.errors import PotterError


async def test_a_clear_changes_what_runs_or_is_refused(world: World) -> None:
    stores, hop = world.stores, await world.minted()
    stand_in_fetch(stores, synthetic_rows(100))  # the declared split is larger than the world's bank
    draft = owned_draft(stores, (await draft_from_dataset(stores=stores, dataset_name=DATASET)).draft_id)
    ran, fork = resolved(stores, stores.campaigns.campaign_cycle(hop)), {"address": hop.address, "round": 0}
    for door, key in [(d, k) for d in ("check-in", "fork") for k in ("temperature", "top_p", "model")]:
        clear = {"config": {"pipeline_overlay": {"llm_only": {key: None}}}}
        try:
            if door == "fork":
                asked = ForkCyclePayload.model_validate({**fork, "reason": "x", "start": clear})
                runs = replace(ran, cycle=start_of(stores, asked, "c" * 32).laid()[1])  # type: ignore[union-attr]
            else:
                runs = draft_pipeline(stores, *await patched_draft(stores, draft, EditDraftPatch.model_validate(clear)))
            said = "ran on" if key in runs.params.node("llm_only").laid_keys() else "cleared"
        except (PotterError, ValueError) as refused:
            said = "refused" if f"llm_only.{key}" in str(refused) else str(refused)
        assert said == ("cleared" if key == "temperature" else "refused"), f"{door}: {key}"  # the one key set
