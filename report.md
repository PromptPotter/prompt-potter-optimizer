# nx-words: training set, test set, one final result

`arc/nx-words`, 7 commits off f898891. **Nothing should land before you have looked at `pictures/`** (old above new).

| Old word a person read | New | Old word in the changed lines, before → after |
|---|---|---|
| held-out, held out | test set, test questions | 53 → 4 (all the command `held-out`) |
| bench set / rows / split | test set, test questions | 19 → 0 |
| bench pass, bench headline | final test, final result | "bench" 166 → 85; what stays is code names |
| search split, train split | training set | 5 → 0 |
| unseen, never saw | test set, "no round read" | 12 → 0 |
| final check | test set | 3 → 0 |
| "Read" (the manual's list) | questions the writer read | 1 → 0 |

**The final number, before.** Page, `cycles` and MCP: "bench fitness 20% → 90%" (test set, no count). `optimized.txt`: "held out 90% of 10 rows (start 20%)" under "fitness 95% of the 20 rows that chose it" (training). Terminal's end: a Bench line (test) and "Selected fitness 95%" (training, unnamed). Export report: "bench 90% n=10". So they did differ: 95% was training, 90% was test.
**After.** All say "Final result 20% → 90% of 10 test questions" or "Final result not tested yet", from `BenchScore.final`. The training figure beside it says "of 20 training questions".

**Small wrong words, a commit each**
- "1 questions": one function counts now (d55e308).
- `lift_per_usd` printed as dollars: a plain number under "lift per $" (5088b1f).
- "vs origin", "over its origin": "start" (41a9114). The lift's note named "the adopted's 20%"; it was the start's.
- Commands named on the page beside its buttons: gone (6d531d4). `cycles` shares the page's figures, so it no longer lists them either; the terminal's ending still does.

**For you to decide**
1. While untested, the page shows the training figure (95%) only on hovering over Leader; `cycles`, export and terminal print it. Showing it would add text to the header, so I left it.
2. Word lengths move their neighbours: the header wraps at another link, and setup's test-set field now sits beside its sentence (picture 1). No style was touched.
3. The command is still `held-out`. Renaming it changes what people type.

**Left, and why.** Texts in the optimizers' files ("search split", "held-out rows", some shown among setup's knobs): an edit there changes the optimizer's key and voids paid starts; do them with the next re-key. Text a model reads. "Bench" for the shared engine. "Origin" as the first prompt's card name. The dataset titled "head-to-head bench". `README.md` still says "held-out"; nx-docs owns it.

**Proof.** Full gate green on the tip (28 checks: types, lint, web tests, offline run). Decisions, requests and digests of all five optimizers unchanged. The intermediate commits were type-checked before a last one-sentence edit, the tip after it. No test added or removed.
**Size.** `package_lines` 104023 → 104046 (+23) and functions 6524 → 6529: the package did not shrink, the shared sentence and its counts are the growth. `browser_lines` 30219 → 30216. Tests unchanged.
**Pictures.** Made-up numbers from the offline run. "Run wedged" in picture 2 is my run held still, before and after alike. The page's campaign list shows no final figure, so picture 4 is the terminal's list and the export.
