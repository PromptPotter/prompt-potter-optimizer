# Code-Debt Cleanup — debt by root

Debt is filed under the root that dissolves it (root `CLAUDE.md` `<root-sequencing>`, `<root-fix>`). Progress is open
roots, never rows. The roots stand in the order they are built.

1. A chain's brief is one root and all its rows, re-tested first. It ends with no row standing, or says which stand and
   why, under the same root. A row ships by being deleted, and a root without rows goes with its heading.
2. A row says who meets the defect and what they get wrong. A re-test strikes one that nobody meets: an untidy shape
   without a wrong answer is put right when its file is open.
3. A landing that leaves a row it spawned is not done. Transition code kept "until he decides" means the decision is
   asked first.
4. A new row names its root, or argues a new one in two lines. A second sighting of a root's symptom edits its row.
5. Measurements, flakes and unreproduced sightings live in [`gate-readings.md`](../operations/gate-readings.md);
   decisions in [`roadmap.md`](roadmap.md) § Forks left to the operator.
6. Each row: the defect and where it stands, the root, **Re-test:** the command or question that says it still stands.

Keys a landing moves: **P** potter's behaviour key · **B** every built-in's key or `WORLD` · **L** the landing key (runs
are set aside only where they no longer load) · **T** a treatment digest, cell address or bank cut.

## R07 · Who an account is, is a log; `user.json`, grants and tokens are folds

With the next box update, which shows the standing files · keys: L · files: `application/free_tier.py`, `store/user_store.py`.

- **`grant.json` is a second holder of the coupon** (ac1, 12-24): `free_tier.py::on_free_tier` asks whether the file
  exists, while admission reads the face off the book, so a first grant cut between the two raises the face and leaves
  the account fenced to the free tier. Root: the tier reads `Money.granted`, and the file goes, once every standing
  `grant.json` is known to have its `Granted` line. **Re-test:** `git grep -c "stores.grant" --
  promptpotter/application/free_tier.py` 1 → 0.

## R44 · A cycle's files follow its log, whoever writes the line

After the money root, which owns the same files · keys: L · files: `store/campaign_store.py`, `application/session.py`,
`application/bench/export.py`, `application/views/readout.py`.

- **A stop filed from outside a run reaches no text file** (rt-pane, 12-28; read in the code): a crash
  (`jobs/launcher/opening.py`) or a cancel of a paused run files its stop through `CampaignStore.append`, which holds
  `index.json` and `dashboard.json` alone. So a reader of the folder sees `BEST PROMPT SO FAR` on a run that ended and a
  `readout.log` without its end. Root: a writer picks the projections by hand, where the run's own come from a registry
  that takes a `Session`. **Re-test:** cancel a paused run, then `tail readout.log` names the stop.

## R45 · A read costs what moved, never what was ever written

After the money root, which owns the book · keys: L · files: `domain/money_fold.py`, `store/wallet_store.py`, `store/read_model.py`.

- **An account's charge book is folded whole by each process that opens it** (operator, 12-28, on an L4 home): 113 MB for
  $0.85 of calls, 17 to 28 s before a restarted server or a new run answers. Root: a job's lines are read again long after
  it ended, where one line could state what it drew. **Re-test:** time `money_on` of a home's `money_book.jsonl`, cold.
- **A run with more open inner logs than the shelf holds folds them again at each write** (same home): some 20 open logs and
  the book pass `TAILS_MAX_BYTES`, each pushes out the next, and the page falls minutes behind. 160 MB held them, for about
  250 MB more memory. Root: a tail weighs its file's bytes, whatever folding it again costs. **Re-test:** open the page of an
  L4 run at `--abreast all` and count the folds of one log in a minute: more than one.

## Struck, and what brings one back

A re-test of every row (12-28) struck these: nobody meets them, or nobody has seen them. None is filed again without its event.

- **The first dataset we ship on Harbor or DSPy:** a move of Harbor's own version is charged to the arm · a Harbor agent that
  sends its own calls hides a rejected key · a long terminal output before Harbor's own summary step ends an episode early. The
  two of DSPy stand in [`dspy-optimizer.md`](../developer/dspy-optimizer.md).
- **One real run that shows it:** near a cap, which of two graders' asks is refused follows the order of their replies · while
  a provider's model list is over a week old and its server silent, each press asks for it again and waits 2.5 s.
- **A wrong number in a fork:** what a fork inherits is answered in two places.
- **A person who sets them by hand:** a CAPO block under the election's floor elects nothing, unsaid · a CAPO race whose rows are
  fixed at its start never cuts.
- **An L4 run that needs it:** a knob for NPO's structure · a transcript window that names whose runs it reads · new behaviour of a
  knob shipped as a member of its own, so its branch moves no other arm's key.
- **An account with more than some 20 campaigns:** each write in a running run costs an open page's campaign list about 6 ms a
  campaign (355 ms at 60). A kept answer per campaign made that 59 ms for 64 lines more, and was not landed for it.
- **Issue #100's definition:** an agent episode's hold against its bill is tested again with it, at `--max-usd 0.50`.
- **Untidy, without a wrong answer:** the rename of `Stores` · one tunable in several maps, one optimizer node in five · the
  refusal value imports two others' words · a listed offer says less than its press refuses · a call key the backend never sends
  is taken in silence where a definition writes it · a caller of `derived` signs by hand · a trace does not say its dataset's
  licence · the bundled prices state no output ceiling · the start check does not see one field's gold · one field's part files the
  whole reply's span · a lone model's answer is graded as a ranking · a connector's terms read an errored cell a layer late · a
  formula's proof on a reply is skipped where no bank is held · a leg's kill at its bound is unread on Windows · a family file's
  host is kept for a dataset's other model · the store's YAML reader stands beside the commands.

## Elsewhere

Not this tree's shape; each belongs to the list named.

Belongs to the TermNorm repo's own list:

- **PromptPotter does not read TermNorm's served wire contract**: the probe reads `/status` while
  TermNorm's `xconn` branch serves `GET /version` (`{revision, contract}`); `connectors/termnorm.py`
  probes `/status` and states no `expected_revision`, so a co-owned backend fix replays stale results;
  on the `xconn` branch `/status` loses its version word, so `_termnorm_version_check` reads None there.
  Action: the probe reads `/version` and refuses another contract; the revision folds into TermNorm's
  answer identity. **Rides with:** xconn 3, after TermNorm's `xconn` reaches the box. **Re-test:** a
  launch against a backend one contract behind fails at the probe, naming both numbers.
- **TermNorm words a warning's step into its message**. **Rides with:** xconn 4. **Re-test:**
  `git grep -n "failed: {" -- backend-api/api` in the TermNorm checkout, on master.
- **`infrastructure/llm/send_pacing.py::SendBudget` stops at the relay's door**: TermNorm's `_MAX_ATTEMPTS` retries on its own.
  The remedy is the upstream redesign. **Rides with:** xconn 4. **Re-test:** count the relay's resends for one 5xx; a grep of
  the constant reads closed once `xconn` spells it per node.

Belongs to the `/potter-box` checklist:

- **The MCP door's claude.ai connector is unproven on the box**: the door serves Streamable HTTP at
  `/mcp/` on the account's bearer (`promptpotter/presentation/mcp/server.py::HttpDoor`). Action: the
  operator's step after the box update, a connector with the token as its `Authorization` request
  header. **Rides with:** the next box update. **Re-test:** in claude.ai, a custom connector at the
  box's MCP URL answers `tools/list`.

Belongs to micro-services' own list:

- **The live Signup Intake stores `account_count` as text** (11-28): the live n8n workflow `G766da6yCLuQS50T` writes
  `$json.body.account_count || ''`, where the repo copy (`micro-services/shared/signup-intake.n8n.json`) writes
  `Number(...) || 0` and `infrastructure/outbound.py::forward_new_account_to_crm` sends an int. **Re-test:** both nodes of the
  live workflow read as the repo copy's.
