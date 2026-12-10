"""A launch's refusals (`jobs/launcher/admission.py`): a served row, each static fact that dooms
it, the model a schema is sent with."""

from collections.abc import Iterator

import pytest
from offline_run import campaign_config
from offline_world import Router, Said, completion
from world import World

from edges.factories import spend_book
from edges.spend_world import _MESSAGES, _FreeFence, _Plan
from promptpotter.application import free_tier
from promptpotter.application.datasets import ingest
from promptpotter.application.datasets.draft_build import draft_wire
from promptpotter.application.datasets.draft_campaign import owned_draft
from promptpotter.application.datasets.draft_patch import patched_draft
from promptpotter.config.settings import settings
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.draft_edit import EditDraftPatch
from promptpotter.infrastructure.llm.base import ChatRequest
from promptpotter.infrastructure.llm.capabilities import snapshot_path
from promptpotter.infrastructure.llm.send_pacing import SendBudget
from promptpotter.infrastructure.llm.spend_book import CallLabel
from promptpotter.infrastructure.llm.wallet import keyed_client
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.shared.errors import PayloadInvalidError

# ---------------------------------------------------------------------------
# A refusal is a served row
# ---------------------------------------------------------------------------


@pytest.mark.usefixtures("run_bound")
def test_a_free_tier_refusal_says_a_sentence_per_pick_and_serves_its_doors_as_acts(free_fence: _FreeFence) -> None:
    tier = free_fence.boxed.tier
    picks = ["the task model a/b", "reasoning_effort none on the task model c/d"]
    refused = free_tier.outside_free_tier_refusal(picks, tier)
    assert refused is not None
    assert refused.message.startswith("The task model a/b is not part of the free tier yet. "), refused.message
    assert "\n" not in refused.message and "http" not in refused.message, refused.message
    doors = [a.reads for a in refused.next_acts]
    assert doors == [f"{settings.BRAND_DOCS_URL}/issues", tier.ask.linkedin], doors


# ---------------------------------------------------------------------------
# Admission asks every static fact that dooms a launch
# ---------------------------------------------------------------------------


async def _minted_code(world: World, config: CampaignConfig, rows: int = 40) -> str | None:
    try:
        await world.minted(rows, config=config)
    except PayloadInvalidError as exc:
        return exc.code
    return None


async def test_a_model_measured_to_refuse_a_rung_is_refused_it_at_the_mint(world: World) -> None:
    # A rung the catalogue files as refused fails every call: the mint refuses it before the
    # origin is paid, and a node pinning nothing sends the provider's own rung, never a guess.
    for pinned, refused in (({}, None), ({"reasoning_effort": "none"}, "reasoning_effort_refused")):
        glm = {"capo_mutate": {"model": "z-ai/glm-5.3-flash", **pinned}}
        config = campaign_config("capo", 0, bench_trigger="at_end", knobs=glm)
        code = await _minted_code(world, config)
        assert code == refused, f"capo on glm-5.3-flash pinned {pinned} minted as {code}"


async def test_a_walk_above_what_one_pass_scores_is_refused_at_the_mint(world: World) -> None:
    # The walk could only refuse after the origin is paid: capo's paper panel (30 x 10) on a
    # 300-row search split, and a bench over the cap, are refused before anything is written.
    paper = campaign_config("capo", 0, bench_trigger="at_end", knobs={"blocks": {"block_size": 30, "max_blocks": 10}})
    half = campaign_config("capo", 0, bench_trigger="at_end", knobs={"blocks": {"block_size": 30, "max_blocks": 5}})
    wide_bench = half.model_copy(update={"dataset_split": half.dataset_split.model_copy(update={"bench": 151})})
    for config, rows, refused in (
        (paper, 320, "pass_too_large"),
        (half, 320, None),
        (wide_bench, 471, "pass_too_large"),
    ):
        code = await _minted_code(world, config, rows)
        assert code == refused, f"a walk of {rows} rows minted as {code}"


async def test_a_model_id_no_list_holds_is_refused_at_the_mint_where_a_list_was_fetched(world: World) -> None:
    # A token-bounded run passes the dollar check, so a mistyped id was minted and failed every
    # send; with no fetched list on the host the id is unobserved, never refused.
    for listed, model, refused in (
        (False, "minimax/minimax-m3.1-flsh", None),
        (True, "minimax/minimax-m3.1-flash", None),
        (True, "minimax/minimax-m3.1-flsh", "model_unlisted"),
    ):
        ids = ["openai/gpt-oss-20b", "minimax/minimax-m3.1-flash"] if listed else []
        world.net.catalogue = [{"id": i} for i in ids]
        snapshot_path().unlink(missing_ok=True)
        config = campaign_config("capo", 0, bench_trigger="at_end", knobs={"capo_mutate": {"model": model}})
        tokens = config.optimization.budget.model_copy(update={"usd": None, "tokens": 10**6})
        config = config.model_copy(update={"optimization": config.optimization.model_copy(update={"budget": tokens})})
        code = await _minted_code(world, config)
        assert code == refused, f"capo on {model} (a list fetched: {listed}) minted as {code}"


# ---------------------------------------------------------------------------
# A schema is only ever sent with the model that validates its reply
# ---------------------------------------------------------------------------

_PLAN_WIRE = {
    "type": "object",
    "properties": {"plan": {"type": "string"}},
    "required": ["plan"],
    "additionalProperties": False,
}


@pytest.mark.usefixtures("run_bound")
async def test_a_schema_with_no_model_to_validate_its_reply_is_refused_before_any_send(offline: Router) -> None:
    # Nothing checks a bare schema's reply: a cut one was repaired into `parsed` and acted on.
    cut = completion('{"plan": "abc', model="m")
    cut["choices"][0]["finish_reason"] = "length"
    replies: Iterator[Said] = iter([cut, '{"plan": "abc"}'])
    offline.llm.says = lambda _body: next(replies)
    with (
        scoped(book=spend_book(), send_budget=SendBudget(None, attempts=2)),
        pytest.raises(ValueError, match="response_model"),
    ):
        await keyed_client("groq").chat(
            ChatRequest(_MESSAGES, "m", response_schema=_PLAN_WIRE), label=CallLabel("l1", "optimizer")
        )
    assert offline.llm.sent == [], "a schema no model validates reached the provider"


@pytest.mark.usefixtures("run_bound")
async def test_a_narrowed_schema_rides_the_wire_under_its_models_name(offline: Router) -> None:
    offline.llm.says = lambda _body: '{"plan": "abc"}'
    with scoped(book=spend_book(), send_budget=SendBudget(None, attempts=1)):
        response = await keyed_client("groq").chat(
            ChatRequest(_MESSAGES, "m", response_model=_Plan, response_schema=_PLAN_WIRE),
            label=CallLabel("l1", "optimizer"),
        )
    [body] = offline.llm.sent
    assert (body["response_format"]["json_schema"], response.parsed) == (
        {"name": "_Plan", "schema": _PLAN_WIRE, "strict": True},
        _Plan(plan="abc"),
    ), "the narrowed schema left the wire, or its reply went unvalidated by the model"


# ---------------------------------------------------------------------------
# A draft serves the model id no list holds, as its mint refuses it
# ---------------------------------------------------------------------------


async def test_a_draft_naming_a_model_no_list_holds_serves_the_mints_refusal(world: World) -> None:
    # The draft stored an unlisted id and only the Start refused it, after the operator pressed.
    world.net.catalogue = [{"id": "minimax/minimax-m3.1-flash"}]
    snapshot_path().unlink(missing_ok=True)
    landed = await ingest.ingest_draft(stores=world.stores, blob=b"q,a\nx,1\n", filename="u.csv")
    draft = owned_draft(world.stores, landed.draft_id)
    typo = {"config": {"pipeline_overlay": {"llm_only": {"model": "minimax/minimax-m3.1-flsh"}}}}
    patched, served = await patched_draft(world.stores, draft, EditDraftPatch.model_validate(typo))
    wire = draft_wire(world.stores, patched, served)
    code = wire.launch_refusal and wire.launch_refusal.code
    assert code == "model_unlisted", f"a draft on an unlisted id served {code}"
