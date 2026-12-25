# kd1: the critique reads every row and works in notes

**`arc/kd1` = `b0bc4f87` on `2f30c523`, one commit. Prepared, not adopted. One gate check is red and is yours to decide: `journeys`.**

- **Lines**: `promptpotter/` +127/-97, package lines 112739 → 112778 (**+39**, target +40). Tests +1/-1; `test_lines` 16888 and `test_facts` 231, both unchanged. No fact added.
- **Gate at the tip**: 31 checks, 30 green. `surface-ledger` is green because two ceilings are raised: `injections` 23 → 24 (`every_row`), `package_lines` to 112778.
- **The red**: `tests/journeys/test_straight.py:61` wants `shown_reply`, a critique showing a run's `MODEL REPLY`. That heading comes only from a transcript, and the tested critique shows none. The patch drops transcripts too, so it must fail there as well (read in the code, not run). Holdout, so not edited. Needed if adopted: drop `shown_reply` (`scripts/offline_run.py:1696` and the assert), or lay `sample_transcripts` and `failing_samples` on that leg's critique.

## Byte for byte, patch against tip
Potter alone, `offline_run.py --optimizer potter --straight --rounds 10`, key order counted: 10 `l1_generate`, 10 `l1_critique`, 3 `l2_context`, 1 `l3_plan`. Every prompt, model, host order, effort, temperature and `max_tokens` is equal. **One difference**: inside the `notes` schema, `description` stands before `type` (the patch wrote that object by hand). Also, by the reply model and not on the wire: a reply without `notes` is now asked again, where the patch took it.
In both throwaway trees the capture was written unsorted. In the patched tree the offline world was also made to list the two hosts, which it otherwise refuses there.

## CAPO, GEPA, LEVI (captured requests, base → tip)
| node | model, host | effort | temperature | max_tokens |
|---|---|---|---|---|
| capo_init, capo_mutate, capo_crossover | minimax-m3.1-flash, Together → deepseek-v4.1-flash-1214, primalabs/mxfp4 then relace/prime | not sent → none | 1.0 | 8000 |
| gepa_reflect | same | not sent → none | 0.6 (top_p 0.95) | 16384 |
| levi_refine | same | not sent → none | 1.0 | 16384 |
| levi_paradigm_shift | same | not sent → none | 1.0 | 4096 |

Their manifests state no thinking setting taken from a paper.

## L4 (`--l4`, smoke member, outer prompts, base → tip)
The outer critique keeps the same `SAMPLE TRANSCRIPTS` and `FAILING SAMPLES` rows; only inner run ids differ. What moves is the new instruction and answer format, model, hosts and effort. Outer `l1_generate`: "Clusters, largest first:", the shorter `targets_rows` description, and `every_row` as one more panel an outer edit may place (13 → 14). It also quotes the critique's new texts, being the prompt under edit. Diff below.

## Moves in `offline-run` and `equals-main` (against `2f30c523`)
- CAPO, GEPA, LEVI: requests only, no decision.
- Potter: requests. Decisions move in the L4 legs and, as `ledger.optimizer_calls`, in `healed` and `healed-cut`.
- Behaviour keys: capo 09305b8e → 1f6a6ee1, capo-pobb f83d81b2 → 891db43b, gepa 430d2a9d → f5c29643, levi 973493cf → 8410f674, potter 11b55684 → a3670b0b. Corpus restated.
- `--digests`: estimator 2309a121 → 8681517d, capo bf5c287a → b394cd32, capo-pobb 9dab8ccc → b1aceb92, gepa 64f078c2 → c5d1dce0, levi 92e7c1ee → d0279074, potter dd18630f → 51b2632e.

## Decided in-run
- **Effort sits in `call_target`** and is required there. It is laid only on nodes running that model: a node given another model keeps its own effort, else its model's floor. Without this the example plugin's node was refused.
- **`clustered_sample_ids` is gone.** `panels.py::marked_rows` reads the rows the filled prompt shows, plus the cells edits keep losing: MUTATION MEMORY marks those in one line that is no row's own.
- **`every_row` is silent where a layout lays both old panels**, since a layout edit can add a panel but never remove one.
- **`_check_targets_a_cluster` stays.** `l1_generate`'s answer format, which the patch leaves alone, still asks for rows "all from ONE cluster". The shortened `targets_rows` description no longer says so: a mismatch in what was tested.
- `failing_samples` has no part only the critique used, because the L4 family lays it.

## Before you adopt
- `every_row` has no size limit in the critique, as tested. A large round makes a long prompt.
- A user who picks a model that refuses `none` must set its effort too; potter's own `low` is gone.
- The new `default_route` applies to every OpenRouter node running this model. `unwritten-rules` names it for its solver, so those cells may get new keys (not measured).

## Rows closed
None.
## Rows to file
None beyond the red above.
## Symptoms
- `research/datasets/unwritten-rules/family.yaml:12`: its solver's key may name hosts TermNorm never sends. Root: the open row "A call key the backend never sends is taken in silence".

## Script and output
```python
"""Every request potter sends over one offline campaign, patched tree against the tip: `compare.py PATCHED TIP`."""
import difflib, json, pathlib, sys
from collections import Counter
old, new = (pathlib.Path(p) / "potter/requests" for p in sys.argv[1:3])
names = [{f.name for f in d.glob("L[123]*.json")} for d in (old, new)]
print("only one side:", sorted(names[0] ^ names[1]))
kinds, seen = Counter(), Counter()
def lines(v): return v.splitlines() if isinstance(v, str) else json.dumps(v, indent=1, ensure_ascii=False).splitlines()
for n in sorted(names[0] & names[1]):
    a, b = (json.loads((d / n).read_text())["request"] for d in (old, new))
    kinds[n.split("_")[0]] += 1
    for k in sorted(a.keys() | b.keys()):
        x, y = a.get(k), b.get(k)
        if json.dumps(x) == json.dumps(y): continue   # key order counts
        if k == "messages": x, y = ("\n".join(str(m["role"]) + ": " + str(m["content"]) for m in v) for v in (x, y))
        d = "\n".join(l for l in difflib.unified_diff(lines(x), lines(y), "patched", "tip", n=0, lineterm="") if not l.startswith("@@"))
        seen[(n.split("_")[0], k, d)] += 1
print("requests compared:", dict(kinds))
settings = {(n.split("_")[0], json.dumps({k: v for k, v in json.loads((new / n).read_text())["request"].items() if k not in ("messages", "response_format", "seed")}, sort_keys=True)) for n in names[1]}
for s in sorted(settings): print("tip sends", *s)
for (node, key, d), c in seen.items(): print(f"--- {node} {key} x{c}\n{d}")
if not seen: print("no difference")
```
```
only one side: []
requests compared: {'L1CritiqueOutput': 10, 'L1GenerateOutput': 10, 'L2ContextOutput': 3, 'L3PlanOutput': 1}
tip sends L1CritiqueOutput {"max_tokens": 16000, "model": "deepseek/deepseek-v4.1-flash-1214", "provider": {"allow_fallbacks": true, "max_price": {"completion": 0.39999999999999997, "prompt": 0.09999999999999999}, "order": ["primalabs/mxfp4", "relace/prime"]}, "reasoning": {"effort": "none"}, "temperature": 0.3, "usage": {"include": true}}
tip sends L1GenerateOutput {"max_tokens": 20000, "model": "deepseek/deepseek-v4.1-flash-1214", "provider": {"allow_fallbacks": true, "max_price": {"completion": 0.39999999999999997, "prompt": 0.09999999999999999}, "order": ["primalabs/mxfp4", "relace/prime"]}, "reasoning": {"effort": "none"}, "temperature": 0.4, "usage": {"include": true}}
tip sends L2ContextOutput {"max_tokens": 8000, "model": "deepseek/deepseek-v4.1-flash-1214", "provider": {"allow_fallbacks": true, "max_price": {"completion": 0.39999999999999997, "prompt": 0.09999999999999999}, "order": ["primalabs/mxfp4", "relace/prime"]}, "reasoning": {"effort": "none"}, "temperature": 0.3, "usage": {"include": true}}
tip sends L3PlanOutput {"max_tokens": 8000, "model": "deepseek/deepseek-v4.1-flash-1214", "provider": {"allow_fallbacks": true, "max_price": {"completion": 0.39999999999999997, "prompt": 0.09999999999999999}, "order": ["primalabs/mxfp4", "relace/prime"]}, "reasoning": {"effort": "none"}, "temperature": 0.5, "usage": {"include": true}}
--- L1CritiqueOutput response_format x10
--- patched
+++ tip
-     "type": "string",
+     "description": "Your working, before any cluster: each condition with its answer, tested on the rows shown.",
-     "description": "Your working, before any cluster: each condition with its answer, tested on the rows shown."
+     "type": "string"
```

## L4 diff, outer critique and generate, second round
```diff
===== potter/l4/requests/L1CritiqueOutput_1.json
## messages
--- base
+++ tip
@@ -50 +50 @@
-Extract the DISTINCT failure clusters — different root causes, not different examples of one — name the axis that targets the largest, and write the concrete change. Judge each failure against what TASK CONTEXT asks and what CURRENT PROMPTS already tell the solver.
+Extract EVERY DISTINCT failure cluster — different root causes, not different examples of one — name the axis that targets the largest, and write the concrete change. Judge each failure against what TASK CONTEXT asks and what CURRENT PROMPTS already tell the solver.
@@ -54 +54,9 @@
-failure_highlights: ONE ENTRY PER CLUSTER, largest first. A cluster is a MECHANISM that at least two rows a panel marks `[#id]` share: read every row of FAILING SAMPLES and put each id in the ONE cluster whose mechanism it shows; a row sharing none is no cluster and is left out. Each id appears ONCE in the whole reply, so a cluster's list ends at its last row; an id no panel marks is struck, and a cluster left narrower is dropped mechanically while the other clusters stand. The next L1 targets a cluster by its rows and writes ONE edit that must hold for every row the cluster spans, so claim the mechanism in GENERAL terms and name the decisive step the rows' reasoning shares, as SAMPLE TRANSCRIPTS and each row's last step show it. Before claiming a bias (e.g. "over-hedges"), check it against the shown ground-truth labels — a fix that trades one error class for another is not a fix. L2 and the next L1 see only these plus your priority_fix. An empty list when two rows missed for one reason is a defect of THIS node, not a clean run.
+notes: write it FIRST, before any cluster, as long as the rows need, up to about 900 words. Group the rows shown by their true
+answer. For each group find what its inputs share that the rows of the other groups lack: a word, a kind of thing, a place, an amount,
+a count, a time, a date, or two of them together. Write each as `condition -> answer`, with the number that separates the rows where it
+is a number, and test it on every row shown: name each row that contradicts it by its [#id], then narrow it, split it or give it an
+exception. The clusters, and the change, are then written from the conditions that stood.
+
+failure_highlights: ONE ENTRY PER CLUSTER, largest first. A cluster is a MECHANISM that at least two rows a panel marks `[#id]` share: read every row the parent misses and put each id in the ONE cluster whose mechanism it shows; a row sharing none is no cluster and is left out. Each id appears ONCE in the whole reply, so a cluster's list ends at its last row; an id no panel marks is struck, and a cluster left narrower is dropped mechanically while the other clusters stand. What the next L1 writes for a cluster must hold for every row it spans, so claim the mechanism in GENERAL terms and name the decisive step the rows' reasoning shares, as the answers beside the true ones show it. Before claiming a bias (e.g. "over-hedges"), check it against the shown ground-truth labels — a fix that trades one error class for another is not a fix. L2 and the next L1 see only these plus your priority_fix. An empty list when two rows missed for one reason is a defect of THIS node, not a clean run.
+
+Where the right answers follow a CONVENTION — a rule for reaching or writing the answer that CURRENT PROMPTS leave out or state wrongly and only the right answers show — group the rows by it, never by the solver's mistake: one wrong habit, such as the same answer to everything, hides several conventions. A cluster is then ONE convention, two that lead to the same answer are two clusters, and a row that shows several goes to the one with the fewest rows. The claim is the rule itself: its condition (with the number that separates its rows from the others, where there is one) and the answer or step it leads to. Check it once on every row shown that meets the condition: each has that answer, or follows a convention that comes first, which the claim then names as the exception; else change the condition. A row with the answer but not the condition refutes nothing, and a risk no row shows is no reason to leave a convention out. A convention only one row shows is no cluster: add it to priority_fix.
@@ -60 +68 @@
-Return JSON with the fields in EXACTLY this order — failure_highlights FIRST so it is never dropped when the output runs long:
+Return JSON with the fields in EXACTLY this order — notes FIRST, then failure_highlights:
@@ -62 +70,2 @@
-  "failure_highlights": [{"mechanism": "<a few words>", "claim": "<one sentence of at most 35 words: why these rows land wrong>", "sample_ids": [<id>, <id>, ...]}, ...],
+  "notes": "<your working, condition by condition>",
+  "failure_highlights": [{"mechanism": "<a few words>", "claim": "<one sentence of at most 35 words: why these rows land wrong or, where they follow a convention, its condition and the answer or step it leads to>", "sample_ids": [<id>, <id>, ...]}, ...],
@@ -67 +76 @@
-failure_highlights: at most 3, each with >=2 sample_ids from the panels' `[#id]` marks; each id appears once in the whole reply. suggested_axes: at most 4.
+failure_highlights: at most 8, each with >=2 sample_ids from the panels' `[#id]` marks; each id appears once in the whole reply. suggested_axes: at most 4.
@@ -140 +149,9 @@
-failure_highlights: ONE ENTRY PER CLUSTER, largest first. A cluster is a MECHANISM that at least two rows a panel marks `[#id]` share: read every row of FAILING SAMPLES and put each id in the ONE cluster whose mechanism it shows; a row sharing none is no cluster and is left out. Each id appears ONCE in the whole reply, so a cluster's list ends at its last row; an id no panel marks is struck, and a cluster left narrower is dropped mechanically while the other clusters stand. The next L1 targets a cluster by its rows and writes ONE edit that must hold for every row the cluster spans, so claim the mechanism in GENERAL terms and name the decisive step the rows' reasoning shares, as SAMPLE TRANSCRIPTS and each row's last step show it. Before claiming a bias (e.g. "over-hedges"), check it against the shown ground-truth labels — a fix that trades one error class for another is not a fix. L2 and the next L1 see only these plus your priority_fix. An empty list when two rows missed for one reason is a defect of THIS node, not a clean run.
+notes: write it FIRST, before any cluster, as long as the rows need, up to about 900 words. Group the rows shown by their true
+answer. For each group find what its inputs share that the rows of the other groups lack: a word, a kind of thing, a place, an amount,
+a count, a time, a date, or two of them together. Write each as `condition -> answer`, with the number that separates the rows where it
+is a number, and test it on every row shown: name each row that contradicts it by its [#id], then narrow it, split it or give it an
+exception. The clusters, and the change, are then written from the conditions that stood.
+
+failure_highlights: ONE ENTRY PER CLUSTER, largest first. A cluster is a MECHANISM that at least two rows a panel marks `[#id]` share: read every row the parent misses and put each id in the ONE cluster whose mechanism it shows; a row sharing none is no cluster and is left out. Each id appears ONCE in the whole reply, so a cluster's list ends at its last row; an id no panel marks is struck, and a cluster left narrower is dropped mechanically while the other clusters stand. What the next L1 writes for a cluster must hold for every row it spans, so claim the mechanism in GENERAL terms and name the decisive step the rows' reasoning shares, as the answers beside the true ones show it. Before claiming a bias (e.g. "over-hedges"), check it against the shown ground-truth labels — a fix that trades one error class for another is not a fix. L2 and the next L1 see only these plus your priority_fix. An empty list when two rows missed for one reason is a defect of THIS node, not a clean run.
+
+Where the right answers follow a CONVENTION — a rule for reaching or writing the answer that CURRENT PROMPTS leave out or state wrongly and only the right answers show — group the rows by it, never by the solver's mistake: one wrong habit, such as the same answer to everything, hides several conventions. A cluster is then ONE convention, two that lead to the same answer are two clusters, and a row that shows several goes to the one with the fewest rows. The claim is the rule itself: its condition (with the number that separates its rows from the others, where there is one) and the answer or step it leads to. Check it once on every row shown that meets the condition: each has that answer, or follows a convention that comes first, which the claim then names as the exception; else change the condition. A row with the answer but not the condition refutes nothing, and a risk no row shows is no reason to leave a convention out. A convention only one row shows is no cluster: add it to priority_fix.
@@ -150 +167 @@
-Return JSON with the fields in EXACTLY this order — failure_highlights FIRST so it is never dropped when the output runs long:
+Return JSON with the fields in EXACTLY this order — notes FIRST, then failure_highlights:
@@ -152 +169,2 @@
-  "failure_highlights": [{"mechanism": "<a few words>", "claim": "<one sentence of at most 35 words: why these rows land wrong>", "sample_ids": [<id>, <id>, ...]}, ...],
+  "notes": "<your working, condition by condition>",
+  "failure_highlights": [{"mechanism": "<a few words>", "claim": "<one sentence of at most 35 words: why these rows land wrong or, where they follow a convention, its condition and the answer or step it leads to>", "sample_ids": [<id>, <id>, ...]}, ...],
@@ -157 +175 @@
-failure_highlights: at most 3, each with >=2 sample_ids from the panels' `[#id]` marks; each id appears once in the whole reply. suggested_axes: at most 4.
+failure_highlights: at most 8, each with >=2 sample_ids from the panels' `[#id]` marks; each id appears once in the whole reply. suggested_axes: at most 4.
@@ -245 +263 @@
-inner run justlogic.d234-held__0820c28a5f64: stopped nothing_kept; its held-out rows from 0.500 to 0.500
+inner run justlogic.d234-held__99a3d9adece7: stopped nothing_kept; its held-out rows from 0.500 to 0.500
@@ -258 +276 @@
-inner run justlogic.d234__99ccfb6d5d4f: stopped nothing_kept; its held-out rows from 0.500 to 0.500
+inner run justlogic.d234__88ccf51ba989: stopped nothing_kept; its held-out rows from 0.500 to 0.500
@@ -271 +289 @@
-inner run justlogic.d234-held__1ea4c6109f2f: stopped nothing_kept; its held-out rows from 0.000 to 0.000
+inner run justlogic.d234-held__b45ed20107b1: stopped nothing_kept; its held-out rows from 0.000 to 0.000
@@ -284 +302 @@
-inner run justlogic.d234__d4f8803a7142: stopped nothing_kept; its held-out rows from 0.000 to 0.000
+inner run justlogic.d234__15df3bd73d10: stopped nothing_kept; its held-out rows from 0.000 to 0.000
## model
--- base
+++ tip
@@ -1 +1 @@
-"minimax/minimax-m3.1-flash"
+"deepseek/deepseek-v4.1-flash-1214"
## provider
--- base
+++ tip
@@ -7 +7,2 @@
-  "Together"
+  "primalabs/mxfp4",
+  "relace/prime"
## reasoning
--- base
+++ tip
@@ -2 +2 @@
- "effort": "low"
+ "effort": "none"
## response_format
--- base
+++ tip
@@ -37,0 +38,5 @@
+    "notes": {
+     "description": "Your working, before any cluster: each condition with its answer, tested on the rows shown.",
+     "maxLength": 8000,
+     "type": "string"
+    },
@@ -44 +49 @@
-       "maxItems": 3,
+       "maxItems": 8,
@@ -51 +56 @@
-     "description": "One per DISTINCT failure cluster, ≤3, largest first."
+     "description": "One per DISTINCT failure cluster, largest first."
@@ -77,0 +83 @@
+    "notes",
===== potter/l4/requests/L1GenerateOutput_1.json
## messages
--- base
+++ tip
@@ -163 +163,9 @@
-failure_highlights: ONE ENTRY PER CLUSTER, largest first. A cluster is a MECHANISM that at least two rows a panel marks `[#id]` share: read every row of FAILING SAMPLES and put each id in the ONE cluster whose mechanism it shows; a row sharing none is no cluster and is left out. Each id appears ONCE in the whole reply, so a cluster's list ends at its last row; an id no panel marks is struck, and a cluster left narrower is dropped mechanically while the other clusters stand. The next L1 targets a cluster by its rows and writes ONE edit that must hold for every row the cluster spans, so claim the mechanism in GENERAL terms and name the decisive step the rows' reasoning shares, as SAMPLE TRANSCRIPTS and each row's last step show it. Before claiming a bias (e.g. "over-hedges"), check it against the shown ground-truth labels — a fix that trades one error class for another is not a fix. L2 and the next L1 see only these plus your priority_fix. An empty list when two rows missed for one reason is a defect of THIS node, not a clean run.
+notes: write it FIRST, before any cluster, as long as the rows need, up to about 900 words. Group the rows shown by their true
+answer. For each group find what its inputs share that the rows of the other groups lack: a word, a kind of thing, a place, an amount,
+a count, a time, a date, or two of them together. Write each as `condition -> answer`, with the number that separates the rows where it
+is a number, and test it on every row shown: name each row that contradicts it by its [#id], then narrow it, split it or give it an
+exception. The clusters, and the change, are then written from the conditions that stood.
+
+failure_highlights: ONE ENTRY PER CLUSTER, largest first. A cluster is a MECHANISM that at least two rows a panel marks `[#id]` share: read every row the parent misses and put each id in the ONE cluster whose mechanism it shows; a row sharing none is no cluster and is left out. Each id appears ONCE in the whole reply, so a cluster's list ends at its last row; an id no panel marks is struck, and a cluster left narrower is dropped mechanically while the other clusters stand. What the next L1 writes for a cluster must hold for every row it spans, so claim the mechanism in GENERAL terms and name the decisive step the rows' reasoning shares, as the answers beside the true ones show it. Before claiming a bias (e.g. "over-hedges"), check it against the shown ground-truth labels — a fix that trades one error class for another is not a fix. L2 and the next L1 see only these plus your priority_fix. An empty list when two rows missed for one reason is a defect of THIS node, not a clean run.
+
+Where the right answers follow a CONVENTION — a rule for reaching or writing the answer that CURRENT PROMPTS leave out or state wrongly and only the right answers show — group the rows by it, never by the solver's mistake: one wrong habit, such as the same answer to everything, hides several conventions. A cluster is then ONE convention, two that lead to the same answer are two clusters, and a row that shows several goes to the one with the fewest rows. The claim is the rule itself: its condition (with the number that separates its rows from the others, where there is one) and the answer or step it leads to. Check it once on every row shown that meets the condition: each has that answer, or follows a convention that comes first, which the claim then names as the exception; else change the condition. A row with the answer but not the condition refutes nothing, and a risk no row shows is no reason to leave a convention out. A convention only one row shows is no cluster: add it to priority_fix.
@@ -173 +181 @@
-Return JSON with the fields in EXACTLY this order — failure_highlights FIRST so it is never dropped when the output runs long:
+Return JSON with the fields in EXACTLY this order — notes FIRST, then failure_highlights:
@@ -175 +183,2 @@
-  "failure_highlights": [{"mechanism": "<a few words>", "claim": "<one sentence of at most 35 words: why these rows land wrong>", "sample_ids": [<id>, <id>, ...]}, ...],
+  "notes": "<your working, condition by condition>",
+  "failure_highlights": [{"mechanism": "<a few words>", "claim": "<one sentence of at most 35 words: why these rows land wrong or, where they follow a convention, its condition and the answer or step it leads to>", "sample_ids": [<id>, <id>, ...]}, ...],
@@ -180 +189 @@
-failure_highlights: at most 3, each with >=2 sample_ids from the panels' `[#id]` marks; each id appears once in the whole reply. suggested_axes: at most 4.
+failure_highlights: at most 8, each with >=2 sample_ids from the panels' `[#id]` marks; each id appears once in the whole reply. suggested_axes: at most 4.
@@ -266 +275 @@
-Clusters (target ONE by its rows; the edit must hold for every row it spans):
+Clusters, largest first:
@@ -300 +309 @@
-inner run justlogic.d234-held__1ea4c6109f2f: stopped nothing_kept; its held-out rows from 0.000 to 0.000
+inner run justlogic.d234-held__b45ed20107b1: stopped nothing_kept; its held-out rows from 0.000 to 0.000
@@ -313 +322 @@
-inner run justlogic.d234__d4f8803a7142: stopped nothing_kept; its held-out rows from 0.000 to 0.000
+inner run justlogic.d234__15df3bd73d10: stopped nothing_kept; its held-out rows from 0.000 to 0.000
## model
--- base
+++ tip
@@ -1 +1 @@
-"minimax/minimax-m3.1-flash"
+"deepseek/deepseek-v4.1-flash-1214"
## provider
--- base
+++ tip
@@ -7 +7,2 @@
-  "Together"
+  "primalabs/mxfp4",
+  "relace/prime"
## reasoning
--- base
+++ tip
@@ -2 +2 @@
- "effort": "low"
+ "effort": "none"
## response_format
--- base
+++ tip
@@ -47 +47 @@
-        "description": "The rows this edit must hold for, by their `[#id]` marks — at least two, and all inside ONE critique cluster where the CRITIQUE panel lists clusters.",
+        "description": "The rows this edit must hold for, by their `[#id]` marks — at least two.",
@@ -274,0 +275 @@
+                        "every_row",
@@ -285 +286 @@
-                      "maxItems": 13
+                      "maxItems": 14
@@ -303,0 +305 @@
+                        "every_row",
@@ -314 +316 @@
-                      "maxItems": 13
+                      "maxItems": 14
@@ -332,0 +335 @@
+                        "every_row",
@@ -343 +346 @@
-                      "maxItems": 13
+                      "maxItems": 14
@@ -361,0 +365 @@
+                        "every_row",
@@ -372 +376 @@
-                      "maxItems": 13
+                      "maxItems": 14
```
