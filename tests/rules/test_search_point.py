"""Rules of what a measurement is filed under (`domain/search_point.py`, `application/datasets/loaders.py::archive_entry`,
`promptpotter/infrastructure/llm/reuse_cache.py::hash_call`): a cell's key moves with what it is graded and asked by,
never with an arm id."""

from typing import Any

from factories import PROMPT_INFO, fact_root, pipeline_schema, prompted

from promptpotter.application.datasets.loaders import archive_entry
from promptpotter.application.initialization.wiring import identity_layer
from promptpotter.application.pipeline_resolve import ParamLayers, configured, laid_reply_form
from promptpotter.application.scoring.formula.compiler import auto_scorer_id
from promptpotter.application.scoring.formula.matchers import contract_rows, reply_form
from promptpotter.domain.arms import PointContext
from promptpotter.domain.bank import Sample
from promptpotter.domain.judges import JudgeSpec, JudgeStage
from promptpotter.domain.opt_search_point import Locus, NodePrompt, OptSearchPoint
from promptpotter.domain.pipeline_overlay import normalize_model_id
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.domain.pipeline_schema import NodeKind, NodePromptInfo, PipelineNode, PipelineSchema
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.infrastructure.llm.base import ChatRequest
from promptpotter.infrastructure.llm.registry import default_routes
from promptpotter.infrastructure.llm.reuse_cache import hash_call
from promptpotter.shared.hashing import dataset_hash
from rules.identity_values import _L1


def _filed_under(schema: PipelineSchema, point: OptSearchPoint, identity: dict[str, Any] | None = None) -> Any:
    job = PointContext(schema=schema, framing=TaskDecomposition(), demo=[]).job(point)
    return archive_entry(job, dataset_hash="d", pipeline_schema=schema, cell_identity=identity or {})


def _second_node_keys() -> tuple[str, str]:
    # The individual is {locus: value} over the roster: a child written on the SECOND prompt node's field.
    chain = pipeline_schema(
        [
            PipelineNode(
                name=name,
                kind=NodeKind.LLM,
                current_config=NodeCall(model="m"),
                tunes_llm=True,
                prompt_info=NodePromptInfo(fields=fields),
            )
            for name, fields in (
                ("extract", ("instruction", "answer_format")),
                ("classify", ("persona", "instruction")),
            )
        ]
    )
    prompts = {
        "extract": NodePrompt(fields={"instruction": "Pull the amount.", "answer_format": "N"}),
        "classify": NodePrompt(fields={"persona": "You book.", "instruction": "Pick a code."}),
    }
    two = configured(fact_root().home, OptSearchPoint(prompts=prompts), chain)
    edit = {Locus("classify", "instruction"): "Pick the four-digit code."}
    second = OptSearchPoint.derive([two], schema=chain, variation=_L1, changes=edit)
    return _filed_under(chain, two).config_key, _filed_under(chain, second).config_key


def _routed_key(cfg: dict[str, Any]) -> str:
    routed = pipeline_schema(
        [
            PipelineNode(
                name="llm_only",
                kind=NodeKind.LLM,
                current_config=NodeCall(model=cfg["model"]),
                prompt_info=PROMPT_INFO,
                tunes_llm=True,
            )
        ],
        default_routes=default_routes(fact_root().home),
    )
    params = {"pipeline_params": PipelineParams().with_nodes({"llm_only": cfg})}
    key: str = _filed_under(
        routed, configured(fact_root().home, prompted("llm_only", instruction="x").model_copy(update=params), routed)
    ).config_key
    return key


def test_the_judge_a_cell_is_graded_by_moves_its_archive_key_and_no_arm_id() -> None:
    schema = pipeline_schema(
        [
            PipelineNode(
                name="llm_only", kind=NodeKind.LLM, current_config=NodeCall(model="m", provider="p"), tunes_llm=False
            )
        ]
    )
    sent = ParamLayers(schema, fact_root().home).fold().params

    def identity(judges: dict[str, JudgeSpec]) -> dict[str, dict[str, Any]]:
        return identity_layer(None, None, None, judges, schema.active_steps, base_url="")

    def sp_hash(judges: dict[str, JudgeSpec]) -> str:
        return schema.sp_hash(sent.keyed_by(identity(judges)))

    def judge(name: str, model: str) -> JudgeSpec:
        return JudgeSpec(name=name, stages=[JudgeStage(role="grade", temperature=0.0, model=model, provider="p")])

    hashes = {
        "none": sp_hash({}),
        "sealqa@a": sp_hash({"answer": judge("sealqa", "a")}),
        "sealqa@b": sp_hash({"answer": judge("sealqa", "b")}),
        # Same models, different rubric: the fingerprint hashes the judge's prompt text.
        "simpleqa@a": sp_hash({"answer": judge("simpleqa", "a")}),
        "rekeyed": sp_hash({"correctness": judge("sealqa", "a")}),
        "two_steps": sp_hash({"answer": judge("sealqa", "a"), "grounded": judge("simpleqa", "a")}),
    }
    assert len(set(hashes.values())) == len(hashes), f"judge identity collides: {hashes}"
    assert sp_hash({"answer": judge("sealqa", "a")}) == hashes["sealqa@a"], "an unchanged judge must not move the key"
    assert sp_hash({"grounded": judge("simpleqa", "a"), "answer": judge("sealqa", "a")}) == hashes["two_steps"], (
        "declaration order must not re-cut the measurement key"
    )
    # The point sends `sent` under every judge: its cells file apart, its arm id stays.
    point = configured(fact_root().home, OptSearchPoint(pipeline_params=sent), schema)
    a, b = (_filed_under(schema, point, identity({"answer": judge("sealqa", model)})) for model in ("a", "b"))
    # The form is spliced at render: one individual under two scorers is two cells, never one under two forms.
    chain = pipeline_schema([PipelineNode(name="llm_only", kind=NodeKind.LLM, prompt_info=PROMPT_INFO, tunes_llm=True)])
    tagged = configured(fact_root().home, prompted("llm_only", instruction="Tag the row."), chain)
    scorers = (("label_match(predicted, ground_truth)", ("FALSE", "TRUE")), ("em_match(predicted, ground_truth)", None))
    forms = [
        _filed_under(laid_reply_form(chain, reply_form(contract_rows(s), labels)), tagged) for s, labels in scorers
    ]

    def asked(**lever: Any) -> str:
        return hash_call(ChatRequest(messages=[{"role": "user", "content": "q"}], model="m", **lever), provider="p")

    banks = [dataset_hash([Sample(id=0, query="q", ground_truth="g", question=question)]) for question in "ab"]
    scorer_ids = [auto_scorer_id(s, None, judge_instrument=None) for s, _ in scorers]
    rows: list[tuple[str, str, str, bool]] = [
        ("a judge", a.config_key, b.config_key, True),
        ("a judge, on the arm id", a.prompt_fields_id, b.prompt_fields_id, False),
        ("an edit on the second prompt node", *_second_node_keys(), True),
        ("two scorers' forms", forms[0].config_key, forms[1].config_key, True),
        ("two scorers", scorer_ids[0], scorer_ids[1], True),
        ("reasoning OFF against the omitted rung", asked(reasoning_effort="none"), asked(), True),
        ("a bank's question", banks[0], banks[1], True),
    ]
    routes = default_routes(fact_root().home)
    for model in ("openai/gpt-oss-120b", "openai/gpt-oss-20b:nitro"):
        gateway = next(name for name, pins in routes.items() if normalize_model_id(model) in pins)
        routing = {"provider": gateway, "model": model}
        pin = routes[gateway][normalize_model_id(model)]
        rows.append(
            (
                f"{model} unpinned, against its pin",
                _routed_key(routing),
                _routed_key({**routing, "route_order": pin}),
                False,
            )
        )
        rows.append(
            (
                f"{model} on another host",
                _routed_key(routing),
                _routed_key({**routing, "route_order": ["Elsewhere"]}),
                True,
            )
        )
    for what, one, other, moves in rows:
        assert (one != other) is moves, f"{what}: {'one key filed two cells' if moves else 'the key moved'}"
