# hcmp: the comparison legs ask through roots (the judge chain of cmp2c)

**ROOT:** cmp2a's (a campaign is the roots filed under one name). This is cmp2c's **judge chain**: it touches no
file under `promptpotter/` or `webapp/`, and cmp2c touches none of these. It re-states what each leg asks, never
what it accepts, and adds the legs the operator's feature (cmp2b) has none of.

**Words (binding):** campaign, root, draw, start, edit. A leg's name and prints say "root", never "arm" of a
comparison; a workspace directory a leg already files (`controlled/arms/…`) is renamed only where
`docs/developer/offline-run.md`'s table is re-spelled with it in cmp2c.

**One link. No key of its own.** Model: Opus. Chain id `hcmp`. Push only `wip/hcmp`, `arc/hcmp`, `out/hcmp-report`.
No paid call, no xdist, no WSL gate. **BASE:** the tip of `origin/arc/cmp2c`, after a fresh fetch; record the sha.
Names below were read at `5e68f59b4`, before cmp2a: **recount at your base.** The lander lands cmp2c and this as one.

**FILE SET** (any other file is a cut):
- `scripts/offline_run.py`: the imports (`mint_head_to_head`, `run_head_to_head`, `ArmRequest`,
  `HeadToHeadRequest`, `MintHeadToHeadPayload`); `asked_arms`; `run_arms`; `run_refused_arm`; `run_controlled`;
  `head_to_head_read`; `run_served_presses`; the leg rows and `READ` entries of those; three new leg rows.
- `tests/journeys/served_leg.py`: the imports; `a_refused_arm_reads_by_its_key`; the served-presses invariant that
  reads the `duel` price; one new invariant.
- `scripts/gatehouse/layering.py`: the one name `head_to_head_plan` (the module is deleted).
- `scripts/leg_store.py`, `tests/journeys/{conftest.py, test_straight.py, test_served_leg.py}`: comments and one
  test's name, where they say "arm" of a comparison.

**GUARDS** (at `<BASE>`; any false: stop, say which):

| Guard | Check | Must print |
|---|---|---|
| cmp2c is on the base | `git grep -cE "HeadToHeadRequest\|ArmRequest\|MintHeadToHeadPayload\|HEAD_TO_HEAD" <BASE> -- promptpotter` | nothing |
| the judge still holds them | the same grep on `scripts tests` | `offline_run.py` and `served_leg.py` alone; print each line |
| the red is the judge's alone | `scripts/gate.py --py` at `<BASE>` | every failure names `offline_run.py`, `served_leg.py` or `layering.py` |
| cmp2b's answer is served | `git grep -c "class CampaignAnswer" <BASE> -- promptpotter/application/evidence/head_to_head.py` | 1 |

## The link: each leg asks what it asked, through `roots`
- **`asked_arms` → `asked_roots`:** returns a `MintCampaignPayload` holding `roots` (one `RootStart` per former
  `ArmRequest`: its key the label, its `optimization` the patch) and `into="h2h"`, the same budget.
- **`run_arms` → `run_roots`:** the embedded start with `roots`, where it called `run_head_to_head`; its `-apart`
  request is a second start `into` a second campaign, as it was a second head-to-head id.
- **`run_refused_arm` → `run_refused_root`:** unchanged in what it proves: the origins asked in two acts, the
  second root meeting a **dead backend at its mint**, a third root started `into` the campaign after it, the first
  act retried under its key before any root minted. It asserts the retried act answers the jobs it asked, and that
  the refused root reads by its label and stands nowhere.
- **`run_controlled`:** the two workspaces each mint through `roots`; the frozen ruler version is read as cmp2a's
  hunk left it.
- **`head_to_head_read`:** `filed.count(CommandKind.HEAD_TO_HEAD) != 1` becomes: exactly one `mint-campaign` filing
  holds `roots`; the print names `table.guard.campaign`. Its state assertions are cmp2a's, untouched.
- **`run_served_presses`:** its four start presses post `roots`; `duel` is the `into` name; the
  `sent_head_to_head_id` probe of the read model's required field goes with the field. Its reader in
  `served_leg.py` compares the pressed `roots`, the priced roots (by campaign and label) and the preview's roots.
- **`a_refused_arm_reads_by_its_key` → `a_refused_root_reads_by_its_label`:** every root a start asked either
  stands minted or reads refused, never both, never neither; a minted root is matched to its ask **by the label
  its job filed**, never by today's `Campaign.label` (an edit may have renamed it); read off
  `MintCampaignPayload.roots`, the jobs' labels and `refused_roots`.
- **`layering.py`:** the name `head_to_head_plan` is removed from the list it shares with other modules; the row
  stays. b2's and e2's chains also edit that file: another line.

**Three new legs** (offline world, no dataset added):
1. **`joined_verdict`:** two plain campaigns under **different optimizers**, minted apart on a dataset whose
   family holds rows out, then one `edit-campaign` each into one campaign. Asserts: no file under either root's
   directory changed; the answer's state is `verdict`; the guard reads not controlled and names "neither search
   was fenced" first; a contrast and its lift are served; the edits' spend is zero. A third, alike in everything
   to the first, then joins: the state is still `verdict`, with the "same draw" note. Apart from that, two alike
   campaigns joined alone read `same_draw`; its carried copy, posted as carried, mints draw 1 and reads `one_side`.
2. **`joined_needs_rows`:** the first two on a dataset holding none out. Asserts: `needs_rows`; the answer carries
   its command whole; that command, posted as it is carried, is admitted (new labels, one act), mints two rounds-0
   roots under `Compare`, each reads one bench pass and stands for its source; the campaign's answer becomes
   `verdict` on one contrast (the optimizer: a stand-in is grouped by its source's origin and treatment), "not
   controlled" naming the rows a search saw, never "origin and optimizer both differ". Where the answer printed a
   bound, the bill is at or under it; where it printed "Unpriced", the leg asserts those words and no bound.
3. **`root_refused_alike`:** one root started `into` a fenced campaign, differing from its reading set in a
   first-tier fact (another evaluator), is refused before money with `root_off_bench_set`, and nothing is minted. (`run_refused_root` keeps
   the dead backend: the two refusals are different facts.)

**One new invariant:** over every `CampaignRootRecord` of a workspace, **a draw is numbered once per minted root**: no two
*mints* of one campaign file the same draw on one (origin, treatment). A root that leaves and rejoins files its
own draw again, and roots alike in their draw joined by an edit are admitted (they read as one measurement):
neither breaks it, because neither is a mint.

**Probes:** the guard greps on `scripts tests` print nothing; `scripts/gate.py` whole is green on the combined tip;
`scripts/offline_run.py --digests` equals cmp2c's base for every leg but those re-stated and the three new, each
move named by leg.
**Stop if:** a leg can pass only by asserting less than it did (name the assertion); `joined_verdict` finds no
shipped offline dataset whose family holds rows out (name the knob; add no dataset); `joined_needs_rows`'s bill
exceeds the printed price (that is a finding against cmp2b: report it, do not loosen the leg).

## Report
As `common.md` says, and: each guard's print; per leg what it asked before and after; the three new legs' printed
answers; every digest move by leg; lines by file (+added / −deleted); a Symptoms list.
