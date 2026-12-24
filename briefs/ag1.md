# ag1: an arm that cannot run is refused at the door it came through

You are chain **ag1**. Root **R27** or the gate's own root if the ledger has one (say which): *what a round holds to measure is known runnable when it is accepted.* Read `common.md` and `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`),
`docs/concepts/l4.md`, the arm gate (`optimization.arm_gate`, `submit-arms`). This stub wins over all.

- **Model: Opus. BASE: `a5e7c642b`** (`origin/release/next`): `git fetch origin release/next && git checkout -B arc/ag1 a5e7c642b`.
- **Seen, 12-24, an L4 round:** `submit-arms --arms FILE` with `pipeline_overlay: {paired_election: {config: {next_parent: crowned}}}` (one level too deep) was **accepted**. The round's own `round_proposed` line, written a second later, already held
  `validation_failures: [{axis: paired_election.config, reason: unknown_param, allowed: [crown, next_parent]}]`. The operator learned it when the arm's turn came, after two arms had been measured for the better part of an hour: "never measured;
  refused before a cell". The slot was lost.

## Links, one commit each, `wip/ag1` after each
1. **The door refuses.** An authored arm runs through the same validation a proposed one gets, before the hold is answered: a failure refuses the whole submission in one sentence naming the arm, the axis, what is allowed and the right spelling where
   the value was found one level down. The round keeps holding. The same answer at all five entry points (CLI, `/potter-run`, embedded run, REST, webapp, MCP host): one check in `application/`, none in an adapter. If the validation can only be
   run by the round's own process, the round answers the command with the refusal rather than taking the arm.
2. **A round that measures fewer arms than it was given says so at once**: where a proposed arm of the model's own is invalid, the line the operator reads names it when the round starts, not at its turn.
3. **L4's own drafts at the hold** show each draft's title and what it edits whole: the console cut one title mid-sentence and showed no edit. The hold's served read and `submit-arms` without arguments print the drafts (index, title, edited fields).
- **Proof:** each link before and after, on an offline leg with an arm gate. Full gate `--py --web --against a5e7c642b`; no optimizer's treatment or behaviour digest may move (say so if one does and stop that link). Tests only by the repo's
  own rule (default: none). No paid call, no migration code, no xdist, no WSL gate, never `--no-verify`.
- **Push:** `wip/ag1`, `arc/ag1`, `out/ag1-report`, under 60 lines.
