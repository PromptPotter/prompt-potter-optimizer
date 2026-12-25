# sc20: commits 42 to 48 of the third laying

**No fault in any of the seven commits, and both suites are green at commit 48. Nothing must change for this range to stand.**
Read off `regroup/2026-12-25-check3` (`9259b9007`). `check_range.py` ran as given; the script needed no mending, its newest part (served values by each commit's own gate) included.

## Faults

| Commit | Laid again | ruff, import, mypy, page types, served values, ledger, hook, subject |
|---|---|---|
| 42 `1f9df763a` | `0990405c8` | ok |
| 43 `32e2bf2ff` | `7febe0cb4` | ok |
| 44 `cde80e595` | `763724657` | ok |
| 45 `571a0c4ad` | `5bcc90277` | ok |
| 46 `bd4a2b3ad` | `11591d45b` | ok |
| 47 `f8897e64d` | `22e1964e0` | ok |
| 48 `27023dd81` | `ddf4be47c` | ok; its generated files came out as pushed |

`arc/sc20` holds them. Its tip's tree is `release/next`'s (`77e996455`), byte for byte. `faults.json` is empty.

## Tests at commit 48

- `gate.py --only pytest`: green. `gate.py --only vitest`: green (7 files, 14 tests). No red test to sort.
- Not run, since not asked: `offline-run`, `journeys` and `equals-main`; `pytest` is not the journeys.

## Passing states

Compared: every hand-written line 42 to 47 add, against the same file at 48. No code is laid here only to be replaced, but for two docstring lines (last item). What is left is small, and none of it blocks:

- **44, `code-debt-cleanup.md`, R15**: 44 takes out two of its three rows, while the table and the section go on saying "3 rows" until 48 (which takes the last one and says 0). Change of the plan: 44 says "1 row" and "1 row stands".
- **42, `CHANGELOG.md`**: the line "A deleted campaign's page says it is gone…" is joined into 43's "Signing in from a shared link…". No change needed.
- **42, `jobs/launcher/admission.py`**: two docstring lines go in 44, with the function's rewrite there. No change needed.

End state, not of the laying: R23 says "1 row" and holds 2; R32's table says 9 and its section holds 8 (counted by bold row titles).

## New hunks (check2 against check3)

- 42: a cleared grading part (`below`, `blank`), a pin opening on its own run's weights (`composite_formula` on a cycle), the run's terms in the masthead line, a pinned entry's own label. Each is the commit's subject; the names they use exist there. The R25 probe's "2 lines" is true at 42.
- 44: the round that passes ungradable cells names the part each lacks (`PanelGatePass.elects_on`). Record, words, setting text and message agree.
- 47: the names its comments are pointed at exist there, and each stood already at the series' base, so none repairs a rename of this series. The README and manual lines on held-out rows now build on commit 6, rightly.
- 43, 45, 46, 48: hunks moved between commits, messages, and ledger lines. Nothing to mend.

## Messages

The changed lines of 42 to 45 and 48 are true at their commit. Nothing to mend.

## The list's last column

- **42, 43, 46, 47**: true. 46 was tried: on v0.9.2 the page's compile fails at the import when `dspy` is imported first, and with "pipeline.connector missing" otherwise; at 46 the same script gets as far as asking for an API key.
- **44**: too wide in one place. Limits follow the fork a run makes itself; an operator's fork inherits none (`persistence-and-state.md`), and in v0.9.2 the limits known at launch already went along. v0.9.2 also stopped a comparison, unless one of its runs could not be paused yet. Wording:
  "a judge that stops answering stops the run; stopping a comparison stops every run; limits changed mid-run follow a run onto its own fork"
- **45** (text not new): "only where the corrected p-value says so" holds for controlled comparisons; one that is not controlled still gets a verdict, off its plain p-value. Wording:
  "in a controlled comparison, two sides are called different only where the corrected p-value says so; others show no corrected p-value"
- **48**: "inside only" is true.
