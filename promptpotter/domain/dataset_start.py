"""Why a dataset cannot be started HERE: one reason the listing serves and every opening refuses with."""

from enum import StrEnum

from promptpotter.shared.errors import ErrorCategory, OperatorInputError, PotterError, SendRefusedError
from promptpotter.shared.worded import Worded


class StartBlock(StrEnum):
    """Why a check-in cannot open a dataset here, as `START_BLOCK_WORDS` words it."""

    VERIFIER_GRADED = "verifier_graded"
    EMPTY = "empty"
    MISSING_EXTRA = "missing_extra"
    UNREADABLE = "unreadable"
    BACKEND_UNREACHABLE = "backend_unreachable"
    SOURCE_UNREACHABLE = "source_unreachable"


START_BLOCK_WORDS: Worded[StartBlock, str] = Worded(
    {
        StartBlock.VERIFIER_GRADED: "Each sample is graded by running a verifier rather than by a "
        "labelled answer, so it is launched from the command line, not from here.",
        StartBlock.EMPTY: "It holds no row with both a query and an answer.",
        StartBlock.MISSING_EXTRA: "It runs through a Python extra this install lacks.",
        StartBlock.UNREADABLE: "This release cannot read it. An older one made it, or one of its files is wrong or gone.",
        StartBlock.BACKEND_UNREACHABLE: "Its backend is not answering; it opens once the backend is up.",
        StartBlock.SOURCE_UNREACHABLE: "This install could not fetch its rows from their source.",
    }
)
assert START_BLOCK_WORDS.keys() == set(StartBlock)


class SourceUnreachableError(SendRefusedError):
    """The network's, no value anyone wrote: a run it ends stops as a backend outage does, never refused."""

    code = "backend_unreachable"


def unstartable(name: str, block: StartBlock, *, source: str | None = None) -> PotterError:
    """Why *name* cannot start, raised by what blocked it: its definition's block is its operator's
    422; an unreachable *source*, named by where its rows were asked of, is the network's 503. A
    missing extra is the install's own error (`shared/extras.py::MissingExtraError`)."""
    said = f"{name}: {START_BLOCK_WORDS[block]}" + (f" Asked of: {source}." if source else "")
    details = {"reason": block.value} | ({"source": source} if source else {})
    if block is StartBlock.SOURCE_UNREACHABLE:
        return SourceUnreachableError(said, category=ErrorCategory.CONNECTION, details=details)
    return OperatorInputError(said, code="dataset_unstartable", details=details)
