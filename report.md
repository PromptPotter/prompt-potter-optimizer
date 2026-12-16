# h16d report

(1) done · (2) done · (3) done · (4) done · (5) done (every existing leg UNMOVED, digests equal; `equals-main` red only on the new leg's `no base`, see Proof) · (6) on `arc/h16d`: D5's, the reply's, the cell's.

**Base** `9aabada727d2` (`origin/scn/r16c`); `ea9473a9c` is its ancestor; `origin/main` last commit Sat Dec 12 01:54:04 2026 +0100. Wait-ons all held (4 defs, `CAPPED_ROOM` 4, both h16c patches apply). Not landed: both greps print nothing. **arc/h16d** = `f9a4fe5c0` (links 1-3; `wip/h16d` also holds the folded `wip:` commit).

## Per link
| link | commit | scripts+tests | test_lines | test_facts | probe |
|---|---|---|---|---|---|
| 1 (GREEN) | `04e53393e` | +11 / −11 | 17670 → 17670 | 233 → 233 | `floor=False` 1 → 0 |
| 2 (RED, D5) | `2b7a293f4` | +101 / −9 | 17670 → 17716 | 233 → 234 | `ARMS_UNREAD` 0 → 8 |
| 3 (RED, D6) | `f9a4fe5c0` | +133 / −2 | 17716 → 17779 | 234 → 236 | `DROPPED_REPLAYED` 0 → 9 |

Nothing under `promptpotter/`, `webapp/`, `examples/`, `docs/`, `CHANGELOG.md` changed. **BASELINE raises** (`scripts/complexity_ledger.py`): `test_lines` 17670 → 17779, `test_facts` 233 → 236: the three admitted `_held` facts and their rules (Money: a Compare ceiling counting an unknown price as nothing; a replay priced as if every send behind it were read). Walls: `potter/arms-unread` 3.3 s, `capo/dropped-replayed` 4.1 s.

**Link 1 first step:** journeys at base with the edit read exactly the two designed reds. Exercised with link 2's patch uncommitted: green on `arms-unread`; `cycle_ec08814be67d` filed `0.00036`, row `≥$0.000360`.

**Link 2 trial** (link 1 applied): leg exit 0, every other rule green; red line verbatim: `justlogic.d234__… stopped [spend_budget], its ceiling $0.009642 counting $0.020184, under its 11 priced replays' $0.0 and its 13 unread replays' bounds $0.250692`. Placement: the `run_child_leg` branch moved to the end of its site; `unread_ceiling` given float locals (mypy `no-any-return`).

**Link 3 trial** (capo, the builder by hand): exit 0; second campaign sent no optimizer call; its `replay_metered`: `optimizer` 1 `rate_priced` + 4 `reported`, `backend` 119 `reported`, `bench` 20 `reported`; first campaign's book: one `release` on an `optimizer` hold (`capo_init`), one on a `backend` hold (`backend_cell`), no bill on either, beside the cycle's and set-aside's. Red lines verbatim: `read 0 optimizer replays unread of 1 dropped: {'rate_priced': 1, 'reported': 4}`; `read 0 backend replays unread of 1 dropped: {'reported': 119}`. Every other rule green on the leg. The builder checks "the dropped cell's row holds one billed step" as every banked cell row holding exactly one (`step_tokens`): the fault fires before the backend reads the body, so it names no cell.

## Proof
`python scripts/gate.py --py --web --against 9aabada72` at the tip: 32 checks, 2 red. `journeys`: exactly the 2 base reds + the 3 designed. `equals-main`: 89 legs `UNMOVED; derived UNMOVED`, `capo/dropped-replayed: no base` (the gate fails any `no base`, `offline_legs.py:99`). `potter/arms-unread` is not listed (see Symptoms). `--digests` equal both sides. No paid call, no key move, no wipe.

## Lander's lines (verbatim)
**offline-run.md**, after the `potter/forked-drifted/` row:
| `potter/arms-unread/` | a head-to-head of potter then CAPO whose cells report a cost that is no measurement from a host no listing names (`scripts/offline_world.py::FakeBackend`'s `unlisted_host`): the first arm asked alone, the second apart under a ceiling half a cell's hold past what its replays priced (`scripts/offline_run.py::unread_ceiling`): fails unless the second stops `spend_budget` counting each unread replay at the first arm's hold of its kind (`tests/journeys/served_leg.py::an_unread_replay_meters_at_its_bound`); the one leg whose row serves a floor (`row_spend_is_its_own_filed_bill`) |

After the `replicated/` row:
| `dropped-replayed/` | the first optimizer's one round, its first optimizer send dropped before the reply was read (`scripts/offline_run.py::dropped_once`) and its first cell POST dropped once (`FakeBackend.faults["/matches"]`), each sent again, then a second campaign replaying what the first bought (`scripts/offline_run.py::run_dropped_replayed`, which refuses a world whose drops are not the book's one `release` per kind): fails unless the second's replays of each kind read `unread` once per dropped send and at least one priced (`tests/journeys/served_leg.py::a_replay_of_a_dropped_send_reads_unread`, `a_replay_of_a_dropped_cell_reads_unread`) |

**Ledger (R16), answering h16c's rows:**
- **A cycle row serving a floor fails `row_spend_is_its_own_filed_bill`**: closed by h16d link 1 (delete the row).
- **D5's Compare-ceiling judge is unbuilt**: closed by h16d link 2 (frozen for `scn/r16d`; red until r16c's D5 link).

**Ledger (§ Symptoms 3):** **A parent whose cells a warm ruler does not carry has no θ, and nothing says so.** A second potter campaign on one dataset (h16d's builder on potter, at `9aabada72`): `panels.py::detectable_rows` answers `None` on its first condition, no parent θ (first campaign: θ −0.288, information 3.43, admission 0.85, no ruler; second: θ `None`, admission 0.85, a δ ruler of 20 cells carrying 0 of the round's 14 rows), so `DETECTABLE MOVE` and the θ caveat drop with no `ThetaCaveat` naming why (`UNMEASURED_DELTA` words the partial case only). Root: the lander names one or says none is planned.

**Symptom lines:**
- `tests/journeys/served_leg.py::round_bills_as_filed` and `row_spend_is_its_own_filed_bill` each spell "a send that sent tokens and whose bill reads `unread`": the fold is r30h link 3's.
- A dropped send closes as a `release` with no bill line (`Admission.close`), so no rule reads its cost or a floor for it: roadmap § "honest — every bill reconciled with the provider's", not R16β.

**CHANGELOG:** none.

## Not in this chain
D6's older-data halves and D5's "no bound, no count" refusal (no leg; r16c's); a row whose step holds `unreported_attempts` replays priced at base too, no door reports one (an `h16e` only if r16c asks); potter's reply half (§ Symptoms 3).

## Symptoms (elsewhere)
- `scripts/gatehouse/offline_legs.py:131` (`_traces`) globs one level, so `potter/arms-unread/arm-*/trace.json` (and any head-to-head leg's arms) never meets `equals-main`: lander's check 3 will not see `potter/arms-unread no base`. Suspected root: a leg's traces are not listed by the leg that filed them.
- `scripts/gatehouse/offline_legs.py:99` fails `equals-main` on any `no base`, so every holdout adding a leg reads it red at its own tip: suspected root, a new leg is not told apart from a vanished one.
- Smells fixed in my files: `offline_run.py::unread_ceiling` returned `Any` (mypy).
