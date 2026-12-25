"""Rules of a call's price (`infrastructure/llm/telemetry.py::call_price`): what a reply said it billed is
the call's bill only where it is a measurement."""

from factories import workspace

from promptpotter.domain.spend import TokenAccount
from promptpotter.infrastructure.llm.telemetry import call_price
from promptpotter.infrastructure.run_scope import scoped


def test_a_reported_cost_that_is_not_a_finite_number_at_or_above_zero_reads_as_unreported() -> None:
    # A cost no bill can be is kept as said beside our rate's price (here a replayed row's recorded
    # rate), never filed as the bill; with no rate to read, the call stays unread, held at its bound.
    usage = TokenAccount(input=1000, output=200)
    with scoped(account=workspace()):
        for said, recorded, read in (
            (0.002, None, ("reported", 0.002, None)),
            (0.0, None, ("reported", 0.0, None)),
            (-0.5, 0.0014, ("rate_priced", 0.0014, "-0.5")),
            (float("nan"), 0.0014, ("rate_priced", 0.0014, "nan")),
            (float("inf"), 0.0014, ("rate_priced", 0.0014, "inf")),
            (-0.5, None, ("unread", None, "-0.5")),
        ):
            price = call_price(
                "optimizer", usage, model="m", provider="nobody", served_by=None, cost_usd=said, recorded=recorded
            )
            assert (price.read, price.usd, price.said) == read, (
                f"a reply saying {said!r} was priced {price.read} at {price.usd!r}: a cost no reading took was filed "
                "as the bill, or not kept as said"
            )
