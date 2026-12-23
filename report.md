# r24g: a cycle is named by its address

All five links are built and proven. Base `2a7ecf5d0`; `origin/main` last commit Fri Dec 18 12:00:05 2026 +0100. Tip `4e13fb290` on `arc/r24g`.

| link | sha | promptpotter | tests | webapp |
|---|---|---|---|---|
| 1 read | `db9b42297` | +105 −121 | +6 −17 | +45 −74 |
| 2 command | `085dd0e08` | +122 −142 | +19 −24 | +85 −109 |
| 3 viewed | `4477109ec` | +20 −9 | +2 −2 | +733 −902 |
| 4 pin subject | `4e13fb290~1` | +7 −3 | none | +91 −50 |
| 5 Delete | `4e13fb290` | +9 −9 | none | +57 −55 |

Whole chain: +1217 −1433. `test_lines` 17540 → 17524 (link 2), `test_facts` 239 throughout. LEAN: links 3 and 4 add package lines, the served parts the browser cut from text; the chain still removes 21.

**Proof.** Full gate `--against 2a7ecf5d0` at the tip: 33 checks, 30 green, the 3 red are the base's own (below). 102 legs are `UNMOVED; derived UNMOVED`; five interrupted or gated capo legs report their derived files alone, `UNMOVED`. The same at links 3 and 4 in isolation: the brief let them move at links 1 to 3 and none did. `--digests` are equal at base and tip. No member, manifest, toolkit or scoring file is opened.

**Red at the base, alike:** `test_a_waiting_send_names_holds_that_were_open`; `doc-claims` (the ledger cites `domain/archive_row.py::Grading`, which names nothing); `offline-run` (`behaviour_keys.json` is stale; regenerate it at the landing).

**Step** `b4a64a69a794c846` → `9a4e58f35a06b620`: 14 homes, none refused. Home `437e5045d3700d5a` held 14 cycle commands: 7 digests cut again, 7 kept and named.

**Link 4's comparison:** the served key against the browser's over two homes, 24 cycles and 94 candidates (84 in inner runs) and each line's leader: none differs.

**Decided in-run**
- Link 5 is two types over one base: the subtree read cannot say the act, because an inner campaign has no Delete of its own.
- Fork-preview's route moved in link 2, with its payload.
- A pin no tree on screen holds is read at its address; a refusal is said under Leader's roster.
- The browser validates no address: a malformed one shows the server's refusal. The masthead shows the whole address.
- `address.ts::namesCycle` still tells a line from a cycle by its text, before any read lands.

No fact added or deleted, no wipe. Every shot the links owe was seen over offline homes; none is attached.

## Rows closed
- **A dataset-cells read holds its own address**
- The `lib/ids.ts` parsers (a bullet; its emptied heading "Numbers and words" goes too)
- **A listed campaign's Delete is typed nullable**

## Rows to file (all § R24)
- **A launch's filed `hop` is joined by the browser** (r24g): `command_effects.py::LaunchedJob.hop` is served as two ids, and `useLaunch.ts` and `useIngestFlow.ts` join them through `address.ts::hopAddress`. Root: the launch serves its cycle's address; this moves the landing key with a step. Chain r24l. **Re-test:** `hopAddress` has no launch caller.
- **The evidence subject is a second served spelling of a cycle** (r24g): `Subject.key` beside `Subject.address`, asked by `EvidenceParams`, joined with its mask by `reads.ts::pinSubject`. Root: evidence is asked at the address, whose grammar lacks a mask. Chain r24l. **Re-test:** `Subject` has one spelling on the wire.
- **A `Validated` hands its body what it located** (r24g): `evidence/read.py::{evidence_version, subject_evidence, _Located, _at}` and `EvidenceParams.validated` locate a subject twice a read. Chain r24k. **Re-test:** one locate a read.

## Symptoms
- `domain/command_kinds.py:323`: `DELETE_CAMPAIGN` (archive and rename alike) carries no `on_inner`, so an inner campaign's `deep.filable` lists acts that name a top-level campaign. Suspected root: `on_inner` is asked of cycle payloads alone.
- `webapp/components/searchpoint/LeaderRoster.tsx:53`: a pin another evaluator grades reads "not read" with no reason in the roster. Suspected root: the evidence answer's `unread` line is not drawn there.
- `scripts/build_ts_types.py::_SERVED_TYPES`: most names are read by no webapp test, and each adds its sample to the generated file.

## Judge hunks (address keys only)
- `scripts/offline_run.py`: link 1, `DatasetCellsParams`, `CycleDashboardParams`, `asked`, the resumed tail's `at`; link 2, each cycle payload it builds, `_paused`, the `addressed` dict.
- `scripts/offline_world.py::served_reads`: link 1, the `cycle` triple is one `address`.
- `tests/journeys/served_leg.py`: link 1, two `CycleDashboardParams` and one `model_copy`.
- Re-pointed only: `tests/world.py` and twelve `tests/edges` files.

## Served parts added
| field | owner | reader |
|---|---|---|
| `ActiveSessionResponse.address` (was `hop`) | `cycle_addressing.py` | `useActivePointer` |
| `CycleFrame.address` | `cycle_reads.py` | `useCycleEvents` |
| `SubjectCycle.address` | `evidence/subjects.py` | `SearchpointDocument` |
| `HierarchyCycle.owner`, `CampaignFacts.root_cycle_id` | `domain/hierarchy.py` | `workspace.tsx`, `groupByRoot` |
| `CycleEntryFacts.subject`, `CandidateFacts.subject` | `domain/hierarchy.py` | `reads.ts::servedSubject`, `useConnector` |
| `StartedCampaign.delete` | `domain/hierarchy.py` | `CampaignMenu` |

## CHANGELOG lines
- Every cycle route and every cycle command's body takes `address`, the cycle's hierarchy address; `campaign_id`, `cycle_id` and `?descend=` are gone.

## Keys
`SERVED_CONTRACT` per link: `6a3f2e02a4acefb4` → `8a0a3594cdb64a3b` → `7df6e3e7a18aba7c` → `7161cb91d80a4d0d` → `83fca7d10c2c2a55` → `a2a7585a7dcbed11`. The landing key moves at link 2 alone.

## BASELINE rows moved
`package_lines` 114676 → 114655 (114640 at link 2, 114651 at link 3, 114655 at link 4); `test_lines` 17540 → 17524.

## Shared defs touched
`application/maintenance/steps.py::STEPS` (one step at its tail); `landing_key.json`; `_SERVED_TYPES` and the id emitter in `scripts/build_ts_types.py`; `read_params.py`'s cycle rows. Counts left there: `route=` 40, `Validated(` 6, `framing="hashed"` 2, and `terminal_only=` 11 in `cli/main.py`. The brief's `RESOURCE_PREFIX` count matches nothing at the base.
