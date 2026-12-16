"""What the example's proposing nodes send."""

from typing import TYPE_CHECKING

from promptpotter.application.optimizer_contract import Calls, Target
from promptpotter.application.optimizers.rewrite import task_description
from promptpotter.domain.optimizer_template import FilledPrompt

if TYPE_CHECKING:
    from promptpotter.application.optimizer_contract import NodeContext

__all__ = ["rephrase_prompt", "reword_filled"]


def rephrase_prompt(ctx: NodeContext, *, instruction: str) -> str:
    node = ctx.read(Target).prompt_node
    return (
        ctx.read(Calls).prompt().compile_prompt(task_description=task_description(ctx, node), instruction=instruction)
    )


def reword_filled(ctx: NodeContext, *, instruction: str) -> FilledPrompt:
    node = ctx.read(Target).prompt_node
    return FilledPrompt({}, {"task_description": task_description(ctx, node), "instruction": instruction})
