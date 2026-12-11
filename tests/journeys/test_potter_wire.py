"""What a potter node may be answered with is bounded on the schema its request sent, and what a
dataset wrote reaches it only fenced (`application/optimizers/potter/dispatch/schemas.py`,
`application/optimizers/potter/dispatch/l1_wire_schema.py`, `application/optimizers/potter/dispatch/injections/`)."""

import json
import re
from typing import Any

from leg_store import L4_PIN
from offline_run import CROSSED, DATASET, L4

from journeys.conftest import Legs
from promptpotter.application.datasets.authored import runnable_definition
from promptpotter.application.optimizers.fence import FENCE_CLOSE, FENCE_OPEN_PREFIX
from promptpotter.config.paths import install_datasets_root
from promptpotter.infrastructure.store.dataset_access import install_dataset


def _unbounded(node: Any, at: str = "") -> list[str]:
    """Each array under *node* declaring no `maxItems`, by path; an `edits` list is bounded by its
    arm's `length_budget`, since several edits may land on one field."""
    if isinstance(node, list):
        return [found for i, v in enumerate(node) for found in _unbounded(v, f"{at}[{i}]")]
    if not isinstance(node, dict):
        return []
    here = [at] if node.get("type") == "array" and "maxItems" not in node else []
    return here + [found for k, v in node.items() if k != "edits" for found in _unbounded(v, f"{at}/{k}")]


def test_every_list_a_potter_reply_may_write_but_edits_is_bounded_on_the_schema_sent(legs: Legs) -> None:
    """All four nodes, crossover off and hosted by each node, and an L4 outer's inner campaigns: a
    list with no bound is one a decoder may run to `max_tokens`, re-asked at a full call's price."""
    open_lists: list[str] = []
    asked: set[str] = set()
    for leg in ("", CROSSED, f"{CROSSED}-l2", L4):
        # The L4 outer is the walk's leg; every other is the full run's.
        at = legs("potter", leg, kind="walk" if leg == L4 else "full")
        for path in sorted((at / "requests").glob("*.json")):
            sent = json.loads(path.read_text(encoding="utf-8"))["request"]["response_format"]["json_schema"]
            asked.add(sent["name"])
            open_lists += [f"{leg or 'straight'}/{path.name}{at}" for at in _unbounded(sent["schema"])]
    assert asked >= {"L1GenerateOutput", "L1CritiqueOutput", "L2ContextOutput", "L3PlanOutput"}, asked
    assert not open_lists, f"{len(open_lists)} unbounded lists sent, the first {open_lists[:5]}"


_FENCED = re.compile(rf"{re.escape(FENCE_OPEN_PREFIX)}.*?{re.escape(FENCE_CLOSE)}", re.DOTALL)


def test_what_the_dataset_or_a_solver_wrote_reaches_a_potter_node_only_inside_a_fence(legs: Legs) -> None:
    """`task.md`, an origin prompt field, a param's description and the top gold label's line: each
    is seen, and never outside the fence, in any request of the four nodes, a crossover's pool included."""
    held = runnable_definition(install_dataset(install_datasets_root(), DATASET))
    (node, prompt), *_ = held.origin.items()
    described = held.pipeline["nodes"][node]["config"]["output_schema"]["properties"]
    written = {
        "task.md": max(held.framing.description.splitlines(), key=len),
        "a prompt field": prompt["persona"],
        "a param's description": next(iter(described.values()))["description"],
        "the top gold label": 'Answering "',
    }
    seen: set[str] = set()
    bare: list[str] = []
    asked: set[str] = set()
    for leg in ("", CROSSED, f"{CROSSED}-l2"):
        for path in sorted((legs("potter", leg) / "requests").glob("*.json")):
            request = json.loads(path.read_text(encoding="utf-8"))["request"]
            asked.add(request["response_format"]["json_schema"]["name"])
            sent = "\n".join(message["content"] for message in request["messages"])
            outside = _FENCED.sub("", sent)
            seen |= {what for what, text in written.items() if text in sent}
            bare += [f"{leg or 'straight'}/{path.name}: {what}" for what, text in written.items() if text in outside]
    assert asked >= {"L1GenerateOutput", "L1CritiqueOutput", "L2ContextOutput", "L3PlanOutput"}, asked
    assert seen == set(written), f"never rendered, so never proven fenced: {sorted(set(written) - seen)}"
    assert not bare, f"{len(bare)} dataset-written texts sent as the optimizer's own, the first {bare[:5]}"


_FIELD_LABEL = re.compile(r"^\[[\w\-]+\.\w+[^\]\n]*\]$", re.MULTILINE)


def test_a_critique_reads_the_prompt_its_rows_failed_under_ahead_of_them_and_starves_no_panel(legs: Legs) -> None:
    """The straight run's and an L4 outer's with its inner campaigns', whose transcripts are unbounded
    (`research/datasets/promptpotter-self/family.yaml`): a critique shown rows and no prompt names a
    fix the prompt already makes, and a starved mandatory panel halts the call (`MandatoryPanelStarvedError`)."""
    blind: list[str] = []
    read = 0
    for leg in ("", L4, f"{L4}-{L4_PIN}"):
        at = legs("potter", leg, kind="walk" if leg == L4 else "full")
        for path in sorted((at / "requests").glob("L1CritiqueOutput_*.json")):
            request = json.loads(path.read_text(encoding="utf-8"))["request"]
            sent = "\n".join(message["content"] for message in request["messages"])
            field, row = _FIELD_LABEL.search(sent), re.search(r"\[#\d+\]", sent)
            read += 1
            # A round with no miss marks no row.
            if field is None or (row is not None and field.start() > row.start()):
                blind.append(f"{leg or 'straight'}/{path.name}")
    assert read and not blind, f"{len(blind)} of {read} critiques read no prompt ahead of their rows: {blind[:5]}"
