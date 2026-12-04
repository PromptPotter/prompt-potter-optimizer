# x27-seat: under `arm_gate: author`, the operator's seat replaces the whole proposer side, critique and the stall ladder included

**BASE:** `a488437e0` = release/next: `a3a0c9c7c` (deps and security docs), then x23–x26 landed. `common.md` binds you;
where it differs, this brief wins.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running. This session is not
woken again, and the chain stalls.

**THE BAR (operator, 12-03 and 12-04):** readability and navigability outrank lines, and the package size is
accepted. Never inline a helper whose name states a step, and never write a line a reader must decode.

## Why (operator, 12-04)

The weekend's trials run authored mode (`potter-self` § Authored mode): "you take over roles of generate (maybe also
critique, l2, l3) instead of API key."

Under `author`, `RoundWalk.walked` already drops the seeds and proposers (`application/optimizer_contract.py`),
so `l1_generate` never runs. But `l1_critique` and the stall ladder (`escalation` firing `l2_context` / `l3_plan`)
walk after the election, in `runner/round.py`'s post-round path. They still make billed LLM calls. The only reader
of what they write is `l1_generate`, which does not walk. **They pay for text nobody reads**, a state the run enters
without reporting it.

## The root

- Under `author`, a member walks only if a walking member, or the seat's answer, reads what it writes.
- **Derive it from the manifest's reads and writes** (`optimizer_manifest.py` already walks `member.reads` and
  `member.writes` for its closure check). Never write a list of node names.
- A controller's own acts on the cycle stay where they act on it, and not only through a skipped reader: say which
  of `escalation`'s capabilities (terminate, rebase, re-elect) do.
- The rule holds for every optimizer, not only potter.
- `review` is unchanged: the generator walks there, so its readers do too.

## Owns

- `RoundWalk` / `walked` in `optimizer_contract.py`;
- the post-round walk in `runner/round.py`;
- the manifest closure, if the rule lives there;
- their tests;
- `.claude/skills/potter-self/SKILL.md` § Authored mode: one line saying that under `author` the seat is the whole
  proposer side (generate, critique, the L2/L3 ladder), so a round's optimizer spend is zero and only the
  measurement bills, and naming the round files the author reads in their place.

**Shared:** `CHANGELOG.md` (x27-migrate and x27-notice add lines too). Never touch `maintenance/`, `data_root.py`,
`settings.py` or the CLI/webapp entry surfaces: x27-migrate and x27-notice own those, beside you.

## Proof

- **The fact, red at base:** an `author` round in the offline world, answered with `submit-arms`, files zero
  optimizer LLM calls: no `l1_critique`, `l2_context` or `l3_plan` request. Its arms are measured and elected as
  before.
- A `review` round still runs its critique.
- Equals-main: `offline_run.py --against` BASE's home shows every leg's decisions and requests UNMOVED. No leg runs
  `author`; if one does, name its move.
- `gate.py --changed` per link; the full gate once at the tip. The landing key must not move: no on-disk shape
  changes.

**Push:** `arc/x27-seat`. Your **report** (`out/x27-seat-report`, at most 200 words) covers:
- the links, as +/−;
- the rule as written;
- what `escalation` keeps under `author`;
- the facts;
- the gate's result;
- Rows to file;
- Symptoms.
