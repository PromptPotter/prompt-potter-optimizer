"""A priced head-to-head's mint line reads back at the terminal with every bound
(`promptpotter/application/views/render/answers.py`)."""

import shlex

from promptpotter.application.views.render.answers import head_to_head_command
from promptpotter.domain.command_payloads import MintHeadToHeadPayload
from promptpotter.presentation.cli import main as cli_main


def test_a_priced_mint_line_reads_back_at_the_terminal_with_every_bound() -> None:
    # A lifted axis reads back as None: spelled as anything but its word, the line is refused.
    arms = [{"arm_key": "a", "optimization": {"optimizer": "capo"}}]
    for budget in ({"usd": 5}, {"usd": 5, "rounds": "unbounded"}, {"tokens": "unbounded"}):
        request = {"head_to_head_id": "h", "arms": arms, "budget": budget}
        mint = MintHeadToHeadPayload.model_validate({"dataset_name": "ds", "head_to_head": request})
        words = shlex.split(head_to_head_command(mint))[3:]
        assert cli_main.budget_from_args(cli_main._PARSER.parse_args(words)) == mint.head_to_head.budget, words
