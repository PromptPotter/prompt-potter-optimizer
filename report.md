# r24l: a read's answer says what it folded; the browser names no store

**Done: three links on `arc/r24l`.** Base `7c21f7bf1` (r24i's tip; it already holds r24k whole, so no cherry-pick was needed).
origin/main: Fri Dec 18 12:00:05 2026 +0100.

| Link | Commit | `promptpotter/` | tests | webapp (hand-written) | `package_lines` | `SERVED_CONTRACT` |
|---|---|---|---|---|---|---|
| 1 an answer says what it folded | `643d60d31` | +251/-138 | +3/-3 | 0 | 114792 → 114905 | `a62475b4b7fc3aa6` (base `fad1fd2e180e8fd3`) |
| 2 the browser compares, names nothing | `b278e9db1` | +2/-5 | 0 | +144/-201 | 114902 | unmoved |
| 3 a started launch says its address | `993662b8e` | +9/-2 | 0 | +10/-15 | 114909 | `fd973f52aed6116d` |

`test_lines` 17524 → 17524, `test_facts` 239 → 239; no fact added. LEAN: the package grew by 117 lines (guards 3 and 4 were
false, so 27 `hashed` rows gained their logs); the browser shrank by 62.

**Gate** `--against 7c21f7bf1` at the tip: 33 checks, one red, the allowed
`test_a_waiting_send_names_holds_that_were_open`. **Every leg UNMOVED.** `--digests` equal at base and tip; behaviour keys
equal the five of wave-6. Landing key `9a4e58f35a06b620` at base and every link. No step, no record. **No banked L4 seat is
voided.** No paid call.

**Proof.** (i), (v): appendix A. (ii) Two leg homes, every write of the list: no read whose body moved is left out, and an
inner append re-asks seven fewer reads. (iii) Both race writes land ahead of the answer. (iv) Every name is framed, the
exhibit's inner store too. Link 2: the three test files pass unedited; every line of the throwaway as briefed. Link 3: 165
launched jobs in 102 leg homes, all served at the listing's address (no leg files `start-checkin`; the `example` home was
not read).

**Decided in-run**
- **A stop-if of link 1 fired and was fixed at its root:** an L4 outer's `cycle-dashboard` and `evidence` carry inner runs'
  spend but named no inner tree. At base their ETag answered a stale 304. `hierarchy_listing.py::spend_logs` names them.
- A folded subject the feed has not found yet is said at `n=0`, behind its first frame.
- `stoodOnAll` is null where two parts were served by different processes.
- `archive-datasets` names its store, not the account: its store's stamps hold the cells.

**Process:** two scratch scripts made most of link 1's source edits before I learned the repo's rule for Edit; the rest went
through Edit.

**CHANGELOG:** a page re-asks only what a write moved; a launch's reading names the address of the cycle it started.

---

## Rows closed
- **The browser says what each read stands on** (link 2). Its own re-test prints 4, not nothing: those lines are a pin's
  evidence subject. Guard 5: 27 → nothing.
- **The account feed never re-asks an exhibit's reads when the host's store moves** (link 1). Re-test, in process: an append
  to the host's exhibit frames `store:exhibit`, one to its inner run frames that run's store, and the follower's reads
  name both. Not looked at in a browser.
- **A read row names no log it folds** (link 1): the import refuses a once-answering row that names none.
- **A launch's filed `hop` is joined by the browser** (link 3): this row is not in the ledger at this base; strike it where
  it stands.

## For the lander
- Re-tag "The evidence subject is a second served spelling of a cycle" to r24m.
- Regenerate the generated files, re-measure `package_lines`.
- By eye, not done here: Account's spend moves, a Start's page moves onto its campaign, an inner run's page moves.

## Rows to file
None.

## Symptoms
- `webapp/components/shell/remote/useRemoteModel.ts:72`: joins a held cell's hop into an address (`hopAddress`). Root: the
  held cell is served by hop, not address.
- `webapp/lib/read-cache.ts::behind`: a mounted read refused for good before it ever answered is re-asked at every frame, as
  Decided 5 says, so on a live run about every feed tick, each filing an incident. The same holds for `pinnedRead` with a
  pin that stays refused. Root: a refusal says no versions.
- `application/hierarchy_listing.py::spend_logs`: walks each cycle's inner tree on every dashboard ask (28.8 → 36.8 ms) and
  evidence ask (32.2 → 47.5 ms) on the nested leg.

## Shared defs touched
`hierarchy_listing.py::{FoldedLogs, store_logs (was store_roots), store_subject, spend_logs, definition_logs, account_version,
machine_version}`, `cycle_reads.py::{_Owned.stores_found, _Owned.counted, feed_versions, versions_said, feed_moves_said}`,
`read_params.py::{ReadParams.folds, enveloped, _stood, answered}`. h1d links 3 and 4 rewrite several of these: base them here.

## Probes, base → tip
`feed_versions_said`: gone. `startswith\(named\)`: 8 → 1, the one left being `connectors/dbllmbench.py:361`, no part of the
feed. `X-Feed-Subject|FEED_SUBJECT_HEADER`: nothing. `jget`, `jpost`: 2 → nothing. `hopAddress` in `ingest-flow.tsx`: 2 →
nothing. `launches` in `useLaunch.ts`: 3 → 2.

## A. Census (b): what each read names, and one ask's time (ms), nested leg
S the outer store, I the inner store under it, A account, M machine. Base is what the browser asked for.

| Read | Base | Tip | ms base → tip | Why it differs |
|---|---|---|---|---|
| active-session, activity, origins, hierarchy | S I A | S A | 11.6→11.4, 12.8→15.3, 33.8→36.9, 53.5→54.6 | fold no inner tree |
| hierarchy-subtree, cycle-dashboard | S I A | S I A | 93.8→101.6, 28.8→36.8 | |
| quota-status, coupon, dataset-cells | S I | S | 8.0→10.6, 7.6→10.3, 17.7→19.8 | fold no inner tree |
| cycle-round | S I | S A | 22.5→20.5 | its row folds the account's log |
| evidence, hierarchy-steps | S I | S I | 32.2→47.5, 25.1→24.6 | |
| me, bulletins, user-settings, api-tokens | A | A | 7.7→8.6, 5.9→9.6, 7.6→9.2, 6.3→8.3 | |
| datasets, campaign-pipeline, library, config-map | A | A | 37.0→31.7, 20.9→27.1, 4.1→8.9, 22.7→29.0 | |
| archive-datasets | A | S | 5.9→8.7 | its store holds the archive |
| backend-health, machine-status | M | M | 4.7→7.0, 4.7→5.6 | |
| cycle-files, cycle-round-audit | none | S A | 4.3→6.4, 9.7→8.8 | `final`: still read once |
| campaign-storage, workspace-storage | none | S | 25.4→29.6, 27.9→24.6 | `final`: still read once |
| optimizers, backends | none | `{}` | 8.7→13.8, 5.5→6.4 | install files |
| an inner cycle-dashboard | S I A | I A | 30.5→29.7 | its own store |
| an inner hierarchy-subtree | S I A | S I A | 50.2→52.2 | |
| an inner hierarchy-steps | S I | I | 16.6→16.0 | its own store |
| hierarchy inside a cycle | S I A | I A | 432.8→465.0 | its own store |

Not measured there: `command` (A M, and its store once a job holds a cycle), `draft`, `draft-start-preview`,
`dataset-pipeline` (A), `answer` (S), `cycle-file`, `cycle-fork-preview`. The last two and `answer` are `final`.

**(a)** `FoldedLogs` is built in `hierarchy_listing.py` (the store, spend, definition, entry, account and machine defs),
`cycle_reads.py` (a family's cycles), `read_params.py` (`command`, a subtree's family, the dashboard, the followed
session, install), `evidence/read.py`, `views/measurement_log.py`. **(c)** Rows outside the envelope: streams and files
alone. **(d)** `launches` and `hop` are read by `useLaunch.ts` (its ack's count alone, now), `host_surface.py` and the
terminal's `launch.py`. The launching kinds are `start-run`, `fork-cycle` (an inner run refuses both), `mint-campaign`,
`head-to-head`, `start-checkin` (no cycle hop addresses them): none acts on an inner run.
