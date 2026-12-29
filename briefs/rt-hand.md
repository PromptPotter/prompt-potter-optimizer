# rt-hand: one list says who did what, on the branch where it was done

Base: `2d43e962e5` on `origin/base/roots57`. Read `briefs/common.md`, `briefs/roots_common.md`, `promptpotter/application/CLAUDE.md`, `promptpotter/infrastructure/store/CLAUDE.md`, `docs/decisions.md` § 0005, § 0009, § 0013, `docs/operations/persistence-and-state.md`, `tests/CLAUDE.md`. Work on `arc/rt-hand`. Beside you: `rt-wish` (owns `round_ending.py`, `domain/round.py`, `optimizer_contract.py`, `election.py`, `draft_*.py`, `origin_resolve.py`, `campaign_config.py`, `pipeline_resolve.py`, `cli/main.py`, the goal line and the Scoring step; edit none of it).

**Why.** Four places say who touched a run, and they disagree: `ArmAct.babysits`, `CycleMintedRecord.babysat`, `intervened_at` / `human_intervened`, and the comparison's own `left_comparison`. None says who or by which door. The page prints one fixed sentence that says "skip" for any act. And a rewind or a fork files its act on the line it LEFT (`session.py::act`, `launching.py`), so the untouched original counts as touched and the branch as clean.

**What the operator decided.**
- Writing candidates where the start declared that a person writes them marks nothing. Keeping all drafts unchanged is no act.
- Going back, or changing a prompt, setting or model in the middle, marks the run from that round on. If the campaign goes on and that is a second branch, only the branch is marked.
- Raising or lowering a limit is listed with both amounts and marks nothing.
- After a touched round later answers go on teaching which questions are hard, except the reading a person cut short and answers of a model that was locked out.
- A file handed out says "a person, through Claude"; names stay inside the account.
- The mark's word will be "hands-on", its opposite "hands-off". The rename of "babysat" is a landing of its own after this one: word only what a person newly reads, rename nothing else.

**One list, in the run's own state.** `CycleState` already keeps the first touched round and drops it when a fork cuts below it. Turn that number into the list: act, round, who, by which door, the press's address. The three other places become reads of it, or go. Who and which door are taken from the press (`CommandRecord` gains the door: page, terminal, chat host, API; a chat host's own name where its client sends one, shown as a name and never used for a right), never typed. Whether an act marks the run is worked out from one table (act, what the start declared), never stored.

| Act | Filed today | Must be |
|---|---|---|
| a fork that keeps rounds and replaces its parent | on the parent | in the child's mint |
| a fork from the start, a second branch | on the parent | in the child's mint; the parent's comparison stays controlled |
| `resume --from N` | the same cycle | the same cycle, from round N: there is no branch |
| `--from N`, then the scores no longer match | on the parent, then lost in the fork's cut | the resume hands its acts to the fork's mint |
| `--on-divergence fork` | on the parent after the cut | in the child's mint |
| `--on-divergence accept` | on the last finished round | the act carries its round itself |
| a fork by a planning layer | none | none: no hand |
| a changed limit | one line | campaign-wide, listed, no mark |

**The comparison** reads the acts of the live line's own chain, not of the campaign's root cycle: a fork that replaces its parent IS the line being compared, and must not read clean. A compared run remembers the answers of its own line, not of every branch of its campaign (`scoring_scope.py`, `WALKED_ANSWERS` over `CAMPAIGN_WALKS`). What other branches spent is taken off the budget it is compared on, so today's "budget" line says it. The mark leaves `HeadToHeadEntry` where a branch's mark was handed to the campaign's row (`evidence/read.py::_campaign_channels`).
**Two asks of `rt-wish` in your files:** the note "elected on another column" stays away from a run that asked nothing, and two roots that differ only in what counts second are not called the same optimizer. Its field will stand in `CampaignConfig`; leave a place that reads it by name and say so.

**What a person reads.** The run panel shows the served list "By hand" in place of the fixed sentence, with the mark from its round; a run nobody touched shows nothing. The comparison names the act: "Not a controlled comparison: in B, <name> cut C4.2 short in round 4." The terminal and a chat host read the same sentences.

**Decisions first.** § 0005 ("no ruler fits on it"), § 0009 ("The arm is the campaign, never a line") and § 0013 are rewritten to say the rules above, before the code. `scripts/offline_run.py` proves today's behaviour of a rewind; name the line, turn it only as the rules above say.
**Not in this chain:** names on single changed lines, the start's writers, editing a draft, the rename. The capability id `campaign.babysit` stands in account files that outlive a release: it stays.

**Show.** The table above, each row run once offline, with what the original and the branch say afterwards. The offline run unchanged for runs nobody touched. Pictures, base beside tip, desk and phone, dark: the run panel of an untouched run, of a skipped candidate, of a branch and its original; the comparison.
**Rules.** One commit. No line in `CHANGELOG.md`. The author of a change never writes its judge (`tests/CLAUDE.md` § The holdout). No new test; `test_paired_reading.py` and `test_pipeline_overlay.py` are reworded where the rule moved. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report** (at most 70 lines): the list's shape; what went; the table as measured; what reads differently for a person; lines + and −.
