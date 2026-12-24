# ra1: what an account shows, and to whom

You are chain **ra1**. Read `common.md` and `wave-8.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over all.

- **Model: Opus.** Your files: `application/read_params.py::TrailParams`, `application/account.py`, `application/browser_sign_in.py`, `infrastructure/accounts.py`,
  `main.py::_bank_refusal`, `infrastructure/projections/trace_sender.py`, the settings field of the MLflow address, `docs/operations/access-model.md`.
- One commit a finding. After them, sweep once for the same mistakes: another read whose answer covers more people than its caller may see, another
  client exception written whole to a file others are served, another refused read that files a line.

## 1. A trail by email is now an inbound route: the host's browser session reads any person's sign-ins, devices and refused attempts
`promptpotter/application/read_params.py:546` · important, introduced

**What happens.** State: the host's web session (a lifted cookie, or script running in the host's browser), or a model in a chat that drives the stdio MCP door at the box's terminal, injected text included. Path: GET /api/v1/auth/trail?email=<anyone> -> TrailParams.answer (read_params.py:540-546), whose only gate is `stores.identity.host` -> account.trail_by_email (account.py:416), over every workspace on the box. Outcome: 200 with that person's account ids, every sign-in with its time, provider and device, uploaded file names, every command, and the full text of every refused request, campaign names included.

In the base only the terminal verb and the admin bot behind its chat-id lock could ask this (cli/commands/reads.py:116); there was no route and no tool. docs/operations/access-model.md:16 still says host-admin acts only through the operator-admin channel and that cross-tenant reads are never an inbound route, and its table (line 7) says 'no API-side capability'. CHANGELOG.md:23 announces `trail` as a read at every door. The two contradict each other, so this may be a decision the access document missed, or a door that should not be there.

Host-admin writes have the missing check: account.py:495 `require_host` refuses Door.API. The trail read does not use it. The asked address also sits in the query string, so uvicorn's access log keeps it (config/logging.py cuts the query only from OAuth callbacks).

Not affected: the hosted /mcp/ door with a token (a host's bearer is refused), and a stranger asking by email (422).

**What the second reader found.** Ran (reviewer's scratch) snip/a_trail.py and snip/a3_mcp.py. The host's browser session gets 200 from GET /api/v1/auth/trail?email=victim@else.org with that person's account opening, sign-in, device and refused attempts. The host's stdio assistant is offered the same read as a tool. Anyone else asking by email gets 422 administered_by_host. At 60157bdea only the terminal verb (cli/commands/reads.py::cmd_trail) reached trail_by_email; commit e84844528 made it a route. The wrong outcome is that the written boundary is now false: docs/operations/access-model.md:7 ('no API-side capability') and :16 ('cross-tenant reads ... are never an inbound route', a paragraph this diff rewrote and left so), and deploy-linux/README.md:470. Points against the finding: the reach is announced (CHANGELOG.md:23, TrailInput's docstring) and guarded by identity.host. I found no caller but the host who gets through: a delegate, a host's bearer and the exhibit all lack host. No webapp page asks this route. The base already showed the host's browser other accounts' running jobs (jobs/machine_status.py). So nobody unentitled reads it today; it would take the host's own session.

**A fix it proposes.** In `TrailParams.answer`, answer an email only where no carrier brought the caller (`identity.carried_by is None`: the terminal and the bot), refusing a web session as `require_host` refuses the host's other acts at the API door. If the reach is wanted, the two access-model sentences and the README line must change instead.

**Ruled:** the written boundary stands (`access-model.md`: a cross-tenant read is never an inbound route). By email is asked at the terminal and by the bot alone; no route and no tool carries the field. CHANGELOG and the input's docstring then say so.

## 2. A refused preview asks itself again about every 2 s, and each time files a refusal on the account's trail that nobody made
`webapp/lib/read-cache.ts:112` · important, worse

**What happens.** State, two ordinary ways in:
(1) sidebar > Duplicate, with a name holding a space or left empty (CampaignMenu.tsx:31);
(2) Steer & fork > PoBB epsilon typed as 0.5 to 1 (LimitReconcile.tsx:15 admits up to 1, optimizers/race.py:588 wants under 0.5).
The dialog stays open on the refusal.

Path: the preview is a POST read and answers 422. main.py:154 files every refused non-GET on the account's ledger (`_bank_refusal` -> account.py:296), which moves the `account` feed version. The refusal carries no X-Feed-Versions, so its slot keeps `stood === null`, and `behind` (read-cache.ts:109-116) calls it behind every frame, its own included. `moved` (read-cache.ts:463) asks it again, and that files the next line. The feed's 2 s floor (cycle_reads.py:53) is the only brake.

Outcome: up to about 1,800 refused POSTs and ledger lines an hour per open dialog, until it is closed or the value changes. The person's trail claims attempts they never made. notices.py:121 forwards the whole last 24 h of it on every send. Each frame also re-asks every mounted read that stands on `account`, in every open tab of that account.

Base: `forkPreviewRead` named no subject and was asked once, and the Duplicate dialog had no preview. Only a draft's start preview (`subject: ACCOUNT`) already looped. Refused GETs are filed only at 5xx, so ordinary 4xx reads do not feed themselves.

**What the second reader found.** Ran (reviewer's scratch) v1/e4_page.py: the real route and the real feed (cycle_reads.py::feed_frames), with read-cache.ts's rule ported to Python; the TypeScript itself was not executed. One press of Duplicate with the name `my copy` was asked 9 times in 15 s and filed 9 request_refused lines. Steer & fork with PoBB epsilon at 0.5 did the same; race.py:984 serves that field, the browser caps it at 1 and the server wants under 0.5. The control, an accepted fork preview, was asked once and filed none. Path: a refusal carries no feed versions, so `stood` stays null and behind() (read-cache.ts:112) is true for every frame. main.py::_bank_refusal skips only GET/HEAD/OPTIONS, so the refused POST read files a line; that moves the account subject, and its frame re-asks. It runs while the dialog is open and the tab visible (live-stream.ts:57-66). Origin is worse rather than introduced: at 60157bdea the loop already stood for one dialog, the draft's start preview (subject ACCOUNT), where a hand-typed arm key holding a space breaks the ArmName pattern and is refused. I read that base path end to end but did not run it. The base's fork preview named no subject, so it was asked once, and its CampaignMenu had no preview.

**A fix it proposes.** In `promptpotter/main.py::_bank_refusal`, tell a read by its route's `ReadKind` (as `deps.py::_drawn` does) instead of by the HTTP method, so a refused preview files nothing and moves no frame.

**Ruled:** a read files no refusal whatever its HTTP method; that one rule at the server closes it. Do not add a second brake in the page.

## 3. The bare trail shows a delegate the account owner's sign-ins, devices and refused attempts, with no capability asked
`promptpotter/application/account.py:366` · minor, introduced

**What happens.** State: the host grants a helper one rung (`campaign.step`), or a grant with none. Path: the helper's own browser session acts in the host's tenant with `identity.host` False. GET /api/v1/auth/trail without an email -> TrailParams.answer (read_params.py:543) -> tenant_trail (account.py:387) -> _workspace_lines, which yields the tenant's whole consent trail (account.py:366-369) ahead of its command log. Outcome: the helper reads when the host signed in, with which provider and on which kind of device, and the text of every request the server refused the host.

In the base the consent trail had no inbound reader at all. access-model.md lets whoever acts in an account read its command log whole, but says nothing of the owner's sign-ins. An API token holding one scope reads the same of its own account; that half does fall under the written rule 'a token reads what its account reads'.

**What the second reader found.** Ran (reviewer's scratch) v1/a5_accounts.py. A delegate granted only campaign.step asks GET /api/v1/auth/trail and gets 200 with `accounts: ['deleg-1']`, the field described as 'Whose it is', over owner-1's account opening, google sign-in, device and refused attempt. So the answer is wrong about whose trail it is, though each line does carry `by owner-1`, and it shows the owner's sign-ins. tenant_trail takes `own` from the acting principal but `lines` from the whole workspace, while trail_by_email gives a person only their own lines in someone else's workspace. The missing capability check is itself the documented rule: access-model.md:8 gates only the token listing, and :32 lets whoever acts in the account read its command log. Neither names sign-ins or devices. The base had no inbound reader of the consent trail. No webapp page asks this route, so it takes a direct call by someone the owner's account was delegated to.

**A fix it proposes.** In `tenant_trail`, make `own` and `lines` the same subject: a delegate gets only the lines it acted itself, the rule `trail_by_email` already applies in another person's workspace.

## 4. When MLflow is down, its address, with any password in it, is written to the run's ledger and served to other accounts
`promptpotter/infrastructure/projections/trace_sender.py:104` · minor, introduced

**What happens.** State: TRACE_VIEWERS=mlflow, and the MLflow server is unreachable or times out while a host run sends its trace. Path: the MLflow client raises 'API request to {url} failed with exception ...', where url is built from the whole tracking address -> fault_line keeps its first 300 characters (trace_sender.py:104) -> _raise (134-136) -> LedgerIndex.shielded files a `derived_file_stale` warning on the run's ledger -> GET /hierarchy/{address}/@ serves it as a label. Outcome: the tracing server's address and the fault text reach every reader of that run for good: a delegate, and, where the run is the exhibit, every signed-in account with Try & learn on. `send-traces` prints the same text.

A password leaks only where the address carries one (https://user:pass@host). That is a likely setup: docs/operations/observability.md says MLflow's own credential variables are read from the process environment, 'never `.env`', so an operator who only has the `.env` puts them in the address. config/settings.py:157 holds that address as a plain str, while the Langfuse keys beside it are SecretStr.

**What the second reader found.** PromptPotter's half was run, with MLflow's exception stood in because the package is not installed: (reviewer's scratch) snip/d_mlflow.py with MLFLOW_TRACKING_URI=https://ops:s3cr3t-pass@mlflow.example. The run's ledger then holds a derived_file_stale line with the full address and password, and GET /api/v1/hierarchy/{address}/@ serves it to the host and to another account following the exhibit. MLflow's half was read, not run: lines quoted by a fetch of the v3.19.0 source. utils/credentials.py passes host=store_uri unchanged, utils/rest_utils.py::http_request raises MlflowException(f"API request to {url} failed with exception {e}"), and MlflowException has no status_code, so fault_line's one redaction does not apply. Scope: a password leaks only where the operator put it in the URI, which nothing refuses but docs/operations/observability.md:12 steers away from (it names the client's own variables). Otherwise it is the server's address alone. The other accounts shown to read it are followers of that run as the exhibit campaign. The base sent no traces.

**A fix it proposes.** In `fault_line`, name a viewer client's own exception by its class (and HTTP status) only, as its docstring already argues for response headers. Hold `MLFLOW_TRACKING_URI` as a `SecretStr`, like the Langfuse keys.

## 5. The host's first web sign-in during a terminal run strands the terminal's campaigns, and following the notice's advice cannot fix it
`promptpotter/application/browser_sign_in.py:133` · minor, pre_existing

**What happens.** State: a fresh box where the operator started a campaign from the terminal (tenant `default`) and signs in on the web for the first time while it still runs. Path: claim_box refuses with 'a run holds a cycle under ...: pause it or let it end, then sign in' (browser_sign_in.py:45), but the same sign-in goes on, and `arrive(signing_in=True)` creates projects/<user_id> (account.py:165-166). Outcome: from then on the web and the plain terminal both resolve that new, empty account, and the running campaign vanishes from both listings. When the run has ended and the operator signs in again as told, claim_default refuses with 'both ... exist: merge or remove one' (accounts.py:63), and no verb merges two workspaces. The campaigns stay under default/, reachable only with `--tenant default`, which neither message says, until files are moved by hand. The base has the same path.

**What the second reader found.** Ran (reviewer's scratch) v1/g3_claim.py. First host sign-in while a terminal run holds a cycle: it succeeds and rings 'a run holds a cycle under ...default: pause it or let it end, then sign in', and the terminal now resolves the new account and lists no campaigns. After the run ended and the host signed in again as told, the claim was refused again, now with 'both ... exist: merge or remove one, then sign in'. The first sign-in had already opened the account and made its directory (browser_sign_in.py:128-133), which accounts.py::claim_default then refuses on. So the first notice's advice cannot work, and access-model.md:52's 'so the next sign-in asks again' is false here. The title's second half is too strong: the second notice's advice can work. After I removed the new account's directory (only user.json and consent.jsonl, with their lock and stamp files), a third sign-in claimed the tree and the campaigns were listed again. Nothing is lost by itself, and by reading, `--tenant default` still reaches the campaigns meanwhile. Removing the other directory the notice offers would delete them. pre_existing rests on reading 60157bdea, not running it: sign_in_oidc has the same order there (claim refused, ring, sign_in) and claim_default the same check.

**A fix it proposes.** In `sign_in_oidc`, refuse the host's sign-in while its claim is refused for a held cycle, opening no account and making no directory, so the sign-in after the run ends still claims the terminal's tree.

**Ruled:** refuse that sign-in, opening nothing, with the notice's own words. No merge of two trees.
