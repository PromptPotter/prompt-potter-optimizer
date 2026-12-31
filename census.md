# nx-sweep: census of what the one-request round may no longer need

Base `f8988914` (`base/roots84`). Written before any edit. Lines are hand-written code lines read off the base.

**How each was read.** Names nothing refers to, fields nothing reads, parameters no caller varies, CSS classes no
component names and web symbols used once (syntax-tree scans over package, scripts, tests, research, webapp); lines
the offline straight legs never ran; every shipped `pipeline.yaml`, `family.yaml` and `dataset.yaml`.

**Two proofs an item can fail.**
- *Request*: a panel's name and sentence are in what L2 reads (`l1_panels`) and in the menu its reply picks from. So
  deleting any panel changes L2's request, shipped to l1_generate or not.
- *Digest*: potter's digest also holds the syntax tree of each potter line the straight legs never ran, and of
  constants and class fields. Deleting such a line moves it though no request or decision moves, and voids banked origins.

## A. Read by a shipped round: stays

| Item | Who reads it |
|---|---|
| `param_offers.py` (44), `offered_writes`, `_settings` | the `<settings>` a writer may answer with |
| `mutation_memory` | l1_generate and L2, shipped |
| `l1_failures` | l1_generate, L2; its body runs only after a refusal or a backend failure |
| `training_questions` | l1_generate, shipped; required of its set |
| `failing_samples`, the checker's half | l1_generate where a checker grades and no right answer exists |
| `parent_rows`, `sample_transcripts`, `transcript_chars` | l1_critique; a checker's rows are read by their runs |
| `length_budget`, its "at most" and "between" wordings | every writer request; "between" once the text is over budget |
| `k_max`, `demo_pool` | justlogic ships `k_max: 5` |
| `behavior_checks.py` (24) and `review_facts` | round facts a user sees |
| `rewrite.py`, `bench/node_context.py` faces, `optimizer_contract.py`, `optimizer_manifest.py` | every class member has a reader; those with one reader are read by a shipped member |
| `read_params.py` | one class per served read, none tied to a round's shape |
| `NodePane.tsx`, `candidate-views.ts::armsBuiltBy` | which arms a call built; no CSS class or symbol is left over |

## B. No shipped setting reaches it, and what stops it

| Item | Where | Lines | What reaches it | What is lost | Fails |
|---|---|---|---|---|---|
| `Names.optional` | `library.py` 27, 101, half a docstring | 2 | nothing: no reply field sets it | nothing | digest |
| labelled half of `failing_samples`: near misses, tied δ, cluster order, `MISS_PANEL_CHARS` | `panels.py` 485-510, parts of 514-526, 688-699, 702-756 | ~50 | a campaign that writes the panel into the critique's, L2's or L3's set; l1_generate always holds `training_questions`, which silences it | those nodes' δ-ordered miss list; `parent_rows` holds the same rows | digest |
| `answer_distribution`, `_tally`, `closed_set` | `panels.py` 373-398, `facade.py` 179-182 | ~32 | a set written by hand, or L2 or L4 picking it | the tally by class and the constant answer's score | request, digest |
| `notes_chars` (shipped 0) with its ask and reply field | `panels.py` 650-667, `schemas.py`, `knobs.py` | ~30 | an L4 axis (`param_keys` of l1_critique) | the critique's written working | request (template slots, wire), digest |
| `transcript_rounds` (shipped 0) | `panels.py` 257-268, 300-301, `knobs.py` | ~20 | an L4 axis of l1_generate; a campaign's own setting on l1_critique | an earlier candidate's failed run | digest |
| `escalation_ladder: l1_l2` | `knobs.py` 56 and its sentence | 2 | a campaign, L4: the ablation arm | one arm of the ablation | digest |

## C. Never proposed (the brief)

The critique, L2, L3 and their places; `n_variants`; `mating`, `recombine` and `l2_recombination_pool`; the block pool.

## D. Reading

`0420dd9f` took the edit format, its wire schema, its citations, its aimed rows, its behaviour checks and its web view
with it. What is left either serves a shipped round or fails one of the two proofs. Section B's first row and the
stale comment in `l1.py::parse_population` ("the placeholder check below": no such check) are tried next.
