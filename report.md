# ln15: cv2 joined on ln14, the reply form shown on the race in step

DONE. Base `1d2eb140b` (ln14, `release/next`). Tip `arc/ln15` = `fdd1f0f3d`. origin/main: Fri Dec 18 12:00:05 2026 +0100. No paid call, no wipe, no migration code.

| Commit | What | `promptpotter/` | tests |
|---|---|---|---|
| `7062d4be9` | cv2 1: the reply form, held (potter, gepa) | +27 -9 | 0 |
| `58b3000d5` | cv2 2: a failing row whole | +44 -36 | 0 |
| `2a543af6a` | cv2 3: a line per true label | +59 -29 | 0 |
| `771f57c12` | cv2 4: how an arm lost | +35 -17 | 0 |
| `255cdd77e` | cv2 5: a fork keeps its dropped arms | +73 -18 | +2 -2 |
| `38c52b232` | cv2 6: fix and claim in 35 words | +9 -5 | 0 |
| `bc6cc432b` | ledger, CHANGELOG | 0 | 0 |
| `fdd1f0f3d` | regenerated, two ceilings | +5 -5 | 0 |

cv2's follow-ups are folded: `c98eb59eb` split by hunk into 3 and 5, `80c570827`'s code into 5. The sources joined without a conflict.

**Where they meet, checked on 385 banked requests.** Shown rows are the arm's own sheet: C1.3, cut at 18 of 20, reads "read on 18 samples", as the readout has it. The adopted pick is never listed as tried: `Round.proposed` leaves the `ADOPTED` role out. No code was needed.

**Gate** `--py --web --against 1d2eb140b`: 32 checks, 31 green at the tip (23 kept from the full run minutes before; only ledger text moved between). `equals-main` red, as accepted. No capo, capo-pobb or levi leg of their own moved.

| Moved legs | Links |
|---|---|
| gepa, all 10 | 1 |
| potter, nested, `controlled/foreign` | 1, 2, 3, 6, and 4 where an arm was tried; requests only |
| `controlled*/arm-*`, `arms-unread/arm-*` | the same; the arms share one request folder, so capo's shows potter's calls and its derived files stand |
| `controlled/`, `controlled-bare/` | 5 as well (an operator's rewind) |
| potter's L4 legs | the same links; decisions move, the inner origin holding potter's prompt |
| `graded-fitness-resumed`, `controlled/foreign` | round files too: only where a citation was found (2; 3) |

| | ln14 | tip |
|---|---|---|
| treatment capo / capo-pobb / levi | 7320cde5 / f37cc3bf / af8b90da | same |
| treatment gepa | bc8c0514a3b75ebb | 49651eb28646d7fc |
| treatment potter | 66d78625fb9fe4f8 | 498a155a29f59a86 |
| estimator | 8d9367e32c14b7dd | a4250ce5690cc51c |
| behaviour gepa / potter | 4c16e11d / 34c5c8e7 | 0c42a7af / f9f59c34 |
| landing key (`landing_key.json`) | | unmoved |
| `SERVED_CONTRACT` | 366c334b0efa29a4 | e14c66b247cb4abb |

**Leg `potter`, round 2's requests, before -> after** (file size: critique 15472 -> 17155, L1 26737 -> 27962)
- Both: no form -> `[llm_only.answer_format — held, not yours to replace] Put the final answer alone in the 'answer' field…`
- Critique: `[#177] | Premises: final conjunction track… | scored: FALSE` -> `[#177] | its query and run: SAMPLE TRANSCRIPTS | scored: FALSE`
- L1: `the truth : TRUE 7 (35%) | …` -> `true Uncertain: 4 of 6 right, wrong mostly as FALSE (1)`
- Both: `r1 C1.3 from C0 eliminated short of its set` -> `…, read on 18 samples, 0 out of form · by true label FALSE +3 -1, TRUE +2 -1, …`

**The gate's `ok`: reproduced, filed under R30, not built.** `--only offline-run,served-values` said `ok` with 1 of 9 entries built and stale keys; alone it built nine and went red. An honest verdict moves three defs: `graph.py::schedule`, `graph.py::_said`, `gate.py::main`. Under `--changed` it still says so.

| Net lines | `promptpotter/` | tests | scripts | docs | webapp | research | all |
|---|---|---|---|---|---|---|---|
| ln14 | +133 | 0 | 0 | +24 | 0 | 0 | +163 |
| `origin/main` | -110 | -9,730 | +850 | -9,991 | +437 | +2,064 | -15,954 |

**NOT LEAN:** `package_lines` 110,537 -> 110,661, `p_reads` 284 -> 286, both cv2's; ceilings raised. `test_lines` 16,779 and `test_facts` 228 stand. No fact added or deleted.

**Decided in-run**
- cv2's report owes nothing inside potter's own files that one edit closes: its `dispatch.injections` symptom is a package really walked at run time, so keying it whole is right.
- R30's stale counts (16,691, 227) are restated. R27's paragraph names what cv1 and cv2 widened it to.
- `wip/ln15` holds the same tree with its `wip:` commits unfolded.

**For the landing:** banked gepa and potter origins re-key. Link 6 is still unproven on a real model (cv2).

**Rows closed:** none. **Rows filed:** R27 "A repeat is refused by a word match nobody measured" (cv1's and cv2's as one; cv2 closed the wrong-parent half). R29 "No leg holds an L2 fork that drops a round", "No offline leg shows a solver without a trace" (both re-tested here: 0 requests). R30 "`offline-run` says `ok` for entries it did not build". **Symptoms:** none new.
