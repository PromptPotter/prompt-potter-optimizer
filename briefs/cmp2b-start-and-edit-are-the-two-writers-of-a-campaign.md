# cmp2b: start and edit are the two writers of a campaign; a join answers with a verdict or what to run

**ROOT:** cmp2a's (a campaign is the roots filed under one name; the ledger root its report filed). This chain is
the operator's feature: **two campaigns started apart become one; a root is copied, added later, or taken out; and
the join always says what it reads or what to run.** cmp2c then dissolves the head-to-head command into the start.

**Words (binding):** **campaign**, **root**, **draw**, **start**, **edit**. Never "group", "replicate", "seat",
"member"; "join" and "duplicate" are an edit and a start, never commands. "Arm" only for a round's candidate and in
names cmp2c owns. The two commands are `mint-campaign` and `edit-campaign`. New types: `RootStart`, `CampaignAnswer`.

**Rows it dissolves** (the report files each under the root, closed):
1. **A root started apart can never be compared in place:** no act files a root's record after the mint.
2. **A copy re-types its declaration** from today's defaults; no start takes a root as its source.
3. **Roots cannot differ in their origin in one act** (`ArmRequest` holds `optimization` alone), so the origin
   screen L4 (self-optimization) needs, and the screen of two finished campaigns' elected candidates, cannot be asked.
4. **A comparison with no rows held out is refused with no way on** (`mint.py::arm_plans` raises
   `arm_bench_unsplit`; every shipped dataset but `justlogic` declares `dataset_split.bench: 0`), and a named start
   cannot say a split: `new <dataset> --set` admits `config.optimization.*` alone.
5. **The browser and REST cannot start a named campaign** (`MINT_CAMPAIGN` is closed to `Door.API`).
6. **A named start is never refused as unrunnable before its job:** `launching.py::_mint_ask` does not call
   `pipeline_resolve.py::unrunnable_refusal`, which a check-in's Start and the price read both do.
7. **A joined pair is two unrelated sidebar rows.**

**Two links [1: L, P, SC · 2: L, P, SC]; each green alone, landable alone, complete on every entry point.** Model:
Opus. Chain id `cmp2b`. Push only `wip/cmp2b` (a `wip:` commit about every 20 minutes), `arc/cmp2b`,
`out/cmp2b-report`. No paid call, no xdist, no WSL gate. **BASE:** `origin/arc/cmp2a` at your claim (it need not have
landed), or `origin/release/next` once it holds cmp2a; record the sha. The lander re-chains your steps and
regenerates the keys: a shared steps tail or generated file is no wait. Defs were read on the merged b2-on-e1 tree,
before cmp2a: **recount at your base.**

**FILE SET, by def** (any other file is a cut; `P/` is `promptpotter/`):
- **Link 1 (the start):** `P/domain/command_payloads.py` (`RootStart`, `MintCampaignPayload.{roots, into,
  dataset_split}`, `StartCheckinPayload.into`); `domain/command_kinds.py` (`MINT_CAMPAIGN`'s press);
  `domain/records/lineage.py` (`CycleStart.came_from`); `application/initialization/mint.py` (`arm_plans` →
  `root_plans`, `arm_config`, `run_spec`'s fence, the copy's plan); `application/commands/launching.py`
  (`_mint_ask`, `_mint_act`, `_arm_turn`, `mint_head_to_head`'s translation, `start_preview` → one preview for a
  draft and a named start, the candidate's lay beside `fork_lay`); `application/{embedded_run.py, path_patch.py,
  host_surface.py, head_to_head_price.py, preflight.py, read_params.py}`; `application/evidence/head_to_head.py`
  (the reading set); `application/jobs/quota.py`; `presentation/cli/commands/launch.py` (`_named_mint`);
  `shared/errors.py` (one message); `steps.py` (one tail step, nothing to translate);
  `webapp/components/shell/sidebar/CampaignMenu.tsx` (Duplicate), `webapp/lib/api/reads.ts`;
  `.claude/skills/potter-run/SKILL.md` (`--root`, `--into`, the split's spelling); `docs/concepts/l4.md`,
  `docs/decisions.md` § 0009.
- **Link 2 (the edit):** `command_payloads.py` (`SetCampaignLabelPayload` → `EditCampaignPayload`),
  `command_kinds.py` (`RENAME_CAMPAIGN` → `EDIT_CAMPAIGN`, the same press), `application/commands/campaign_acts.py`,
  `head_to_head.py` (`CampaignAnswer`, `campaign_answer`), `application/evidence/read.py` (serves it),
  `application/hierarchy_listing.py` (a row's `campaign`), `application/views/render/answers.py`,
  `presentation/cli/main.py` (the verb), `webapp/components/shell/sidebar/*` (the nesting; `CampaignMenu.tsx`),
  `webapp/components/searchpoint/HeadToHeadVerdict.tsx` (the answer's card), `steps.py` (one tail step),
  `tests/edges/test_exhibit.py` (one named re-point), `docs/operations/persistence-and-state.md`, `SKILL.md`.

## House rules
`common.md` binds you; where this brief differs, this brief wins.
1. **No new test function, no designed red.** Proof is the probes, the printed throwaways, `gate.py --changed` and
   `--web` per link, and at the tip `scripts/gate.py --against <BASE>` and `scripts/offline_run.py --digests`.
2. **No judge file** (`scripts/offline_run.py`, `scripts/offline_world.py`, `scripts/leg_store.py`,
   `scripts/gatehouse/*`, `scripts/gate.py`, `tests/journeys/*`). The one rules hunk is `test_exhibit.py`'s.
3. **The `head-to-head` command and its payloads stand** and answer as at base: from link 1 its request is turned
   into `RootStart`s at one place, and **its translation is `Compare` whatever its count of arms**.
4. **Entry-point parity is part of each link:** terminal, `/potter-run`, MCP form (`host_surface.py`, the model's
   schema), REST and the webapp (one door, `Door.API`), `embedded_run.py`, and the check-in. Print each.
5. **`Optimize`'s dump and every treatment digest stay byte-equal.** A move is a stop.
6. A link is one commit naming `cmp2b link N`; no lander file; the co-author line names your model.

**NOT LANDED:** `git grep -c "RENAME_CAMPAIGN" <BASE> -- promptpotter/domain/command_kinds.py` prints 1.

**GUARDS** (at `<BASE>`; any false: stop, build nothing, say which):

| Guard | Check | Must print |
|---|---|---|
| cmp2a is in the base | `git grep -c "^    arm: Arm$" <BASE> -- promptpotter/domain/campaign.py`; `git grep -c "def campaign_roots" <BASE> -- promptpotter/application/command_reading.py`; `git grep -c "uncontrolled_on" <BASE> -- promptpotter/application/evidence/head_to_head.py` | nothing; 1; above 0 |
| the rename's holders | `git grep -lE "RENAME_CAMPAIGN\|SetCampaignLabelPayload\|set_campaign_label" <BASE> -- promptpotter tests scripts webapp/components` | `campaign_acts.py`, `command_kinds.py`, `command_payloads.py`, `CampaignMenu.tsx`, `tests/edges/test_exhibit.py` |
| the judge asks through no planner def | `git grep -cE "arm_plans\|arm_config\|_arm_turn\|_mint_all" <BASE> -- scripts tests` | nothing |
| the browser's door is closed | `git grep -c "no_browser=_MINTS_THROUGH_CHECKIN" <BASE> -- promptpotter/domain/command_kinds.py` | 2 (`MINT_CAMPAIGN`, `HEAD_TO_HEAD`) |
| a named start skips the unrunnable check | `git grep -c "unrunnable_refusal(" <BASE> -- promptpotter/application/commands/launching.py` | 1, inside `start_preview` |
| a named start's `--set` admits knobs alone | `git grep -c 'confirms a check-in field' <BASE> -- promptpotter/presentation/cli/commands/launch.py` | 1 |
| the draft's grammar spells the split | read `domain/draft_edit.py::EditDraftPatch`: its `config` holds `dataset_split` | yes; else stop: the one grammar cannot carry it |
| the shipped split and seed | `git grep -n "dataset_split\|run_seed" <BASE> -- promptpotter/assets/datasets/defaults.yaml` | `bench: 0`; `run_seed: 0` |
| a start has no source address | `git grep -c "came_from" <BASE> -- promptpotter/domain/records/lineage.py` | nothing |
| what prices a held-out pass | read `application/bench/line.py` (the pass's reserve) and `commands/measuring.py::grade_line_bench` | name the def that bounds an ungraded pass before it runs, or "none" (decision 12) |
| the keys, recorded | `SERVED_CONTRACT`; `landing_key.json`'s `key`; the last `Step`'s to-key | as printed |

## Decided (not yours to reopen)
1. **`RootStart{label, from_: address | None, patch}`**; `MintCampaignPayload.roots: list[RootStart]`, `into: NAME |
   None`. One planner, `mint.py::root_plans` (today's `arm_plans`, re-typed); a `HeadToHeadRequest` is turned into
   `RootStart`s at `launching.py::mint_head_to_head` and nowhere else. `from_` holds the address type the payloads
   hold at BASE for a campaign or a candidate (`VerifyCandidatePayload`'s); r24g reshapes that type everywhere at
   once. **A patch's admitted keys, decided here:** `origin_prompts`, `config_overrides.nodes`, `.optimizer`,
   `.arm_gate`. `halt_at_fitness` is refused in a root. The split, `run_seed`, budget, stopping and evaluator are
   the act's, never a root's.
2. **What `from_` brings,** filed as `CycleStart.came_from` (the address; `None` from a dataset):
   - **One root `from_` a root, no patch: a copy.** The source's filed `RunSpec`, its own start
     (`CycleMintedRecord.start`) and its purpose, whole; a new `campaign_id`; the next draw; the source's campaign.
     Where the source is in none, the act mints one and files **the source's joined record too**. It plans through
     `resolve_resume`'s checks and is refused on a moved default, floor, framing or backend (`ConfigDriftError`).
   - **`from_` a candidate:** that candidate's prompts, pipeline overlay and snippet versions, **laid the way a
     fork lays them** (`launching.py::fork_lay`, `campaign_config.py`'s `at_cut`); one lay, two callers.
   - **In a start of two or more roots** `from_` brings a root's origin and treatment only.
3. **The fence.** A start of two or more roots is `Compare`. One root started `into` a campaign with a standing
   `Compare` root is `Compare` **at that campaign's version** (cmp2a decision 4). Otherwise one root keeps its
   source's purpose, or is `Optimize` from a dataset. No edit moves a fence.
4. **Names.** `roots` with no `into`: the campaign's name is derived from the act's `command_id` (each root mints
   in its own job from the filed payload, so no job can hand a minted name to the next). A label is unique among a
   campaign's standing roots: a start **and an edit** refuse a taken one (`arm_taken` until cmp2c).
5. **The reading set.** A root started `from_` a candidate of a standing root of the same campaign reads in that
   root's place, and **is grouped by its source's origin and treatment**: two stand-ins of two optimizers' roots
   are one contrast on the optimizer, never "origin and optimizer both differ". The source stays, nested under it.
6. **The split has one spelling and one channel.** `MintCampaignPayload.dataset_split`, laid over the dataset's own
   block exactly as `optimization` is. Terminal: `new <dataset> --set config.dataset_split.bench=N`, through
   `path_patch(EditDraftPatch, …)`; `_named_mint` admits that prefix beside `config.optimization.`. MCP and REST:
   the payload's field. Check-in: the draft's own `config.dataset_split.bench`, edited in the Data step by
   `edit-draft`, as today. **No `--hold-out` exists anywhere.**
7. **A start of two or more roots with no rows held out is refused naming that spelling** (code
   `arm_bench_unsplit` until cmp2c): "A comparison grades on held-out rows and this start holds none out: add
   --set config.dataset_split.bench=N. Those rows leave every root's search."
8. **The browser's door opens:** `MINT_CAMPAIGN`'s press is `anyone("new")`. **Checked first, and found:** a
   check-in's price is a read (`launching.py::start_preview`), not a gate in `start_checkin`; both handlers meet
   the same reach check and money admission (`refuse_unreachable`, `admit_alone`, `_asked`). A named start meets
   **no preview read and no `unrunnable_refusal`**. So, in `application/`, never in the door: `_mint_ask` calls
   `unrunnable_refusal`; `start_preview` becomes one preview over a draft or a `MintCampaignPayload`, served on a
   read every door reaches; the webapp shows it before every press that posts a start. `HEAD_TO_HEAD`'s press is
   untouched (cmp2c deletes it).
9. **Held-out rows a root's search saw** are counted after a stand-in is graded, off the source's filed partition
   against the stand-in's bench rows: "not controlled: <M> of <N> held-out rows were seen by <a>'s search".
10. **`edit-campaign {campaign_id, label?, campaign?: NAME | null}`** replaces `rename-campaign`, with the same
    press (`anyone(…)`, every door). Naming a `campaign` files a joined record (a left one for the old first, same
    act); `null` files a left one. Written under the box's admission gate; the answer is computed after it is let
    go. **It refuses:** an L4 seat ("it belongs to the run that spawned it"); another dataset ("these measured
    different datasets; nothing in them reads side by side"); a name that is a root's `campaign_id`; a taken
    label; a name another act holds.
11. **Every edit that names a campaign answers with a `CampaignAnswer`; the evidence read serves the same one
    later.** A fold over the reading set, never stored. **First question: do two roots differ in origin or
    treatment?** Then the first state that holds, in this order:

    | Differ? | `state` | Holds when | The words, verbatim |
    |---|---|---|---|
    | no | `single` | one root | `<campaign>: one root. Add another to compare.` |
    | no | `same_draw` | two roots share a draw | `<campaign>: <b> is the same draw as <a>, so it is no second measurement. For another draw, run: new <dataset> --into <campaign> --root <b>-2:from=<B>. <price>.` |
    | no | `one_side` | otherwise | `<campaign>: <n> draws of one search. Add a root that differs to compare.` |
    | yes | `running` | a root is running or a pass is in flight | `Not comparable yet: <b> is still running. This reads again when it ends.` |
    | yes | `apart` | the elected candidates run different target models | `Not comparable: <a> and <b> elected different target models (<x>, <y>), so their headlines grade different pipelines.` |
    | yes | `needs_rows` | a first-tier fact differs, no rows are held out, or a root can take no bench pass | `Not comparable yet: <a> and <b> <the fact's sentence>. Run: new <dataset> --into <campaign> --root <a>-held:from=<A's elected candidate> --root <b>-held:from=<B's elected candidate> --set config.optimization.budget.rounds=0 --set config.dataset_split.bench=<N>. <price>: one bench pass per root on <N> rows, which both searches may have seen.` |
    | yes | `needs_bench` | same held-out rows, a root not graded, and `held-out` admits it | `Not comparable yet: <b> has no bench reading. Run: held-out <B>. <price>.` |
    | yes | `verdict` | same held-out rows, all graded | one line per contrast: `<campaign>: <b> over <a> <lift> on <N> held-out rows, <verdict>. Controlled.` or `… Not controlled: <first fact>.` |

    - **A duplicate draw beside a verdict is a note, never a state:** `Note: <c> is the same draw as <a>; it is
      counted once.` It never withdraws a verdict.
    - **More than two roots:** the state is the first that holds for any pair of differing roots; `needs_rows`'
      command names every root of the reading set; `verdict` prints every contrast.
    - **A root with no elected candidate** is named `from=<B>` (its origin is graded), and the words say so.
    - **Where `held-out` would refuse** (a read-only or inner root, one held elsewhere, a moved definition or
      connector, an unscored origin: `domain/bench.py`'s refusals), the state is `needs_rows` and its fact is that
      refusal's own sentence.
    - Under `needs_rows` a second line follows: `For rows neither search saw, start both again: new <dataset>
      --root <a>:from=<A> --root <b>:from=<B> --set config.dataset_split.bench=<N>. <price>; only origin cells
      replay.`
    - `<N>`: the largest count a root of the campaign held out; else the dataset's declared count; else the command
      is printed with `bench=N` unfilled and no price.
    - Each command is carried as a `NextAct` whole payload: the card posts it with one press; MCP and REST read
      the same object. `single`, `one_side`, `running`, `apart` and `verdict` carry none.
12. **`<price>` is a served bound or the reason there is none.** A start: decision 8's preview (`It costs at most
    <bound>.`). A held-out pass: the def the guard named; if none bounds an ungraded pass before it runs, the words
    are `Unpriced: no held-out pass of <b> has been priced.` Never a number this code estimates.
13. **The sidebar nests** a campaign's roots under one row named for the campaign, each by its name (decision 1 of
    cmp2a), a source under its stand-in. The root's menu: **Duplicate**, **Move to campaign…**, **Remove from
    campaign**, **Rename**. Archive and delete stay per root. The quota counts roots; ceilings stay per root.

## Link 1 [L, P, SC]: a start takes roots, from a root, a candidate or a dataset, into a campaign
**Change:** decisions 1 to 9. `arm_plans` and `arm_config` become `root_plans` and `run_spec` per root. The terminal
spells `new <dataset> --root LABEL:from=ADDRESS,PATCH … --into NAME` in `path_patch.py`'s grammar.

| Probe | Before | After |
|---|---|---|
| `git grep -cE "def arm_plans\|def arm_config" -- promptpotter` | 2 | nothing |
| the door, the unrunnable check, the `--set` guard | 2; 1; 1 | 1 (`HEAD_TO_HEAD`); 2; nothing |
| throwaway (a): a copy of a fenced root; the source deleted; a second copy | | draws 2 then 3 |
| throwaway (b): a copy after a moved default; a copy of a root in no campaign | | `ConfigDriftError`'s names; two joined records, one campaign |
| throwaway (c): two origins under one optimizer, one act, rounds 0, rows held out | `arm_off_bench_set` | one controlled contrast |
| throwaway (d): the same with none held out; then one arm asked alone through `head-to-head` | | decision 7's words; a `Compare` root at the campaign's version |
| throwaway (e): a candidate that moved a param, laid as an origin | | its overlay and snippet versions on the new root, equal to a fork's lay |
| the head-to-head legs under `--against <BASE>` | | requests, bills and decisions equal |

**Proof:** `gate.py --changed` and `--web`; (a) to (e), each start asked through the terminal, the MCP form, REST,
the webapp, `embedded_run.py` and a check-in's `into`; the preview printed for a named start and a draft, alike.
**Stop if:** the candidate's lay needs a second mechanism beside the fork's; the head-to-head legs' requests move;
`path_patch.py` cannot spell `from=` without a second parser; `EditDraftPatch` does not spell the split (guard).

## Link 2 [L, P, SC]: an edit joins, leaves and renames, and always answers
**Change:** decisions 10 to 13. **Deleted:** `SetCampaignLabelPayload`, `CommandKind.RENAME_CAMPAIGN`,
`campaign_acts.py::set_campaign_label`, the `rename-campaign` verb. `tests/edges/test_exhibit.py`'s
`SetCampaignLabelPayload(campaign_id=…, label="mine")` becomes `EditCampaignPayload(campaign_id=…, label="mine")`.

| Probe | Before | After |
|---|---|---|
| the rename's holders (guard) | five files | nothing |
| throwaway (f): two plain `justlogic` campaigns under different optimizers, minted apart, each edited into `duel` | no such act | `verdict`, zero spend, both homes' `git status` clean but the log; a third alike to the first then joins: still `verdict`, with the note |
| throwaway (g): the same two on a dataset holding none out; then the carried command posted as carried | | `needs_rows`, both lines; two rounds-0 `Compare` roots, one pass each; then `verdict`, "not controlled" naming decision 9's fact, one contrast on the optimizer |
| throwaway (h): two plain campaigns alike in everything, joined; then the carried command | | `same_draw`; a copy on draw 1; then `one_side` |
| throwaway (i): the first root leaves; the campaign stands; it rejoins; a taken label | | three records, one draw; the refusal |

**Proof:** `gate.py --changed` and `--web`; (f) to (i), each asked through every door, printed.
**Stop if:** a carried command is refused when posted as carried; two states hold with no order above to part them.

## What moves
- **L, link 1 (one step, nothing to translate):** `MintCampaignPayload` gains `roots`, `into`, `dataset_split`;
  `StartCheckinPayload` gains `into`; `CycleStart` gains `came_from`. A recorded payload's shape moves the key.
- **L, link 2 (one step):** each recorded `rename-campaign` becomes `edit-campaign` with the same `label`; a kept
  refusal's `next_acts` naming it is re-pointed (census first, per home). No step home holds one when planned: the
  lander adds one line to a committed home, or the step has no proof. The filed `act_digest` stays, so a retry of
  a pre-landing rename under its key is refused; earlier steps set that precedent. Say it in the report.
- **T: none. B: by the print, expected none.** **P and SC:** both links, regenerated.
- **What an optimizer decides: nothing.** Newly buyable: a start of N roots with different origins.
- **What a comparison costs the operator:** the edit, nothing. Then nothing (`verdict`), one bench pass
  (`needs_bench`), or two bench passes on N rows (`needs_rows`); rows neither search saw cost both searches again.

## Overlap, by file (no wait; the lander merges; a def both edit is named)
- **r24g** (a cycle named by its address): `command_payloads.py`, `launching.py`, `host_surface.py`,
  `embedded_run.py`, `hierarchy_listing.py`, `evidence/read.py`, `read_params.py`, `CampaignMenu.tsx`, `reads.ts`.
  Many shared files and the address type itself: **r24g runs after this chain and recounts.**
- **e1** (in the base): `path_patch.py`'s grammar is the SAME def; extend it. **l4w:** `mint.py`, `preflight.py`,
  `hierarchy_listing.py`, `l4.md`. **lv1:** `l4.md`. **r16f:** `HeadToHeadVerdict.tsx`, `head_to_head.py`.
- **Next:** r24g, then cmp2c.

## Report
As `common.md` says, and: each guard's print, what decision 8's check found at your base, and the def decision 12
named; both links' probes; throwaways (a) to (i) verbatim, every answer state's printed words among them; each
step's census; `--digests` at both; every deleted def; lines by file (+added / −deleted); the seven rows in full
ledger text; one plain CHANGELOG line per link; a Symptoms list.
