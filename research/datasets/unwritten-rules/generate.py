"""Writes each set's `dataset.yaml`, `origin.yaml` and `task.md` from its `rows.py`, and the README's table:

python research/datasets/unwritten-rules/generate.py
"""

import json
import runpy
from collections import Counter
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import yaml
from unwritten_rules import KEPT, Row, Task

HERE = Path(__file__).resolve().parent
WRITTEN = "# Written by ../generate.py from rows.py: edit that and rerun it, never this file.\n"
KINDS = {"calc": "a result", "norm": "a text", "rule": "a label", "house": "a label"}
HEAD = "| Set | Answer | Hidden rules | Solved, plain → told | Constant answer | In L4 |\n|---|---|---|---|---|---|\n"


def dumped(layer: dict[str, Any]) -> str:
    return yaml.safe_dump(layer, sort_keys=False, allow_unicode=True, width=1000)


def dataset(task: Task, rows: Sequence[Row]) -> str:
    items = [json.dumps({"query": row.query, "ground_truth": row.answer}, ensure_ascii=False) for row in rows]
    own: dict[str, Any] = {"card": {"title": task.domain, "summary": task.body}}
    own |= {"fixed_answers": True} if task.fixed_answers else {}
    own |= {"campaign": {"evaluator": {"fitness": f"clamp({task.matcher}(predicted, ground_truth))"}}}
    lines = ",\n".join(", ".join(items[i : i + 10]) for i in range(0, len(items), 10))
    return f"{WRITTEN}{dumped(own)}source:\n  items: [\n{lines}]\n"


def origin(task: Task) -> str:
    fields = {
        "persona": "",
        "task_intent": task.task_intent,
        "problem_description": "",
        "instruction": task.instruction,
    }
    fields |= {"thinking_style": ""} | ({"answer_format": task.answer_format} if task.answer_format else {})
    return f"{WRITTEN}# A field left blank takes away the text TermNorm serves for it.\n{dumped({'llm_only': fields})}"


def framing(task: Task) -> str:
    stated = {"domain": task.domain, "pipeline_purpose": task.pipeline_purpose or task.task_intent}
    stated |= {name: getattr(task, name) for name in ("data_characteristics", "optimization_goals", "key_challenges")}
    return f"---\n{WRITTEN}{dumped(stated)}---\n# {task.domain}\n\n{task.body}\n"


def places() -> dict[str, str]:
    """Where L4 seats each set, off its paid members."""
    seated: dict[str, str] = {}
    for member in ("debug", "screen", "confirm"):
        read = yaml.safe_load((HERE.parent / "promptpotter-self" / member / "dataset.yaml").read_text(encoding="utf8"))
        panel = read["panel"]
        for seat in panel.get("tasks") or [{"inner_dataset": name} for name in panel["axes"]["inner_dataset"]]:
            seated[seat["inner_dataset"]] = f"`{member}`" + (", held out" if seat.get("held_out") else "")
    return seated


def table_row(name: str, task: Task, rows: Sequence[Row], place: str) -> str:
    solved = "not asked" if task.solved is None else "{}% → {}%".format(*task.solved)
    (answer, held), *_ = Counter(row.answer for row in rows).most_common(1)
    rules = "; ".join(rule.name for rule in task.rules)
    return f"| `{name}` | {KINDS[name.split('-')[0]]} | {rules} | {solved} | {held / len(rows):.0%} ({answer}) | {place} |\n"


if __name__ == "__main__":
    seated, table = places(), HEAD
    for source in sorted(HERE.glob("*/rows.py")):
        task: Task = runpy.run_path(str(source))["TASK"]
        name, rows = source.parent.name, task.rows()[:KEPT]
        for file, text in (
            ("dataset.yaml", dataset(task, rows)),
            ("origin.yaml", origin(task)),
            ("task.md", framing(task)),
        ):
            (source.parent / file).write_text(text, encoding="utf8", newline="\n")
        table += table_row(name, task, rows, seated.get(f"{HERE.name}/{name}", ""))
    readme = HERE / "README.md"
    prose, _, _ = readme.read_text(encoding="utf8").partition(HEAD)
    readme.write_text(prose + table, encoding="utf8", newline="\n")
