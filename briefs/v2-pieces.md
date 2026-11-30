# The implicit backbone, v2: three Fables merged with the operator's optimizer point (2026-11-30)

**Sources:**
- `section0-critique.md`, which tried to break the six;
- `section0-topdown.md`, an independent design;
- `section0-history.md`, which measures 172 real feat and fix commits;
- `SPINE.md`, the mechanism.

v1's six pieces were nouns, not boundaries. Its "known for sure" properties were false today:
`type_cycles` 7, `deferred_imports` 6, 56 import edges running against its order. And it lacked Host.

## 1. What history says: the cut is not the lever, the recipe is

- No cut of the package keeps more than **~49%** of real changes inside one piece. Measured shares:
  - v1's six: 36%;
  - today's layers: 39%;
  - the best search over 6, 7 or 8 pieces: 48.8%;
  - a cut fitted on the older half scores 28–33% on the newer half.
- **The hubs break every cut:** `domain` (94/172 commits), `store` (58), `jobs` (46) and `commands` (30); 83–100% of
  each one's commits span pieces.
- **The kinds of change that scatter**, with the median number of pieces each touches:

  | Kind of change | Pieces | The one owner that contains it |
  |---|---|---|
  | an account or host fact | 4 | one write door per fact |
  | a new served word, field or refusal | 3.5 | one served contract |
  | where a fact is filed | 3 | one write door per fact |
  | a run knob | 3 | a knob declared once, served generically |
  | a money rule | 2 | one book |

**The reading:** that list of owners is the spine's recipe (`SPINE.md`): an event type, a fold clause, a command
handler and a view field. A change becomes local when each **kind** of change has one recipe. Drawing the boxes
differently does not do it.

## 2. The pieces: seven, data-first

| Piece | Owns | Measured |
|---|---|---|
| **Host** | the box: data root and survivors, landing and migrations, admission and capacity, the process boundary, OS locks, bulletins, health | 6,024 lines with no home today; both Fables found it independently |
| **Accounts** | who asks, what they may do, what they own (the workspace and its datasets), verified once at the edge | `Stores` is one bag handed to 68 application files |
| **Money** | one book: priced, then held, then charged, then released; balance, ceiling and quota are folds | ~14 files and 5,500 lines today; `holds.py` (981 lines) moves job stages itself; 29 of Money's 32 commits also touch Runs |
| **Pipelines** | anything with tunables, as one shape: a user's target pipeline AND every optimizer (`pipeline.yaml`), reached through one connector contract; nodes come from one library | see § 3 |
| **Runs** | the bench: one loop walks an optimizer pipeline over a target pipeline and scores through the one gateway; L4 is a run whose target is an optimizer | 42,240 lines today, 37%: the remainder bucket until § 3 and Host take their part |
| **Records** | the content-keyed archive and the logs; everything material is on disk | |
| **Control** | the catalogue of commands and reads, the served contract; the five doors own nothing and only word it | the read side, 14,870 lines, and commands, 2,516, have no home today |

## 3. The optimizer contract's big fix (operator, 2026-11-30)

**"Not special: the same unified shape as the pipeline being optimized, mapped onto the central L1 loop; a missing
feature is a generalized, reusable, PR-able node."**

- **Today.** Every optimizer already has a `pipeline.yaml`, but behind it sits per-optimizer Python:
  - `capo/members.py` 700, `levi/members.py` 676, `gepa/members.py` 481;
  - `potter/` about 7,000 (dispatch, injections, escalation, election, race, pobb).
  - The shared library is `variation/` 215 and `pools/` 171.
- **The same concepts recur under different names:**
  - a race or gate: capo `PairedTRace`, gepa `MinibatchGate` / `_GateRace`, potter `race.py` / `pobb.py`;
  - an archive or selector: levi `MapElites` / `EliteArchive`, gepa `ParetoSet`, capo `PopulationKept`;
  - a proposer prompt: capo `mutation_prompt`, gepa `reflection_prompt`, levi `refine_prompt`, potter
    `l1_generate`.
- **The end:** each of these becomes one generic node kind on the round's PROPOSE / MEASURE / SELECT / ADAPT
  (`domain/round.py::Round`). CAPO, GEPA, LEVI and potter become yaml alone. A third party ships yaml, plus a node
  sent as a PR when a kind is missing. The "Optimizers" piece the Fables proposed dissolves into Pipelines.

## 4. Forks for the operator

1. **Layers or vertical packages.** §0 § Layering forbids vertical packages. History shows that no cut beats ~49%,
   so moving directories buys little.
   - **Recommendation:** keep the layers. A piece is a list of ladder entries the gate prints, and the recipe does
     the localizing.
2. **The optimizer fix's scope:** all four optimizers as yaml over one node library (the root), or potter first
   with the third-party optimizers following.
   - **Recommendation:** the root. Start by building the generic race/gate node, since it appears in three
     optimizers.
3. **The datasets' home:** under Accounts (the workspace) or under Pipelines (with the system they test).
   - **Recommendation:** Accounts. A dataset's identity is its content, and the tenant owns it.
4. **The order:** Money and Host first (the most churned, and no home), or the optimizer fix first (the most code
   per concept).
