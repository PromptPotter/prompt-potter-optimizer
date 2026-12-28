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
    "package_lines": 109876,
    "package_functions": 6797,
    "package_types": 1862,
    "scripts_lines": 13035,
    "scripts_functions": 662,
    "scripts_types": 51,
    "tests_lines": 16260,
    "tests_functions": 827,
    "tests_types": 59,
    # The webapp's TypeScript and styles, vitest's files among them.
    "browser_lines": 34355,
    # Imports against `gatehouse/layering.py`'s two orders: `_LADDER` (a member's past its fence too) and `_PIECES`.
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
