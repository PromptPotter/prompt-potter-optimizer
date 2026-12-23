# What would make a later format change cheap
Read at 58541eb64. Nothing here asks for migration code. **V** = read or counted in the code; **I** = my inference.

## Answer
- The spine (logs, folds, commands) is not what made the conversions long. The content of the records did: they hold computed values, the same setting in several files, and code words where the value itself belonged (I, from the tags below).
- **One change pays for itself today (B), one is a cleanup found on the way (A), one is a requirement on the deletion already decided (C).** A and B make no future conversion cheaper; C does.
- The three costliest causes (computed values filed, code words in data, one fact in several files: 2,303 of 3,705 lines) get **no proposal here**: on my judgment, unmeasured, no fix for them removes more lines than it adds today. But records refuse unknown fields (`StrictModel`), so once data is kept, dropping a stored field is itself a conversion. Decide § 5's first list **before the first data you keep**.

## 1. The twenty costliest steps
Method (V): an AST walk of `steps.py` gives each step the definitions only it reaches (**own**); the ranking adds a share of the helpers several steps use. The twenty own 3,705 lines; with shared helpers, 4,374 of 7,546. The list has 108 steps, **74 translating and 34 empty**, not 79 and 29: five carry `translate=None` as a keyword.

"Why" marks: **D** a computed value was filed · **N** a code word stood in the data · **C** one fact in several files · **F** a fact was not filed when it happened · **K** an address hashed more than what was measured · **P** a location was an identity · **M** a full copy of a shipped manifest · **U** the meaning itself changed. The marks are mine, one per helper, so the split is a reading (I) over measured line counts (V). A step's driver code (378 lines in all) follows that step's main cause.

| # | Own | What changed | Why the conversion was long |
|---|---|---|---|
| 95 b1b | 744 | scorer, five settings and lock became one map of named texts | D 549: ids, bounds, units and levels re-derived by a second frozen compiler · C 129: the config sits in campaign, mint, command, draft, account file · U 66: old criteria reworded |
| 99 b2 | 660 | a judge became a part that sends | N 325: data named a judge, so its rubric text had to be frozen here · K 219: every address hashed the judge · U 68 · C 48 |
| 98 e1 | 350 | what an optimizer elects on is a text | N 172: column words and knob paths · M 79 · U 69 · F 30 |
| 61 r02b | 238 | an inner campaign moved to its asker's tree | P 238: paths written into the box log, money book and command log |
| 105 e2 | 199 | crown and race stops are texts | N 102 · F 39: the crowning confidence was not filed · M 37 · U 21 |
| 17 money | 163 | bills moved to one book | C 163: two owners of a price, merged by time |
| 71 r16e2 | 147 | an export counts parts at no price | D 147: a derived file's total re-summed from ledgers and book |
| 52 r05 | 145 | a fork files its ask | F 145: only the resolved start was filed, so the ask was rebuilt or the fork dropped |
| 77 r14c | 122 | an empty level says why | D 122: a stored reading re-derived from raw lines |
| 72 r16e2 | 108 | an outer row holds its inner run's bill | D 108: a copied sum taken apart again |
| 94 b1a | 108 | the closing read states its fold | D 108 |
| 42 window-c | 97 | a close files its bar | N 43 · F 29 · M 14 · C 11 |
| 49 r17 | 96 | a kept refusal drops its status | C 96: the status was filed beside the code that gives it |
| 106 w97 | 96 | an on/off switch became a count | N 96: one setting, found in manifests, configs, launches and commands |
| 59 r21 | 91 | node params are one map | U 59 · F 24 · D 8 |
| 28 s2a | 87 | a send names its arm; the scorer owns the reply form | C 76 · F 11 |
| 69 r10c | 76 | a reply names its kind | F 76: the kind had to be guessed from the reply's shape |
| 43 key-2 | 69 | a manifest row names its member | M 56 · F 13 |
| 100 lv1 | 69 | levers are declared in the manifest | M 69 |
| 78 r16c | 40 | an unread replay needs a bound | F 40: the bound was never filed, so campaigns go (shared helpers make it costly) |

## 2. What each property would have removed
Lines are own lines, so they do not overlap. "Main" is the number of steps where that cause is the largest.

| Property | Main | Touches | Lines |
|---|---|---|---|
| File raw facts, compute the rest | 5 | 6 | 1,042 |
| Hold the value or a stable id, never a code word | 5 | 5 | 738 |
| One owner file per fact | 3 | 6 | 523 |
| File the ask and its reasons when they happen | 3 | 9 | 407 |
| Refer by id, never by path | 1 | 1 | 238 |
| An address hashes only what was measured | 0 | 1 | 219 |
| Store a manifest edit as a difference | 2 | 5 | 255 |
| **No design avoids it: the meaning moved** (I) | 1 | 5 | **283** |

- Most of it was avoidable in principle, far less in practice (I): "file raw facts early" (407) needs you to know the later question, and a reading a decision was made on is itself a fact, so it must stay filed.
- **Unavoidable cores:** the reworded criteria (95), judge to part (99), the gate and election decisions (98, 105), the params map (59).
- **Version on the record: 0 lines.** `export.json` carried a version and still cost 147. It says that a file is old, never how to read it.
- **Adding fields only: the strongest cheap case.** Of the 34 empty steps, 6 redefined the key itself (16, 45, 57, 64, 81, 92), 3 had their data wiped (30, 31, 35), and 25 say that no filed shape needed work (V, from their labels). An added field is honest only as "null = unknown"; a default would invent a measurement.
- **Settings as given: mixed.** It would have saved most of step 52. But step 99 shows the opposite: storing the judge's name instead of its text cost 196 lines. Store the ask, with content by value.
- **Export and re-import: 0 lines.** The import would hold the same translation.

## 3. Where today's code stands
Holds (V): bills live in the account's book alone · an answer names no grader since b2 · a rubric is a text of the map · a fork files its ask · a part's id is a hash of its text and function revisions (`domain/evaluator.py::closure_said`) · `index.json`, `dashboard.json` and the round files are written out and never parsed by the landing (`layout.py`, shape `FOR_A_PERSON`). Steps still carried `index.json` though nothing in the engine reads it.

Breaks (V), though R13 (a fact is filed once, state is its fold) and R19 (an identity names what was measured) state these properties and read DONE:
- `records/passes.py::FoldBasisRecord` files the compiled facts of every part and the whole chain on each ledger.
- `records/rounds.py::RoundClosedRecord.folds` files levels that its own cells give.
- `export.json` is derived, yet the engine parses it back (`campaign_store.py::read_export`), so an old one refuses the landing.
- `run_wiring.py::RunWiringRecord` holds `default_laid` and `manifest_laid`, every resolved setting by its dotted code path.
- The command log keeps a verify's and a held-out's whole answer, which the ledger also holds.

**Is the landing key too coarse? Yes (V).** It is one hash over 83 file kinds, 42 commands, 30 members, 3 tables, 3 panels and 1 report. Any move in one changes it, an added field with a default included. Then `migration.py::steps_from` refuses the whole root when no step leaves the old key, and `update.sh` waits for every run holding spend. About one move in three (34 of 108) had nothing to convert. Beneath it is a second coarse rule: one run file that does not load refuses the root for every account (`landing.py::Landing.refused`). `backbone-v2.md` says nothing about either.

## 4. Proposals
**A. Delete `docs/specs/data-root.generated.json`** (a cleanup, not a change to the spine).
- Today: 10,829 generated lines that repeat the models' schemas, rewritten in 118 commits (+17,115 / −6,286), built by `build_specs.py::data_root`. `landing_key.json` already holds one digest per kind and is what the deploy reads.
- Instead: the release checklist diffs `landing_key.json`; the changed model is in the code diff.
- Out: the file, `data_root`, `_DATA_ROOT_DESCRIPTION`, `kind_tables`' `rowless` half: about 25 lines of code. In: about 5, re-pointed docs and R18's probe.
- Quality at risk: seeing how a survivor's shape moved at a release. Kept in part: the digest names the kind, the code diff shows the model.
- Keys: none. Nothing sent or decided changes.

**B. Remove the "filed before …" branches.**
- Today: fields that are null only because an older release filed none, with code and words for that case. **B1, money and drift:** `spend_rollup.py::arm_unknown`, `dashboard_rows.py::ARM_SPLIT_UNKNOWN` and `RoundRemainder.unknown`, `records/money.py::RootFiling` (null role and arm) and `BankedSpend.unpriced_parts`, `SpendBucket.unpriced_parts`, `run_wiring.py::DefaultsDrift` (null `bench`, `manifest`). **B2, proposals:** `arms.py::joined_items` and `Proposal.built_from`.
- Instead: each is required. With no old data, no live writer leaves them null (I: writers read, not run; `SpendBook.root_filing` still has a branch for no host, which `open_cycle.py` closes as a nested run opens).
- Out: about 60 lines by hand count. In: about 12, plus the regenerated API schema and types and one line of `CostLane.tsx`, since `RoundRemainder.unknown` is served.
- Quality at risk: hiding an unknown that a live path can still produce. Kept: each field is checked at its writer first, and `ARM_BILL_UNKNOWN`, which is a live state, stays.
- Keys: moves the landing key. Requests and decisions stay, but a behaviour key hashes the lines an optimizer ran. Every optimizer runs B2, so treat **B2 as moving every behaviour key**; B1 is unknown until `scripts/offline_run.py` says. **Land before the freeze, or after its paid results are read.**

**C. The landing asks the files, not the key** (a requirement on the deletion; its lines are the deletion's, so I claim none).
- Today a key no step leaves refuses the root. `landing.py::plan_landing` already reads every file and names each one that does not load.
- Instead: a different key means "read the root again", never "refuse". The key stays as "this code has read this root".
- Quality at risk: silently misreading. Kept: strict models, and an unreadable file is still named.
- Keys: none. If the deletion keeps the refusal, every harmless field added later blocks the box again.

No open row holds A or B. C is R18's own heading ("a landing and a deploy wait on nothing they do not read"), marked PARTLY; its one open row is about the steps and goes with them.

## 5. Only later, each with its trigger
**Before the first data that is kept** (after that each costs a conversion; key effects unverified, so assume behaviour keys move and keep them out of the freeze):
- `export.json` is built when asked and never read back. Needs R23's row that files a campaign's framing at its mint; `parse_prompt_export` stays, it is public (`stable-api.md` § 5c). Nets about zero lines.
- A round's levels are computed from its cells instead of filed on its close.
- A verify's and a held-out's kept answer names its ledger line instead of copying it.
- A setting's stored name is chosen to last, since a rename then converts.

**When the event comes:**
- An unreadable campaign is set aside and shown as unreadable while the rest opens: the first account that is not yours (roadmap § The order, 6, the hosted beta).
- A new field is null for "unknown", never a default: the same day. B removes today's cases, not the form.
- The landing stamp keeps the per-kind digests, so only moved kinds are read and waited for: a harmless deploy first waits on a live run.
- A host's edit of a shipped manifest is a difference (`ManifestSwitch` already extends one): a host first edits one.

## 6. Three future changes
"Today" is the measured cost of the closest past step. "Then" assumes C and the later list; A and B alone change none of these.

| Change | Today | Then |
|---|---|---|
| A setting is renamed | like w97: 96 own lines over four kinds of file | about the same as today: no proposal here helps. Keeping the stored name and renaming only the label costs 0 lines, but breaks the repo's rule of one word per thing |
| A score's meaning changes | like b1b, or r14c: 744 or 122 | a function's revision moves the part's id, so cells re-grade from filed answers: 0 lines, but L4 cells are keyed by that id and are bought again. The levels on closed rounds stay under the old id until they are computed (later list) |
| A cost gains a part | like r16e2: 147 + 108 | a null "unknown" field on the bill, sums re-folded: 0; an old export needs the later item |

## Strongest argument against each, and what I did not check
- **A:** the file is the only place a release shows a stored shape as data, which a future converter would want. Older tags keep their copy; later ones have none, so a converter would build both schemas from the two tags' code.
- **B:** the same nullable form returns with the first real user, so this is a small gain for a possible key move near the freeze.
- **C:** without a refusal, a file that still loads but now means something else passes unseen. Only a new field name protects against that.
- **Not checked:** I ran no gate, leg or landing; that no fix in § 5 pays today is a judgment, not a measurement; A's and B's line counts are by hand, not by a diff; the marks in § 1 come from helper texts and samples, not every line; whether B1 moves a behaviour key.
