# cmp2a: STOPPED in link 1, no green prefix

**One ruling needed: where does a root's name in its campaign live?** Decisions 1 and 6 key `campaign_roots` on the
editable `Campaign.label`. The landed tree contradicts that at two defs:

1. `scripts/offline_run.py::banked` relabels every campaign it banks, arms included, with one shared text. The roots
   then collapse to one key, and `served_leg.py::a_refused_arm_reads_by_its_key` fails after its named re-point:
   `h2h asked ['capo', 'gepa', 'potter']: minted ['OFFLINE — fake optimizer LLM…'], refused ['capo']`.
   The brief says "same key → campaign mapping"; it is not.
2. `campaign_acts.py::set_campaign_label` lets an operator do the same. On a finished leg: renaming one root to its
   sibling's name leaves 2 names of 3 standing roots; renaming one freely frees its key, so `arm_taken` no longer
   refuses that key.

Greening it takes an unnamed judge hunk or a redesigned decision; the brief forbids both.

**Options**
- **A (recommended): the name is filed on the membership line** (`CampaignRootRecord.name`), and `campaign_roots` keys
  on it. The label stays free text. No further judge hunk; the step keeps each filed arm's key. Amends decisions 1, 6.
  Not built or measured.
- **B: one more judge hunk**, `banked` leaves an arm's label alone. Measured in a throwaway worktree: the invariant
  holds and all three names read right. It leaves defect 2 open, and the step loses the key of an arm with a label
  (home `2a9d18bc048cc5b8`: key `capo`, label the offline text).

**State:** base `c3f35f463` (`origin/land/b2`). Link 1's code is on `wip/cmp2a` (`198e42b70`), one `wip:` commit.
`arc/cmp2a` is not pushed. Link 2 is not started.

| Link 1 | |
|---|---|
| Built | record, fold, draw, `Compare{ruler_version}`, mint, hold, memory, evidence read, listing tag, judge re-points |
| Green | mypy, ruff-check, ruff-format, layering (before the last import fixes), `tests/rules` |
| Leg runs | `controlled` and `controlled-refused` exit 0 at 2 rounds; roots share one ruler version (3; 0), draw 1 each |
| Red | the invariant above |
| Not built | the tail step and landing key, the step home, docs, generated types and specs |
| Not run | `gate.py --changed`, `--against`, `--digests`, throwaways (a) to (d2), five doors + check-in, vitest, tsc |

So nothing here shows that digests, plain seeds or `Optimize`'s dump are unmoved.

## Guards and base
Every guard held at base. Base gate: `step-homes` and `offline-run` ok; `journeys` 56 passed, 1 failed, the known red
`test_a_waiting_send_names_holds_that_were_open`.

## Probes (wip, link 1)
- Record's holders, by their old names: nothing (`hold_campaign` replaces `hold_group`).
- `groups/|GROUPS_DIR`: `steps.py` 1, an existing b2 step. "group" in `campaign.py`, `command_events.py`: nothing.
- Arm's readers: 9 files → 3. The brief expects none, but `answers.py`, `preflight.py` and `head_to_head_price.py`
  read the payloads it keeps (`ArmPrice`, `ArmSeat`, `RefusedArm`), never `purpose.arm`.

## Judge and rules hunks on wip
- `offline_run.py::run_controlled`: the frozen version off `campaign_roots(stores, "h2h")`; prints `guard.campaign`.
- `served_leg.py`: `standing_arms` → `campaign_roots`, import and call.
- `test_campaign.py`: `run_clamp(pinned, replicate)`. Not worded in the brief but forced by the signature:
  `run_clamp(pinned, Optimize())` → `run_clamp(pinned, None)`.

## Deleted defs
`campaign.py::{Group, Arm}`, `layout.py::{group_path, GROUPS_DIR}`, `campaign_store.py::{_read_declared, load_group,
declare_group}`, `head_to_head.py::{_declared, _joins}`, `mint.py::{standing_arms, _record_of, _held_to_record,
_numbered}`, `data_root.py`'s group row.

## Lines
`promptpotter/` +246 −254; with tests and webapp +253 −262. The step is not in these counts.

## Outside the file set
- `domain/hierarchy.py::TagKind`: `arm` → `campaign`, forced by decision 11.
- `money_fold.py`, `wallet_store.py`: wording only.
- `HeadToHeadRow.label` is new and served: the webapp read the arm key off `purpose.arm`.
- `Hold.on` is filed as `campaign_name`, since `campaign` already means a ceiling.

## For the step's author
- Filed arms: `2a9d18bc048cc5b8` (`h2h-apart`) and `b0e83590be3fab42` (`h2h`), no `groups/` file in either, so
  `ruler_version: None`. Dropped draws were not counted per home.
- `Hold.group` lines sit in `projects/*/money_book.jsonl`: two in `2a9d18bc048cc5b8`, `on: "group"`,
  `ledger: "groups/<id>.json"`.
- A root whose version is `None` is refused at run as `ruler_unreadable`, an existing code.

## Rows closed
None.

## Rows to file
- **ROOT:** a root is a tree with its own directory, declaration, fence and draw; a campaign is the roots filed under
  one name; joining, leaving and copying move no file and no measured row. Its five rows stay open: membership in a
  root's id; alike checked by two lists; a replicate numbered by counting; two origins on one side; a search fact
  apart read as `differs`.
- **Under it:** the rename chain, after which `campaign_id` names a root's tree.
- **Under it:** a root's name in its campaign is an editable label, so a rename drops or frees it (defect 2).

## CHANGELOG
None: nothing lands.
