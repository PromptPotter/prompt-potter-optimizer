# sr1: a seat reads its own run, and a wait names its hold

Base `9ad6245bf`, tip `arc/sr1` = `967dbc43d`; `origin/main` last commit Fri Dec 18 12:00:05 2026 +0100. All five links landed; 9 R16 rows closed, 1 stands (the Harbor hold, a paid re-test).

**Read first**
1. **`equals-main` is the one red check, and every move is named below.** No optimizer decision moves on `capped-unmeasured`; its four requests quote the larger spend.
2. **The treatment digests move, only through `e9cbf87`**: the committed `behaviour_keys.json` was stale at base. Drop that commit if you regenerate at the landing; then `offline-run` and `served-values` are red, as at base.
3. **One commit is outside the brief**, `6709ec4`: a crash I met in link 4's probe, present at base.
4. **The package grows by 35 lines** (107728 to 107763). Link 4 pays for it: a record (`SendAdmitted`) and the reader of `waits_on`.

| commit | link | `promptpotter/` | tests |
|---|---|---|---|
| `e5cf595` | 1 seat named by its path | +10/-5 | 0 |
| `6508119` | 2 saturation verify, own walks | +6/-9 | 0 |
| `c99ded9` | 3 a row graded by its own ask | +27/-16 | +1/-2 |
| `8205458` | 4 a wait names its hold | +114/-100 | 0 |
| `6709ec4` | beside 4: asks behind an ended walk | +2/-0 | 0 |
| `e9cbf87` | regenerated keys and served values | +5/-5 | 0 |
| `967dbc4` | 5 one count, the cap's | +42/-36 | 0 |

`test_lines` 16641 to 16640, `test_facts` 225 to 225, `p_unread_fields` 1 to 0. Whole diff +234/-246. Facts added: none. Holdout paths: no hunk.

**Re-tests** (hand probes; no paid call)

| link | base | tip |
|---|---|---|
| 1 `pin` at 2, then 3 inner rounds, one home | round 1 opens on 3, 3, 3 lines | 1, 2, 3, as on a fresh home; bills 186 and replays 414 equal |
| 2 saturating seats, used home | 179 bills | 185, reading as a fresh home's; a fresh home buys 605 on both |
| 3 a buyer steered so 414 answers grade weaker | opens on 0, 0, 0; 20 folds | 1, 2, 3; 35 folds, equal to a fresh home |
| 4 stall branch, whole offline run | 0 entries | deleted |
| 4 cap forced under graders, 4 caps | the wait matched by no hold | matched 1 of 1; same stop and row count |
| 4 two refused asks | 2 "never retrieved" lines | 0 |
| 4b two walks ended on errors, later cells back | `crashed`, "scoring phase stalled" | ends on its rounds budget |
| 5 share beside the book, `capped-unmeasured`'s setup | "at least" $0.136 against $2.508 | $2.508, both |
| 5 bench reserve, same run | $0.0092 | $0.2142 |

In link 1 to 3's probes the seats equal a fresh home's in every field but `passes_graded[0].reserve_tokens` (filed below).

**Gate** `--py --web --against 9ad6245bf`: 32 checks, 1 red, `equals-main`. The wave's known red, `a_waiting_send_names_holds_that_were_open`, is in `journeys`, which is green here: `potter/capped-graded` files one `SendWaiting`, at base too.

**What moved** (split by also comparing the tip with links 2 and 3)

| leg | moved | link |
|---|---|---|
| all eight L4 legs | `export.json`: `ruler.own.campaign` carries the outer's path | 1 |
| `potter/l4-pin`, `potter/l4-authored` | also `backend_cells`, and the tokens, spend and unreplayed launches read off them: a seat's verify picks other rows; no other decision field | 2, by elimination |
| `potter/capped-graded` | `served.json`: the wait has its row in the feed | 4 |
| `potter/capped-unmeasured` | `passes_graded` (the reserve); 4 of 4 requests, in the "spend $x" they quote | 5 |
| `potter/arms-unread/arm-potter` | `passes_graded`: reserve $0 to $0.1157 | 5 |

Every other leg is unmoved. On `capped-unmeasured` the larger figure is the honest one: a bench part nobody priced used to be set aside at nothing.

**Digests:** estimator unmoved (`00484e8f5b619349`). Treatments: capo `169b5079` to `d81a038f`, capo-pobb `322b22aa` to `9865efce`, gepa `50697ba7` to `85efc2bd`, levi `1762d802` to `e2fce6bc`, potter `dda4b8b0` to `e6e1fea6`. Behaviour keys at the tip equal base's own, regenerated there.
**Wipes:** the landing key moves at link 4 (`SendWaiting` reshaped, `SendAdmitted` new): run data written before it needs a reset.

**Decided in-run**
- Link 2: a row the run bought and no walk took counts as unmeasured, and replays unpaid.
- Link 3: the rule follows the memory scope, so a head-to-head's arms also grade by their own ask. The Optimize decision stands.
- Link 5: an unpriced call is counted where its bill is filed. A deleted cycle's now counts in its campaign's share.
- Correction: `8205458`'s body says "the readout" states what a wait waits on. It is the served feed; `readout.log` has no such line.

## Rows closed
"A seat's own ruler lines are its id's, not its run's" · "The loop's saturation verify picks rows off the whole archive" · "A replayed answer's grade is its buyer's" · "A wait closes on a sibling's answer, never knowingly its own" · "`_ScoringPhase.wait`'s stall branch is entered by no leg" · "One word, `waiting`, names two concepts" · "A refused ask's exception is never retrieved" · "A campaign's share leaves out holds the cap counts" · "A bench set-aside does not say what it left out"

## Rows to file
- **A bench set-aside leaves out what its pass replayed** (sr1, 12-23), R16: `bench/line.py::bench_origin` sizes the reserve for the end's passes off the origin's. A replay sends no tokens, so `reserve_tokens` is smaller where the origin's bench replays, and an unread replay adds nothing to `reserve_usd`; the end's passes are bought all the same. Root: the reserve is the price of the cells the end will send, never what the origin's pass paid. **Re-test:** one definition on a used and a fresh home files one reserve.
- **No leg proves a wait's close** (sr1, 12-23), R16, a holdout change: `served_leg.py::a_waiting_send_names_holds_that_were_open` gains "each `SendAdmitted` names a filed wait, and the hold taken carries that id". Proven by hand here. **Re-test:** green on `potter/capped-graded`.
- **No leg ends a graded walk with rows back behind it** (sr1, 12-23), R16, a holdout change: the crash `6709ec4` fixes needs two graded walks ended on errors while a later walk's cells are all back. **Re-test:** such a leg crashes at `8205458` and ends on its rounds at `6709ec4`.

## Symptoms
None.
