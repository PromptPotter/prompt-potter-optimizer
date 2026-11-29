# b5-fixtures: the webapp's served-shape fixtures are generated, and the hand builders go (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/b5-shared.md`.

**BASE.** `origin/base/w-wave3` at `700a462b9a8bf573163c891aac6033dbf02cb22b`. Batch 4 runs beside you and touches none of your files. It may
regenerate `webapp/lib/types.generated.ts`, which is regenerated at landing.

**Why (map E2, row "A hand-kept mirror of the served shapes").** `webapp/lib/test-fixtures.ts` (663 lines, 33
exports, imported by 30 webapp files) hand-writes default values for about 30 Python-served types. It is the
repo's most frequent cross-language ripple: it co-changes with `live_dashboard.py` and `domain/dashboard_rows.py`
more than any other pair. `types.generated.ts` already derives the shapes, but nothing derives the values.

**Old code. Account for every item: deleted, or re-homed (where, and why).**
- Each hand-written default body in `test-fixtures.ts`. Twenty-five builders take a `Partial<…>` override: among
  them `configParam`, `lifetimeSpend`, `couponStatus`, `unreadOverlap`, `producerReading`, `verificationMark`,
  `hierarchyState`, `currentRound`, `liveRow`, `roundDoc`, `dash`, `summaryCandidate` and `summaryRound`. The
  others take positional arguments: `estimate`, `pairedReading`, `runStanding`, `health`, `armReading`,
  `hierarchyCandidate`, `roundsOf`, `subtreeCycle`, `subtreeCampaign` and `roundOfArms`.
- The constants `OWNER_FILABLE`, `LISTED_DELETE` and `servedLabel`.
- Small helpers that build no served value (`accountKey`, `providerRoute`, `ownLevel`, `supersededTag`,
  `cycleTags`, `hierarchyStep`, `armedCaps`). Each stays only if it computes something no served value carries;
  name each one that stays.

**The collapse.** One served value per type is generated, the way `scripts/build_ts_types.py` generates
`types.generated.ts`.
- The values are read off the offline world's served run (`scripts/offline_world.py`, one new export).
- The gate's existing offline run produces them. Never add a second world run to the gate.
- The gate's drift check covers the generated file, so a served field added without regenerating fails.
- A test's fixture is the generated value plus its overrides, through one generic builder.
- If a served type has no value in the world's run, keep its builder, name it, and name the leg that would
  serve it. Never invent a value.
- If a test's assertion depended on a hand default, re-point it at the generated value and list each one.

**Data.** None, and no engine code. Every leg is unmoved.

**Owns:**
- `webapp/lib/test-fixtures.ts` and its importers (import lines, plus test bodies only where a default
  moved);
- `scripts/build_ts_types.py`, or a sibling generator step, and the generated fixtures file;
- `scripts/offline_world.py`: one new export function;
- the gate's drift check for the new file.

Not yours: `tests/factories.py`, its Python twin.

**Done when:**
- every item is accounted for;
- `test-fixtures.ts` holds no default for a served type and is at most 120 lines (give its count and the
  generated file's);
- a served field added without regenerating fails the gate (show it);
- `python scripts/gate.py --web` and the full gate are green;
- every leg is unmoved.
