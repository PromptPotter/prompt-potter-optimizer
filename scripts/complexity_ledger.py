"""The size check: hand-written lines, functions, types and wrong-way imports, each under a ceiling.

    python scripts/complexity_ledger.py                # the counts; the gate's `surface-ledger`, red where one rose
    python scripts/complexity_ledger.py --edges        # each wrong-way import, under its knot or its pieces' pair
    python scripts/complexity_ledger.py --rebaseline   # each ceiling to its count: the lander's, at a landing

A count that rose raises its `BASELINE` row in the same commit, its reason in the COMMIT BODY; a
fall edits nothing.
"""

import re
import sys
from pathlib import Path

from gatehouse.kit import sources
from gatehouse.layering import ladder, ladder_knots, piece_pairs, pieces, walked
from processes import REPO, replace_changed

BASELINE = {
    # Lines of the package's own Python: a change removes more than it adds (operator, 2026-11-13),
    # judged, not counted (2026-11-14): a raise names the substance its lines carry.
    "package_lines": 109568,
    # `model_copy(update=…)` calls: each a copy `StrictModel.model_copy` revalidates, keys no rename sees.
    "model_copy_updates": 122,
    # The `__init__.py` files that re-export names instead of staying empty.
    "reexport_shims": 0,
    # Campaign-config knobs, plus the node knobs each optimizer member declares.
    "config_leaf_fields": 108,
    # `Settings` fields — what the environment can set.
    "settings_env": 37,
    # Parameters annotated `Any`.
    "any_params": 29,
    # `dict[str, Any]` maps declared in `domain/`.
    "domain_any_maps": 51,
    # Models that opt out of `StrictModel`'s `extra="forbid"`.
    "models_lax": 12,
    # Injections the optimizers' members price — each a block an optimizer prompt can carry.
    "injections": 22,
    # Escalation rules, priced the same way: every cause a layer above L1 fires on.
    "escalation_rules": 6,
    # Function-local imports of the package's own modules. The bare invocation's first-run check
    # is an application read, and `--help` loads no use case, so it is named as a string in `main()`,
    # as is the account the terminal door opens and hands each verb (`args.stores`), and the release
    # line the welcome, `new` and `resume` say on entry (`_say_release`).
    "deferred_imports": 9,
    # `TYPE_CHECKING` imports on a file-level import cycle: a knot hidden, not cut (`_type_cycles`).
    "type_cycles": 0,
    # Imports against the import ladder (`gatehouse/layering.py::_LADDER`), a member's past its fence among them;
    # `--edges` prints each under the knot that holds it.
    "ladder_edges": 7,
    "piece_edges": 358,
}

# The one Python file a script writes.
_GENERATED = REPO / "promptpotter/presentation/api/served_contract.py"
# Matched by line, a child program's in a quoted string among them.
_FUNCTION = re.compile(r"^\s*(?:async )?def \w", re.MULTILINE)
_TYPE = re.compile(r"^\s*(?:class \w+[(:\[]|type \w+(?:\[.*\])? = )", re.MULTILINE)


def _python(name: str, root: str) -> dict[str, int]:
    files = (path for path in sources(REPO / root, "*.py") if path != _GENERATED)
    texts = [path.read_text(encoding="utf-8") for path in files]
    return {
        f"{name}_lines": sum(len(text.splitlines()) for text in texts),
        f"{name}_functions": sum(len(_FUNCTION.findall(text)) for text in texts),
        f"{name}_types": sum(len(_TYPE.findall(text)) for text in texts),
    }


def _browser_lines() -> int:
    roots = (REPO / "webapp" / root for root in ("app", "components", "lib"))
    files = (path for root in roots for path in sources(root, "*.ts", "*.tsx", "*.css"))
    return sum(len(p.read_text(encoding="utf-8").splitlines()) for p in files if ".generated." not in p.name)


def _rebaseline(counted: dict[str, int]) -> None:
    script = Path(__file__)
    text = script.read_text(encoding="utf-8")
    for row, count in counted.items():
        text = re.sub(rf'^(    "{row}": )\d+,$', rf"\g<1>{count},", text, count=1, flags=re.MULTILINE)
    replace_changed(script, text)


def main(args: list[str]) -> int:
    walk = walked()
    against, inward = ladder(walk)[2], pieces(walk)[1]
    if "--edges" in args:
        for held, edges in (*ladder_knots(against).items(), *piece_pairs(inward).items()):
            print(f"{held} ({len(edges)})", *(f"  {edge}" for edge in edges), sep="\n")
        return 0
    counted = {
        **_python("package", "promptpotter"),
        **_python("scripts", "scripts"),
        **_python("tests", "tests"),
        "browser_lines": _browser_lines(),
        "ladder_edges": len(against),
        "piece_edges": len(inward),
    }
    if "--rebaseline" in args:
        _rebaseline(counted)
        return 0
    risen = [row for row, count in counted.items() if count > BASELINE[row]]
    for row, count in counted.items():
        print(f"{row:<18}{count:>8} / {BASELINE[row]}{'  ROSE' if row in risen else ''}")
    if risen:
        print("Subtract instead, or raise the row in `BASELINE` and say why in the commit body.")
    return bool(risen)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
