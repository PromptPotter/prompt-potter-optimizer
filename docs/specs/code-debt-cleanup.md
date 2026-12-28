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

Keys a landing moves: **P** potter's behaviour key · **B** every built-in's key or `WORLD` · **L** the landing key (a
reset only where run data no longer loads) · **T** a treatment digest, cell address or bank cut.

## R24 · One wire model per subject; a surface words nothing; a served field has a reader

Next · keys: none · files: `webapp/components/{shell,measurements}/`, `webapp/components/searchpoint/{SteerForkPanel,LimitReconcile}.tsx`,
`webapp/components/dataset/PromptFieldsEditor.tsx`, `application/hierarchy.py`.

- **A refused prompt text keeps its box as typed** (rt-acts, 12-28): `PromptFieldsEditor.tsx` holds latches of its own beside
  `CommitInput`, so the reason stands by the Start button. Root: one committed box. **Re-test:** the editor holds no draft state.
- **A side branch of a running campaign cannot be started from the steer panel** (rt-acts, 12-28): the parent holds the whole
  ceiling and `LimitReconcile.tsx` offers no higher one, so Confirm stays off. Root: the act that needs a higher ceiling has no box to
  name it. **Re-test:** steer off a running campaign at its default ceiling, from the page alone.
- **A campaign reads paused while a side branch of it runs** (rt-acts, 12-28): its state is its line's alone. Root: a campaign's row has no
  word for a run off its line. **Re-test:** pause the parent, keep the branch, read the sidebar.
- **A visitor of a shared run reads "No samples on this campaign's dataset yet"** where the run has some (rt-acts, 12-28;
  `measurements/Roster.tsx`). Root: a list one may not read is drawn as an empty one. **Re-test:** open a shared run as a second account.

## R07 · Who an account is, is a log; `user.json`, grants and tokens are folds

With the next box update, which shows the standing files · keys: L · files: `application/free_tier.py`, `store/user_store.py`.

- **`grant.json` is a second holder of the coupon** (ac1, 12-24): `free_tier.py::on_free_tier` asks whether the file
  exists, while admission reads the face off the book, so a first grant cut between the two raises the face and leaves
  the account fenced to the free tier. Root: the tier reads `Money.granted`, and the file goes, once every standing
  `grant.json` is known to have its `Granted` line. **Re-test:** `git grep -c "stores.grant" --
  promptpotter/application/free_tier.py` 1 → 0.

## R18 · Every file is one `KINDS` row with a decided fate; no data is migrated; a deploy waits on nothing it does not read

With the next box update · keys: none · files: `infrastructure/jobs/spawning.py`, `deploy-linux/`.

- **A run in flight can load the next release's modules** (jl1, 12-24): it imports lazily through `current`, which an upgrade
  switches under it. Root: a run's process is started from its release's resolved path (`releases/<name>`), and pruning
  asks which releases run. **Re-test:** a run started before a switch imports a module first after it, from its own release.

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

- **TermNorm serves no rewrite field**: TermNorm's `GET /pipeline` `llm_only.prompt_info` lacks
  `rewrite_field`. Action (TermNorm repo): serve `rewrite_field: instruction`, then
  `connectors/termnorm.py`'s `prompt_info` template line goes. **Re-test:**
  `git grep -n "rewrite_field" -- promptpotter/connectors/termnorm.py` is empty.
- **TermNorm ships no schema**, so our check opens nine of its definitions to their config alone; a start reads the live one.
  **Re-test:** `definitions_open.py`'s probe, run in an empty home, prints no `short` line.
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
