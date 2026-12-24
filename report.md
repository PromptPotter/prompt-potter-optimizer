# rv3: what the release says about itself, and the way there

Base `v0.9.2` (`906c28cbb`), tip `wip/ln27` `39c8f0cab` (`arc/ln27` did not exist at the start; it now differs from this tip
in one CHANGELOG line, and all four findings' lines stand there unchanged). Every run keyless; `update.sh` was the real script
with stub `sudo`, `systemctl`, `npm` and `uv`, a real app behind them, and a data root written by v0.9.2 (or v0.9.1) code.

## Findings

### 1. A v0.9.1 server sent straight to this release is told "nothing changed", and the step it names takes the server down
- **serious** (server down; accounts and bills stay). Who: the owner of a v0.9.1 box who runs its `update.sh` for the newest
  version without having read "update to v0.9.2 first".
- **v0.9.2 too?** The false "nothing changed": yes, same sentence, same moved checkout. The harm is new: with v0.9.2 as
  the target the named step was the right one; at this tip it installs a release that refuses v0.9.1's data.
- v0.9.1's script resets the checkout its app runs from, then hands over to the tip's script, which refuses:
  ```
  $ deploy-linux/update.sh main                      # v0.9.1 box, app healthy
    ✗ not landed: run ./install-service.sh first (README § Updating later) — nothing changed      (exit 1)
  $ git log -1                                       # was v0.9.1, is now the tip
  $ deploy-linux/install-service.sh                  # what it said to do
  xx  service started but health check failed — see: journalctl -u pp -e
     back to the previous unit: sudo cp …/pp.service.prev …/pp.service && … restart pp
  $ curl …/api/v1/health                             # refused: the app is down. Its log:
  UnavailableError: refusing to land the data root …: a file no row names is in the way (…): `land-data --reset` sets it
  aside … but one beside an account's own files … may hold its money under an older release's name: land each release
  between in turn
  ```
- The "back to the previous unit" line does not help here: v0.9.1's unit runs the checkout, now the tip's code, and that
  code on this root ends in `Application startup failed` (run with v0.9.2's dependencies, not v0.9.1's). What does help, run:
  `git reset --hard v0.9.1` in the checkout, then the old unit: healthy, `"version":"0.9.1"`. Nothing prints it.
- The CHANGELOG and `deploy-linux/README.md` both say v0.9.2 first; the script, the one thing this owner reads, does not.
- **Root:** `deploy-linux/update.sh::provisioned` (its refusal at the entry). It should say what is so: a box without
  releases is from v0.9.1 or older, its checkout has been moved, and the way on is v0.9.2, not this release's installer.
  `install-service.sh` owns the second half: it restarts the service on a first release never asked whether the root loads.

### 2. Upgrading step 9 promises the old numbers and gives others where cost is subtracted
- **minor** (a wrong number, for one who follows the step). Who: an owner whose v0.9.2 `per_cell` was not a plain multiple of
  `fitness`, such as `fitness - 0.0005 * tokens`. **v0.9.2 too?** No, the sentence is new.
- "For the old numbers, write `(0.2 + 0.8 * fitness)` in the place of `fitness`." v0.9.2 scored
  `charged + 0.2 * (solved - charged)`, each clamped first. Both formulas compiled and run at their own version:
  ```
  fitness  tokens   v0.9.2   step 9's recipe
  0        100      0.19     0.15
  0        500      0.15     0.0
  0        1000     0.10     0.0        (fitness 0.5 and 1: equal)
  ```
  For `fitness * …`, the common form and what `dials:` wrote, the recipe is exact.
- **Root:** `CHANGELOG.md`, `[Unreleased]` § Upgrading, step 9. It should limit the recipe to formulas that multiply
  `fitness`, and for any other `Y` give `0.8 * clamp(Y) + 0.2 * clamp(Y with fitness at 1)`: equal on all nine cases.

### 3. A dataset that still says `scoring:` is refused without the word `evaluator:`
- **minor.** Who: an owner who upgraded and opens their dataset from the list, or starts it. **v0.9.2 too?** No.
  ```
  campaign.scoring: Extra inputs are not permitted … Fix the file.
  ```
- The CHANGELOG has the recipe (step 8), but the screen that names the fault does not point there. Old plugin groups do name
  their successor (`plugin_registry.py::_MOVED`), so the release treats two hand edits of one upgrade differently.
- **Root:** `CHANGELOG.md` step 8 is the one owner of the recipe; the refusal of an unreadable dataset should name that
  section, as the landing's refusals do. The repository's rule against naming old shapes in code may decide otherwise.

### 4. Renamed and dropped API names that stand in no CHANGELOG line
- **minor.** Who: a script on the v0.9.2 API. `docs/developer/stable-api.md` calls these internal, but the section "Changed
  for API clients" lists dozens of the same kind, so a reader takes it for whole. **v0.9.2 too?** No.
- From both versions' schemas, each name counted in `[Unreleased]`: 0 lines for every one of these.
  ```
  Election.crowned_on → crowned_at             ActiveSessionResponse.hop → address
  RunStanding.lift, HeadToHeadRow.spend, StampedEnvelope.landing: gone
  error codes provider_unknown, provider_not_configured: gone;   host_unlisted: new
  ```
- **Root:** `CHANGELOG.md`, `[Unreleased]` § Changed for API clients, plugins and scripts, "Fields" and "Refusal codes".

## Claims tested and true
- v0.9.2 → tip: without `--reset` refused, "nothing changed", v0.9.2 serving; with it, exit 0 and the app up on the tip.
- 28 files of accounts, sessions, terms, API keys, coupons, grants, bills, uploads and datasets: same bytes after each update.
- After it: a v0.9.2 API token signs in, coupon and own key are served, the terms' trail is served.
- Two updates at once: one lands, the other says another deploy holds the lock, exit 1.
- Disk full at the copy: old release starts again, accounts same, next run lands. Disk filled after the copy: still lands.
- Unknown ref, failed build: exit 1, v0.9.2 serving, accounts same.
- One folder that cannot be written: exit 3, services stopped, the way back printed; with the right restored a rerun lands.
- The printed way back, pasted as printed: v0.9.2 healthy, accounts same, its old campaign back.
- Killed in the middle of the landing: a second run lands, app up, accounts same.
- Step 3 (an old optimizer refuses, `--reset` too), step 5 (what the dry run ends in), step 6 (the bills file refused before
  the edit, lands after it), step 8 (all recipes load; `fields_match` equal in 3,000 random cases, `dials` exact).
- From v0.9.1 this release refuses the bills, as the CHANGELOG says.
- Every command, flag and route v0.9.2 had and the tip lacks is in the CHANGELOG with its way on.
- The renamed refusal codes: each new one is in the code, each old one is not. Optimizer manifest changes are as described.
- No doc prints a flag the parser lacks; no dead command or symbol found in README, manual, operations, skills, CLAUDE.md.
- `--help` of every verb, searched for removed names and old terms: none.
- `docs/README.md`: every folder and page it links exists.

## Seen, not proven
- A removed verb (`reset`, `head-to-head`) answers `invalid choice` with the list of verbs, and an old route a bare 404;
  the successor is in the CHANGELOG only. By the repository's own rule, so not counted.
- Manual 04 says a `⚠` without a `↳` is a bug to report; ordinary readouts print such lines, in v0.9.2 too.
- `deploy-linux/README.md` links `../../promptpotter-web/BRAND.md`, a file of another repository; v0.9.2 too.
- After a killed landing, `update.sh <typo>` says only that the ref is unknown, not that the root is half landed.

## Not read, not run
- The `Added`, `Changed` and `Fixed` lines about how a run behaves (races, forks, limits, waiting, grading replies, DSPy, Harbor,
  n8n, Langfuse, MLflow, the forms) were read but not tested, `new --root … --preview` among them (it needs a backend).
- A signed-in browser across the update (only that the session files stay), real systemd, SELinux, real disk faults inside
  `land-data` itself, and the layer `CLAUDE.md` files beyond their commands, symbols and links.
