# nd1: fourteen ordinary public tasks as datasets

**The hub could not be reached from here (huggingface.co: 403 by this session's network policy), so no bank was loaded and
nothing below is measured on rows.** The definitions are written from `nd1-sources.yaml`; the load commands are at the end.

- Base `77e99645546fad4aa187a45a944a173c846f914f`; `origin/main` last moved Fri Dec 18 12:00:05 2026 +0100.
- `c424c4ca` the family with its 14 members and README; `784d2aa7` docs. +582 lines, none under `promptpotter/`, `tests/`
  or `webapp/`. No test, model call, score or dataset row.

| Half, in line | Sets | Rows the cut asks for |
|---|---|---|
| SEARCH | `vehicle-part` · `bill-area` · `question-type` | 810 · 1,000 · 1,000 |
| SEARCH reserve | `news-section` | 900 |
| PROOF | `assistant-intent` · `clause-type` · `wiki-class` · `cve-severity` · `answer-grade` · `symptom` · `defined-term` | 1,000 · 1,000 · 1,000 · 800 · 800 · 853 · 687 |
| PROOF reserves 1 to 3 | `policy-answer` · `study-answer` · `finance-topic` | 1,000 · whole split · 1,000 |

- **Left out: none, and none has passed.** Different texts, double golds, labels spelled two ways, the commonest share and
  the longest text are all unmeasured. No set should take a seat before the load below.
- **Mended: nothing.** All 14 `source:` blocks equal the sources file, field for field, checked by a script.
- **The loader takes such a family as it is**; no root fix was needed.
- **Proof.** Each definition opens (`definitions-open`). Each cut runs in the repo's loader on made-up rows, which says
  the templates and strata names fit the code, not that the hub's columns and labels do. `gate.py --py --web --against <base>`: 32 checks green, 4
  unchanged since green; `equals-main` UNMOVED on every leg, so no digest moved. `--digests` was not run apart.
- **`new public-tasks/cve-severity --preview` did not run:** it asks for an OpenRouter key and a TermNorm endpoint.

What the load is likeliest to turn up:
- **Two golds.** The sources file counts fewer texts than rows for `cve-severity` (792/800), `answer-grade` (788/800),
  `symptom` (849/853) and `news-section` (799/800); a repeat with another gold refuses the bank. Sets with no `stratum` are
  checked over the whole split, before the cap.
- **Too few rows.** `question-type` where a type holds under 100; `bill-area` was seen on 300 rows only.
- **`finance-topic`** answers with bare numbers whose meaning the solver is never shown, so a prompt cannot reason to them.
- `datasets` is locked at 5.0.1, which runs no loading script: a revision that is still a script will not load.

Decided in-run: `sp_budget_origin: 100`, as `unwritten-rules/`; no `elimination_n_min`, which the brief does not list, so the
default 6 stands. One line in `research/datasets/CLAUDE.md` says the PROOF half stays unread.

## Appendix: load commands

From a checkout of `arc/nd1` with its `.venv`, one set at a time. It prints counts, never a row, and
goes through the repo's own loader. Save the script below as `/tmp/load_public_tasks.py`, then:

```bash
export HF_HOME=/tmp/hf-nd1
for s in vehicle-part bill-area question-type news-section assistant-intent clause-type wiki-class cve-severity \
         answer-grade symptom defined-term policy-answer study-answer finance-topic; do
  PYTHONPATH=. .venv/bin/python /tmp/load_public_tasks.py $s; rm -rf /tmp/hf-nd1
done
```

```python
"""Load public-tasks banks through the repo's loader; print counts only, never a row. Args: set names. --fake: made-up rows."""
import collections
import sys

from promptpotter.application.datasets import loaders
from promptpotter.application.datasets.authored import runnable_definition
from promptpotter.application.maintenance.landing import entry_root
from promptpotter.infrastructure.store.dataset_access import ResolvedDataset

root = entry_root()
fake = "--fake" in sys.argv
real = loaders.source_rows


def made_up(src, names=()):
    strata = src.get("strata") or [f"label {i}" for i in range(12)]
    cols = {"text", "question", "reference_answer", "student_answer", "headline", "short_description", src["query"]}
    return [
        {**{c: f"{c} {i}" for c in cols}, "context": {"labels": ["A", "B"], "contexts": [f"a {i}", "b"]}, src["truth"]: strata[i % len(strata)]}
        for i in range(12000)
    ]


for name in [a for a in sys.argv[1:] if a != "--fake"]:
    full, tier = f"public-tasks/{name}", root.research_datasets_root
    src = runnable_definition(ResolvedDataset(full, tier / full, "research", tier, root.install_datasets_root)).source
    rows = (made_up if fake else real)(src, names=(src["truth"],))
    loaders.source_rows = lambda *_a, _rows=rows, **_k: list(_rows)
    loader = loaders.BANK_RECIPES[src.recipe](src)
    golds = collections.defaultdict(set)
    cut = loader.rows()
    for query, truth in map(loader.draw, cut):
        golds[query].add(truth)
    two = sum(len(g) > 1 for g in golds.values())
    said = f"{name}: source {len(rows)}, read {len(cut)}, different texts {len(golds)}, texts with two golds {two}"
    try:
        bank = loaders.kept_rows(loader.load())
    except Exception as exc:  # the refusal's text quotes a row, so only its kind is printed
        print(f"{said}; REFUSED ({type(exc).__name__})")
        continue
    count = collections.Counter(s.ground_truth for s in bank)
    n = count.most_common(1)[0][1]
    spelled = collections.Counter(" ".join(label.casefold().replace("_", " ").split()) for label in count)
    print(
        f"{said}; bank {len(bank)}{'' if len(bank) >= 630 else ' TOO FEW'}, labels {len(count)}, spelled two ways "
        f"{sum(v > 1 for v in spelled.values())}, commonest {n / len(bank):.1%}, longest text "
        f"{max(len(s.query) for s in bank)} chars, longest gold {max(map(len, count))} chars"
    )
```
