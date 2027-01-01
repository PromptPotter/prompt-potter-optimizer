"""Needs the ``dspy`` extra, so nothing else in the package may import this module."""

import asyncio
import concurrent.futures
import contextlib
import logging
import sys
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any, override

from promptpotter.shared.extras import Extra, require_extra

try:
    from dspy.teleprompt import Teleprompter
except ModuleNotFoundError:
    require_extra(Extra.DSPY)
    raise
else:
    # DSPy parks lazy stand-ins in `sys.modules`; importing a SUBMODULE of an unloaded one fails,
    # as the engine's imports below do.
    for _parked in list(sys.modules.values()):
        if type(_parked).__module__ == "dspy.utils.lazy_import":
            with contextlib.suppress(ImportError):
                getattr(_parked, "__file__", None)

from promptpotter.application.datasets.authored import ConfigLayers
from promptpotter.application.datasets.loaders import samples_from_dicts
from promptpotter.application.embedded_run import DefinitionDocuments, run_campaign
from promptpotter.application.maintenance.landing import entry_root
from promptpotter.connectors.dspy_module import PROGRAM_NODE, SCORE_KEY, DspyProgram, dataset_pipeline
from promptpotter.domain.campaign_config import ConfigPatch
from promptpotter.domain.export import PromptExport
from promptpotter.domain.phases import STOP_REASON_INFO, StopOutcome
from promptpotter.domain.run_mode import RunMode
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.spend import Budget

logger = logging.getLogger(__name__)


def compile_loop(*, goal: Mapping[str, Any] | None = None, **knobs: Any) -> ConfigPatch:
    """The goal and the knobs a compile sets, laid over `defaults.yaml` as its definition will be: refused here."""
    loop: ConfigPatch = ConfigPatch.model_validate({"optimization": knobs} | ({} if goal is None else {"goal": goal}))
    root = entry_root()
    ConfigLayers.over_defaults(root, loop.stated).config(root)
    return loop


@dataclass(frozen=True)
class Node:
    """ONE node: the winning prompt and tuned settings reach EVERY predictor of the program."""

    model: str
    temperature: float = 0.0
    tune: tuple[str, ...] = ("instruction", "persona", "answer_format")
    allowed: dict[str, list[str]] = field(default_factory=dict)
    # Reaches the predictor's ``lm`` only when named in ``tune``; frozen otherwise.
    extra: dict[str, Any] = field(default_factory=dict)


class PromptPotterOpt(Teleprompter):  # type: ignore[misc]  # dspy is follow_imports=skip
    def __init__(
        self,
        *,
        metric: Callable[[Any, Any], Any],
        dataset_name: str,
        loop: ConfigPatch | None = None,
        node: Node | None = None,
        task_description: str = "",
        scoring: str = f"clamp({SCORE_KEY})",
    ) -> None:
        super().__init__()
        self.metric = metric
        self.dataset_name = dataset_name
        self.loop = loop or compile_loop()
        self.node = node or Node(model="openai/gpt-4o-mini")
        self.task_description = task_description
        self.scoring = scoring
        # ``None`` until a compile finishes, and after one that did not.
        self.export: PromptExport | None = None

    @override
    def compile(self, student: Any, *, trainset: list[Any], valset: list[Any] | None = None) -> Any:
        """``valset`` is contract parity only: with no ``dataset_split``, the trainset is the pool."""
        coro = self.acompile(student, trainset=trainset)
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            return asyncio.run(coro)
        # SIGINT never reaches this thread: under a running loop, Ctrl+C no longer pauses the run.
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            return pool.submit(asyncio.run, coro).result()

    async def acompile(self, student: Any, *, trainset: list[Any]) -> Any:
        items = [{"query": _query_of(ex), "ground_truth": ""} for ex in trainset]
        if (distinct := len({row.key for row in samples_from_dicts(items)})) != len(trainset):
            raise ValueError(
                f"trainset has {len(trainset)} examples but only {distinct} distinct inputs — "
                "twin rows share one measurement, so each replays the other's score."
            )
        program = DspyProgram(student=student, metric=self.metric, examples=list(trainset))

        # The definition IS the projection of `loop` and `node`, so the run lays no config over it.
        definition = DefinitionDocuments(
            self.dataset_name,
            # In trainset order: the connector reads a sample's example off its position.
            source={"recipe": "rows", "shuffled": False, "items": items},
            pipeline=dataset_pipeline(
                model=self.node.model,
                temperature=self.node.temperature,
                extra=self.node.extra,
                tune=self.node.tune,
                allowed=self.node.allowed,
            ),
            campaign={
                **self.loop.stated,
                # The caller's metric already graded the sample; the formula carries it through.
                "evaluator": {"fitness": self.scoring},
                "optimizer_narrowing": {PROGRAM_NODE: {key: {"open": True} for key in self.node.tune}},
            },
            description=self.task_description,
            framing=TaskDecomposition(),
            origin={},
        )
        session, result = await run_campaign(definition, program=program, budget=Budget(), mode=RunMode())

        stop = STOP_REASON_INFO[result.end.reason]
        if stop.outcome is not StopOutcome.SUCCESS:
            said = ": ".join(filter(None, (stop.label, result.end.detail)))
            logger.warning("The compile of %s ended early, your program unchanged: %s", self.dataset_name, said)
            return student
        self.export = session.store.campaigns.read_export(session.hop)
        if self.export is None or PROGRAM_NODE not in self.export.prompts:
            return student
        return _with_instructions(student, self.export.render(PROGRAM_NODE))


def _query_of(example: Any) -> str:
    """Stable across re-runs (sorted keys): what lets a second compile reuse measurements."""
    inputs = example.inputs().toDict()
    return "\n".join(f"{k}: {inputs[k]}" for k in sorted(inputs))


def _with_instructions(student: Any, prompt: str) -> Any:
    copy = student.deepcopy()
    for predictor in copy.predictors():
        predictor.signature = predictor.signature.with_instructions(prompt)
    return copy
