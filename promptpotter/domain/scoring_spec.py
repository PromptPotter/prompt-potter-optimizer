import ast
from collections.abc import Mapping
from typing import Literal, NamedTuple


class ScoringSpec(NamedTuple):
    """``per_cell`` is evaluated on ONE cell: a round mean hides a slow cell behind a fast one."""

    per_sample: str | None
    per_cell: str | None
    scorer_id: str
    # The block's dials while they wait on the origin's read: a criterion pending grades no objective.
    pending_dials: str | None


DialKind = Literal["anchored", "unit"]

CRITERION_BASE = "fitness"


class Dial(NamedTuple):
    """At ``anchor`` or below a cell keeps its score, at twice it loses half of ``weight``."""

    weight: float
    anchor: float | None = None
    rewards: bool = False


def _dial_factor(name: str, dial: Dial) -> str:
    keep = round(1.0 - dial.weight, 9)
    if dial.anchor is None:
        if dial.rewards:
            return f"({keep} + {dial.weight} * {name})"
        return f"(1.0 - {dial.weight} * {name})"
    if dial.anchor <= 0.0:
        raise ValueError(
            f"the dial on {name!r} has anchor {dial.anchor}: a cost nobody measured above zero "
            "cannot be weighed against."
        )
    return f"({keep} + {dial.weight} * {dial.anchor} / max({dial.anchor}, {name}))"


def anchored_criterion(dials: Mapping[str, Dial]) -> str:
    factors = [_dial_factor(name, dial) for name, dial in dials.items() if dial.weight]
    return " * ".join([CRITERION_BASE, *factors])


def _number(node: ast.expr) -> float | None:
    if not isinstance(node, ast.Constant) or isinstance(node.value, bool):
        return None
    return float(node.value) if isinstance(node.value, int | float) else None


def _product(node: ast.expr) -> list[ast.expr]:
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
        return [*_product(node.left), node.right]
    return [node]


def _weighted_term(node: ast.expr) -> tuple[str, float, float | None] | None:
    """``w * name`` as ``(name, w, None)``, or ``w * a / max(a, name)`` as ``(name, w, a)``."""
    if not isinstance(node, ast.BinOp):
        return None
    if isinstance(node.op, ast.Mult) and isinstance(node.right, ast.Name):
        weight = _number(node.left)
        return None if weight is None else (node.right.id, weight, None)
    if not isinstance(node.op, ast.Div):
        return None
    scaled, floor = node.left, node.right
    if not (isinstance(scaled, ast.BinOp) and isinstance(scaled.op, ast.Mult)):
        return None
    weight, anchor = _number(scaled.left), _number(scaled.right)
    if (
        weight is None
        or anchor is None
        or not isinstance(floor, ast.Call)
        or not isinstance(floor.func, ast.Name)
        or floor.func.id != "max"
        or floor.keywords
        or len(floor.args) != 2
        or _number(floor.args[0]) != anchor
        or not isinstance(floor.args[1], ast.Name)
    ):
        return None
    return (floor.args[1].id, weight, anchor)


def _dial_of(node: ast.expr) -> tuple[str, Dial] | None:
    if not isinstance(node, ast.BinOp):
        return None
    term = _weighted_term(node.right)
    keep = _number(node.left)
    if term is None or keep is None:
        return None
    name, weight, anchor = term
    if isinstance(node.op, ast.Sub) and keep == 1.0 and anchor is None:
        return (name, Dial(weight))
    # A factor that does not reach 1.0 at its best is not a discount, and no dial describes it.
    if isinstance(node.op, ast.Add) and abs(keep + weight - 1.0) < 1e-9:
        return (name, Dial(weight, anchor, rewards=anchor is None))
    return None


def anchored_criterion_dials(formula: str) -> dict[str, Dial] | None:
    """``None`` where *formula* is not an anchored criterion, or names a term twice."""
    try:
        tree = ast.parse(formula, "<scoring formula>", "eval")
    except SyntaxError:
        return None
    base, *factors = _product(tree.body)
    if not isinstance(base, ast.Name) or base.id != CRITERION_BASE:
        return None
    dials: dict[str, Dial] = {}
    for factor in factors:
        dial = _dial_of(factor)
        if dial is None or dial[0] in dials:
            return None
        dials[dial[0]] = dial[1]
    return dials
