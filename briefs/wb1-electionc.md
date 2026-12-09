# wb1-electionc: the election chain, finished. Every decision reads the line's paired-lift ladder, never θ

**BASE:** `fb4f416d0` (release/next: n100 landed).
**Continue from `proto/fork-lift`** (`236eb1bd0`). It is `wip/wb1-electionb` (`354ab93`, the race fix) plus a desk
prototype: the fork values its spine by the paired-lift ladder, and `rebased` goes green with it on the desk. Read,
in order:
1. `briefs/wb1-election.md`, which binds except where this brief decides;
2. `briefs/wb1-electionb.md`, whose decisions 2–6 stand unbuilt;
3. the two reports (`out/wb1-election-report`, `out/wb1-electionb-report`).

Then rebase onto BASE. `common.md` binds you; where it differs, this brief wins.
**FOREGROUND:** never end your turn while a background sub-agent or command is still running.

## Why

Under Window B's unseen draws each row has 3–4 readers, so every round's ruler is flat (`theta_caveat` →
FLAT_RULER) and every θ is withheld. Every decision that ranked on θ then ties or reads None, with no word. That
is a state the system enters but cannot report. `domain/CLAUDE.md` already says that a θ lift decides nothing and
that the crown reads the paired fitness lift. This chain makes every decider obey that rule.

## Decided

1. **One ladder, every measured individual.** The origin sits at level 0. An individual a round's election read
   against its adopted (`Election.vs_reference`) sits at the adopted's level plus its paired lift. A fork climbs on
   its parent's ladder. The prototype's `mask/load.py::_climb` values picks only: generalize it to every individual
   read, as one pure function in `domain/` (grep for a name collision first). The fork, the deciders below and
   their readers all read it. None means a rung was never read. That is stated, never zero.
2. **Every decider reads the ladder:**
   - the fork (prototype done);
   - `variation/members.py::propose`'s donor tournament;
   - `potter/dispatch/facade.py::_recombination`'s order (both rank `measured` across rounds read against
     different adopted prompts);
   - `domain/l4/proxies.py::THETA_TERMS`: `final_lift` and `peak_lift` become ladder terms in fitness units.
     `origin` goes if no formula needs it.

   θ stays a reported column (`bench/cycle.py` pooled θ, `inner/transcript.py`, the panels' parent-θ line), and
   none of these feeds a decision.
   Probe: `git grep -ciE "theta" -- promptpotter/application/optimizers/variation/members.py
   promptpotter/application/optimizers/potter/dispatch/facade.py` == 0.
3. **`hold_up` stays a θ statement, withheld on a flat ruler, and the withheld state is served.** The dashboard
   and MCP serve `hold_up: null` the same for "withheld" and for "no promotion" (the prototype's row in
   `code-debt-cleanup.md`). Serve the caveat word through the existing caveat channel (`THETA_CAVEAT_INFO`), and
   keep the prototype's `hold_up_doors` asserting it.
4. **`CrowningBar.lost`'s wording:** "no lift adds across rounds" overstates. On fresh draws from one row
   population, expected lifts telescope; only the order of single readings fails. Re-word it there and in
   `candidate-elimination.md` / `verdict-resolution.md`, wherever the rule is owned.
5. **capo's `pressed` leg is red on `354ab93` itself**, before the prototype: `capo: pressed 4 cells x all on a
   warm ruler (rows ['random']), backend cells 129 -> 173, record MOVED`. release/next's offline-run is green, so
   the race fix moved it. Decide it: either the move is the fix's intended effect (name it, re-pin `PRESS`, give
   the reason in the commit) or it is a bug (fix it).
6. **The skip depth:** the cloud report said `skipped_leg` stands at [1]; three desk runs (Windows) gave [2],
   with `harness.backend.before_answer` counting backend answers only. Run it on your box. If it differs from the
   desk, find the extra answer (likely the adopted's catch-up `354ab93` added) and state the depth's owner.
7. **wb1-electionb's decisions 2–6:** the seats at 600+ rows, the accepted moves, the G2 renames, the
   `RoundWinner` path, and deleting `Test.top_up`. Decision 1 there is void: the desk proved it a no-op.
8. Regenerate `behaviour_keys.json`, the estimator corpus and the generated files at the tip, from an all-green
   build.

## Beside it
- **S2** (`s2-holders`) may still be running. It shares `scripts/offline_run.py::forked_at_init` alone: do not edit
  that function. Whichever lands second rebases.
- **G3** (`g3-schedule`) owns `scripts/gatehouse/graph.py`, `e2e.py`, `processes.py` and the e2e/Playwright files:
  never edit those.
- Never edit `connectors/harbor.py` or `assets/panels/` (desk fixes pending there).

## Proof
As `wb1-election.md` § Proof, plus:
- every leg's verdict line verbatim;
- `rebased`'s fork ranking on ladder levels, never θ;
- the two probes;
- each new member's seat print;
- resolve refusing each older member, named;
- one `--l4=pin` leg at the new geometry.

**Push:** `arc/wb1-electionc`. **Report** (`out/wb1-electionc-report`, ≤450 words):
- links as +/−;
- the decisions above, each with its evidence line;
- fingerprint and digest moves;
- the landing key;
- gate;
- Rows;
- Symptoms.
