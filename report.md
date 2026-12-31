# nx-docs: a reader understands the new round

Base f8988914 (`base/roots84`); origin/main 25fa3438, Mon Dec 28 15:51:58 2026 +0100. `arc/nx-docs`: docs and skills +66 -62, README in its own commit (+4 -4, can be left out). Docs without the README end 11 bytes shorter; no skill grew.

**A reader notices:** manual 03 has two new sections, "What a round does" and "What counts as better" (right answers, time, price), the 100-row table worked out (20 held out, 40 read, 40 compared in two races of 20), what "no unread question is left" means, and that a run stops before its limit.

## Wrong or missing, old -> new
- manual 03: "whichever trips first halts it" -> a call is sent only where its most still fits, so a run stops before its limit; up to a quarter is kept for the final test. Added: read rows never grade a prompt written from them; one prompt of a pipeline's several is written a round.
- candidate-elimination: alt text "One round: a parent is mutated into three candidates" -> "An earlier version's round, with three candidates". "right and in time, under an answer time" -> "right and within each limit the goal sets".
- verdict-resolution: "With three arms ... some arm beats its parent most of the time" -> one new version leads by chance in many rounds. "in time under an answer time" -> each limit. Stall list lacked `too_dear`.
- scoring-and-memory: start prompt asked on the set-aside questions "as no one had read them" -> because that takes no question from a race (a check-in's model may have read some). "in time where it names one" -> each limit.
- persistence-and-state: "potter's generator must name in its own [title] every lever it moves": no check does that; deleted.
- potter-self: `param_scope_discipline`, `intra_round_paraphrase`, `theme_mode_collapse` are in no code; the "rationale" field is gone; several variants a round were assumed. onboarding: the goal lacked `within_usd`.
- README: "stops at $0.05" -> "before it has spent $0.05"; 40 examples (20 in a small table); what the model learned from never grades its work; one prompt a round; the replay's alt text says an earlier version.
- To make room, repeats and filler were cut in manual 01, 04, 05, the-loop, dispatch-hub, candidate-elimination and verdict-resolution. Manual 05 no longer says the first round holds most of the gain: no figure stood beside it.

## Code strings to mend (not edited)
- `assets/datasets/defaults.yaml`, comment on `goal`: names `within_s`, not `within_usd`.
- `potter/knobs.py`, `per_round_resubset`: new rows come first "while the split holds any"; it does not say that the run ends there where a writer reads right answers.

## What a reader still cannot find
- A picture of a round as it is now: the round picture and the replay show three versions.
- A real run's output with one version a round: manual 04's sample block has two, and says so.
- In the README, that a table of 20 rows or fewer is not split, so the model has read the rows it is compared on (manual 03 says it).

## Checks
- `gate.py --changed` before the first commit: "28 checks green in 99.3s". One word in onboarding.md changed after it.
- Full `gate.py` at the tip: "28 checks green in 61.6s (69.9s of checks), 18 unchanged since green".
- Digests against the base: not run; no file under `promptpotter/`, `webapp/`, `scripts/` or `tests/` differs. No paid call.
- Also read, no sentence on a round wrong: backend-integration, gate-readings, mask-projection, observability, access-model, potter-box, potter-release. Owed: nothing.
