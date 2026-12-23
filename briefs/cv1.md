# cv1: the critique and L1 read what the round measured

You are chain **cv1**. Root **R27** (potter's wire), widened: *what potter's critique and L1 are shown is the round as measured, whole enough to act on, with one name for each arm.* File it so. Read `common.md` and
`wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`), `docs/concepts/dispatch-hub.md`, `docs/architecture.md` § 0. This stub wins over all.

- **Model: Opus. BASE: `470f3ca17`** (`origin/arc/ln10`): `git fetch origin arc/ln10 && git checkout -B arc/cv1 470f3ca17`.
- **Where it comes from:** a script over all 116 optimizer calls of 18 L4 inner runs (12-23). The rounds that count most (1 and 2) are the ones starved. Files: `promptpotter/application/optimizers/potter/`
  (`dispatch/injections/panels.py`, `dispatch/bundle.py`, `dispatch/schemas.py`, `l1.py`, `behavior_checks.py`), `bench/node_context.py`, `domain/round.py`. **Verify each at its def before you change it; a
  finding you cannot reproduce on a leg or a unit read is dropped and said.**

## Links, one commit each, in this order (most valuable first; push `wip/cv1` after each)
1. **Clusters survive.** `l1.py::distil_critique` / `schemas.py::_struck` strike a cluster holding fewer rows than the DETECTABLE MOVE (14 or 15 of a 120-row round), while the critique is shown 20 failing rows and told
   "at least 2" and "up to 3 clusters". So 10 of 116 clusters survive with the floor, 71 of 95 without; in rounds 1 and 2, 26 of 36 critiques passed none on. The floor goes; "at least 2 shown rows" stays the one
   rule. `targets_a_cluster` says "no cluster offered" instead of a tick when there is none.
2. **The solver's working is the transcript.** `node_context.py::transcript` returns only a separate reasoning trace, so a solver that reasons in its reply shows its last 60 characters ("REPLY ENDS"), and "quote the broken
   reasoning step" asks for text nobody sent: 0 of 116 calls held one. Where a node has no trace, its visible reply is its transcript, cut by `transcript_chars` at the existing cut. No second channel.
3. **One row cap.** `panels.py::_shown_misses` caps rows of tied or missing difficulty at 5 (`MISS_TIED_CAP`) once any ruler exists; every round draws new rows, so nearly all are. Rounds 1 and 2 show about 19 of 65
   misses, rounds 3 and 4 about 8. One cap, 20, whatever the ruler knows; the order stays the ruler's where it has one.
4. **A window that binds.** `transcript_rounds: 2` reached 1 of 16 requests: earlier arms' misses join one pool of 3 places that the parent's 60 misses fill (`_transcript_plan`). At a window above 0 the earlier runs hold
   places of their own. At 0, requests are byte-equal.
5. **One name for each arm.** FAILING SAMPLES means the line's parent; ALREADY TRIED and "THE PARENT'S RUN HIT" mean the round's adopted pick (`round.py::reference_rows`, `_repeatedly_lost`, `_edit_row`): one row
   stands as hit and as missed by "the parent" in half the prompts with that panel. Each panel names its arm (C0, C1.3) and what an edit was made from; a hit row the current parent misses goes.
6. **"Already tried" is true.** `_r_mutation_memory` / `candidate_diff.py::candidate_idea` marks siblings of the same round (44 of 48) and misses real repeats (19 of 20). Compare with earlier rounds alone, on the stated
   mechanism. If no honest test exists, the mark goes: a wrong mark is worse than none. An edit is labelled by the election's own verdict (`_Edit.verdict`), never by a second test.
7. **Text is cut after its point, never before.** `VARIANT_PROSE_MAX` 320 cuts 75 of 210 mechanisms, whose last part is the change, and 20 of 72 Fix lines. Put the change first in the declared shape, or give it its own
   bounded field; every list and string stays bounded. `clustered_sample_ids` accepts the ids of rows shown in SAMPLE TRANSCRIPTS too.
8. **The critique and L1 read one ruler.** The critique says "No θ: none of its samples is rated" seconds before L1 is told θ exists (`members.py::L1Critique.adapt`, `panels.py::detectable_rows`). Fold the round's rows
   before the critique reads, or show neither.

- **Beside you:** `pl1` (`election.py`, `layer_state.py::_r_rendered_prompt`, `facade.py::line_reads`, `_earlier_misses`), `lv2` (levers, `pipeline.yaml` `param_keys`), `op1` (`inner/transcript.py`), `sr1`, `of1`, `ln11`.
- **Keys move** (accepted by the operator): name each and its author. Rendered size: state the mean `l1_critique` and `l1_generate` request size before and after on two legs; the discretionary shares stand unless a link
  shows they cut its text, and then say what gave way. **No row's text beyond what these panels already carry leaves for a new place.**
- **Proof:** for each link, the rendered panel before and after on one leg, printed short in the report. Full gate `--py --web --against 470f3ca17` at the tip, `--changed` between. No migration code. No paid call, no
  xdist, no WSL gate, never `--no-verify`.
- **Push:** `wip/cv1` after every commit, then `arc/cv1`, `out/cv1-report`, under 100 lines.
