# Decisions

Each entry is a boundary and why it sits there. Paths are under `promptpotter/` unless they start with `scripts/`.

## 0001 — M12 control plane

- **The wire is declared, never handwritten.** Payload and served models generate the OpenAPI document the app serves at `/docs` and the browser's types; a command or event kind declares its model before its handler lands.
- **Commands are records on one account log, never a second pipeline.** `application/commands/dispatcher.py::CommandDispatcher` files every `CommandRecord` under the subject it addressed, whichever door sent it; a cycle ledger keeps what happened, never what was asked, so no ledger move or delete reaches a command. `applied` is acked only when the effect happened; a client believes only acks.
- **Outbound frames have no writer.** SSE tails the on-disk ledger; identity scope rides the ledger's path, never a per-record `tenant_id`. A frame carries no record body: only the leading snapshot carries one (the served dashboard), so the outbound contract is the served shapes', never every record arm's.

## 0002 — Identity foundation

- **Federate; never own a credential.** Sign-in is OIDC to outside providers; the hashed `(issuer, subject)` is the only identity persisted. No Python auth library: the client is small and ours.
- **A session cookie is an opaque server-side id, never a JWT.** An ID token never leaves `presentation/api/middleware/` and `infrastructure/identity/`.
- **`shared/identity.py::IdentityContext` is the sole carrier past the seam**; no tenant is read from a header or an argument. A new identity-bearing ingress first amends [`architecture.md`](architecture.md) § Identity.

## 0003 — Spend and tenancy

- **Spend rides the per-cycle ledger, and the account is charged at the same send**: a cycle's ledger is run data and goes with its run, an account's bill does not. The run's spend book admits every paid send before it goes out, admitted or refused, never queued.
- **`cost_usd` is provider-reported or nothing.** A call no provider priced is priced at our rate table, or on OpenRouter at the serving host's row of the listing its admission read, labelled by who priced it (`domain/records/money.py::CallPrice`); every ceiling counts it and no surface calls it spent. A call nothing prices stays held at its bound.
- **One host-wallet gate: the host coupon.** It bounds what the box's keys pay for a sign-in (one Google or GitHub account) over its life, and deleting the account does not refill it; past it the account sends on its own key. What is left is a fold of charges by payer, never a counter. **Why lifetime, not daily:** a resetting cap is unbounded given patience.
- **One rule names who pays a send:** `infrastructure/llm/wallet.py::paying_key` — the account's own key, else the box's, else none; `infrastructure/llm/registry.py::get_llm_client`'s one caller is `infrastructure/llm/wallet.py::keyed_client`, below the connectors so a cell's own sends (terminus-2's) go through it, and a library's send (a DSPy LM, an installed agent's container) is handed `infrastructure/llm/wallet.py::sending_key`'s key, so no send reads the process environment. A connector declares whether a rate prices its cells (`cells_priced`), and its cells' payer is that rule's too (`infrastructure/llm/wallet.py::cells_paid_by`: a cell that keys its own sends pays per provider, any other the box's keys); and `domain/money_admit.py::launch_refusal` refuses a launch `no_api_key`, then `budget_unenforceable` (a dollar ceiling over unpriced cells), then `host_allowance_exhausted`. <!-- probe: git grep -cE "get_llm_client\(" -- promptpotter/*.py <= 2 -->
- **Admitted whole, or refused; never clamped.** A run runs to what it was admitted at, and a run in flight holds its reserve against the next admission.
- **The money axes are the campaign's**, so its live cycles share one ceiling; `rounds` and `wall_clock_s` are not money and are not shared.
- **Each spend door reads the book for itself; no read is shared across a send's doors.** A send passes 6.2 doors (`fits` 3.2, `exhausted` 1.8, `hold` 1), with bills landing between them: 17.7 reads of the account's money a send, 12.5 with each door folded to one, for 62 lines more. The whole cost is 0.18 s of a `line` build on Linux, and one read shared by the doors would miss another process restating the reserve.
- **Deleting data never un-spends it.** Every cycle destroyer banks its spend before its rows go, and a deleted account that used its coupon leaves a scrambled fingerprint of it and how much it used, which its sign-in's next account opens on.

## 0004 — Operator admin channels

- **A privileged identity or deployment mutation is never an inbound public route.** It goes through an operator-admin channel: an in-zone process reaching an untrusted message channel outbound only, authenticating the operator in depth, auditing to the identity zone. **Why:** the blocklist gates authentication itself; an inbound endpoint puts that on the public surface with its credential in a third-party cloud.
- **An external orchestrator that must drive an admin action** sits behind an edge service-token broker plus an app token, never a bare endpoint.

## 0005 — Delegated principals and capability scoping

- **Privilege is a capability an identity carries**, not human versus machine: the user's own assistant acts as the user, an external one as an attenuated delegate.
- **Attenuation, never escalation.** A delegate's capabilities are a subset of its delegator's, never the account's keys, checked at grant and at read, one level deep. Grants live in the identity zone, which a delegate cannot write.
- **A delegate carries no spend bound of its own**: its delegator's coupon is its one bound. **Why:** a grant's spend ceiling had no writer, and where set it clamped each launch, never the delegate.
- **Per-channel grants are not offered until channel identity is unspoofable.**
- **One capability seam**, checked at dispatch; denial is 404. Removing a high rung leaves a bounded one: `campaign.step` keeps the bounded controls and launches nothing; `campaign.lookahead` is its own rung because it spends the box's shared rate bucket and taints nothing.
- **Babysit is provenance, not an unlock control.** An overlay edit outside what the line permits at the cycle it forks needs `campaign.babysit`, warns, stamps the fork (as every fork of a line steered outside what its campaign permits is stamped), and caps every answer that cycle files at B: any cycle replays it as a cache hit, and no ruler fits on it (operator, 2026-12-04). **Why:** graded C, every authored arm was paid again in each cycle that measured it.

## 0006 — Embeddable core and extras

- **Core carries what the loop cannot run without; every surface above it is an extra.** Core is measured by reachability from the CLI runner and `application/embedded_run.py`. **Why:** an embedder pays for and must audit every dependency it did not ask for; one distribution, so an embedded adapter lives here and accepts the release coupling.
- **An extra's import is guarded where a non-installer would hit it**, and the guard names the extra.
- **LiteLLM is in no core install**: the providers post over httpx; litellm arrives only behind extras, where it sends nothing of ours. <!-- probe: git grep -cE "import litellm|from litellm" -- promptpotter/*.py == 0 -->

## 0007 — One loop, shared members

- **One loop**: generate, score, critique. A paper preset is a named configuration of it, never a second framework, and states each departure from its paper.
- **A member is shared.** It declares the typed slice of state it reads, so any manifest may name any registered member. A feature built inside one optimizer's package alone is the defect.
- **Variation draws from pools the operator can see and shape**, and a value on a child traces to the entry it came from.
- **A choice with two defensible answers is a knob**; a preset picks the value measured to perform. **Why:** the research question is the comparison between such features under one instrument.

## 0008 — Content is identity

- **A dataset is its content**; its name is a tenant's label. An answer is filed under `(config_key, sample_key)` and the dataset hash, never a position or a name, and names no grader: an LLM grader is a part that sends, its reply kept beside the answer. **Why:** a key naming its grader bought the same answer again for each grader that read it.
- **An individual is `{locus: value}`** over its pipeline's roster (`domain/opt_search_point.py::Locus`); a prompt node declaring no fields is refused at parse. **Optimizer state is a map of typed parts**, and a roster leaving a part open is refused at load.
- **Cross-tenant measurement sharing is a policy, refused by default.** **Why:** a hit tells one account what another ran. A store keyed by what one account holds or decided (labels, the δ ruler) stays the tenant's.

## 0009 — Optimize or compare

- **The purpose is declared on the run and read through one predicate**, never inferred from disk: `domain/campaign.py::RunDeclaration.purpose` is `Optimize | Compare(ruler_version)`; which campaign a root stands in is its line's (`CampaignRootRecord`), never its purpose's. Every mechanism that reads past the run's own declaration states its behaviour under both, beside its code. `campaign_id` stays the address of one root's tree: people type it, the money book that survives a landing spells it, and every word for root is taken; what was wrong was the set sharing its word, and the set is `campaign_name` everywhere, `into` where an act joins it. <!-- probe: git grep -cE "\bcampaigns?: (RootName|str|Collection\[str\])" -- promptpotter/application/evidence/*.py == 0 --> <!-- probe: git grep -cE "\bcampaigns?: (RootName|str|Collection\[str\])" -- promptpotter/application/initialization/*.py == 0 --> <!-- probe: git grep -cE "\bcampaigns?: (RootName|str|Collection\[str\])" -- promptpotter/application/commands/*.py == 0 -->
- **A start fences its roots, and nothing after it moves a fence**: two or more roots are `Compare`; one started into a campaign with a standing `Compare` root is `Compare` at that campaign's version; any other keeps its source's purpose, or is `Optimize` from a dataset (`mint.py::root_purpose`). A copy is its source's declaration whole on the next draw, refused where a default, the floor, the framing or the backend moved since.
- **Fencing withholds; it never biases.** Under control a withheld input is replaced by one paid inside the declaration identically for every arm, or by its cold form, never by an estimate from the arms under test. **Why:** a fenced mechanism left to itself fits on the arms under test, and the parent then wins every round.
- **The individual a race is judged against never shapes the scale it is judged on**: the parent line's rows stay out of the δ fit, and the race's arms enter it jointly after the election, which reads the scale and the rows the race read.
- **The cache is not memory**: replaying a paid cell by content is the same measurement, admitted under both purposes.
- **Anything is editable at any time by whoever's layer reaches it, and every edit is an event in the run's trace.** The host bounds spend, an owner grants a delegate capabilities, and the loop reaches least — an optimizer never searches the route, L4 never reaches the instrument. An edit lands hashed into the declaration or at a recorded round boundary, so the run stays replayable.
- **An act on a controlled arm is admitted as that act's event, and the arm stays, read as not controlled**, through one door that alone reads the purpose. **The arm is the campaign, never a line**, since a fork spends the campaign's one ceiling. **Why:** a refusal on some acts and an exit on others is two doors for one input. <!-- probe: git grep -cE "isinstance\([a-z.]*purpose, Compare\)" -- promptpotter/application/commands/*.py == 0 -->
- **A search draws on another campaign only where its start names which** (`block_pool`'s `active`, empty as shipped), read once, where that start or fork is laid, and filed on its mint, which a copy takes whole; an arm of a comparison and an inner run name none. **Why:** what a run was shown is part of its setup, so the person sets it.
- **Every reading carries its purpose, and a controlled and an uncontrolled reading never share a column.** What graded two campaigns apart serves no verdict; what only searched them apart serves it labelled `not controlled`, never refused ([`verdict-resolution.md`](methods/verdict-resolution.md)).

## 0010 — Every paid pass lean, stoppable, visible

- **No pass scores more than `domain/scoring.py::MAX_PASS_ROWS`**; rows past a short confidence band buy no decision. The held-out pass of an L4 seat's inner run alone scores up to `MAX_SEAT_BENCH_ROWS`, since its lift is the outer run's cell and more rows narrow it (`application/session.py::Launch.max_pass_rows`). A request for more is refused before a cell is sent, never silently cut.
- **Every paid pass stops on the one stop** that pauses a campaign, or on its command's `cancel`, from every entry point; a pause leaves it owed, never faulted, and its cells replay by content (§ 0008). A pass in flight is visible on the campaign, whichever door launched it.

## 0011 — What outlives a release

- **A run a release cannot read stays, marked as old (operator, 2026-12-28), and every survivor stays byte for byte.** A run with one file that does not load is set aside whole, its L4 inner runs with it: listed, deletable, saying so when opened, and giving no number to anything. A survivor says who an account is (its user, its API keys and the terms it agreed to), what it was charged and granted (its charges book and its coupon, and once it is deleted what that coupon paid), what it authored (its own datasets: description, starting prompts, `dataset.yaml`, each data file beside them and the upload a `source:` names), what the install is configured with, who the host is, or what the host told the accounts (its bulletins). A billed number is never erased unasked; a survivor that does not load has a backup or the operator's hand; a cache is content-keyed and paid for; the rest is run data, the box log among it: no account and no money rests on a job's lines, so one that does not load is set aside and begun anew, and today's launch counts with it. **One table names every file**: `infrastructure/data_root.py::KINDS`. A file no row names is a bug in the table, or a kind an older release kept. `land-data` is that table applied.
- **No data is ever migrated (operator, 2026-12-23).** The code reads one shape and names no older one. A root another landing key wrote is read as any other: what loads goes on, and run data that does not is moved as it is, never rewritten. While a job holds spend on such a root no landing reads or stamps it: its run still writes the older code's shapes, so the refusal names the run. A key says that a shape moved, never that a file is unread by it. A release that moves a survivor's shape names the hand edit that keeps it.
- **A landing proves the whole data root loads, then writes it, and nothing rolls back after**, and every process lands the root at its entry, once per record schema, but a verb a deploy runs beside the landing (`land-data`, `deploy-wait`, `deploy-starts`, `offer-extras`): the old code still serves the root until the landing. A survivor that does not load refuses the landing, but an account's dataset, which stays byte for byte and starts nothing until it is edited; so does a file no row names beside an account's own files, which may hold its money under an older name. Any other such file is set aside, never deleted: inside the account that holds it, else at the root's top. Nothing moves while another process on the root may write it. **No paid answer goes without a command that named it**: an entry whose landing would drop a banked answer or a cached reply refuses, naming `land-data`, whose dry run counts them with the dollars they state; only what the archive rebuilds for nothing is dropped unasked. A refusal and a dry run write nothing.
- **The way back is a copy, never a reverse landing.** Every landing that changes the root takes one, belonging to the release the root belonged to, and it stands until a release is healthy whose own copy is of a later release that had been healthy too. For what may be deleted, a release that still answers when the next deploy stops it was healthy: a refused provider key or a silent channel says nothing about the release, and decides the exit code alone. Going back is that copy in the root's place, then its release: the two together, or the older code reads what the newer wrote.

## 0012 — The host is whoever the user talks to

- **PromptPotter serves one surface; a host drives it**, in MCP's shape, in-process to the webapp's assistant and over MCP to any other host. **Why:** a check-in built as a gate in front of the optimizer serves the webapp alone, and two surfaces drift.
- **The origin gate stays the contract**, decided server-side; a host never talks past it.
- **The account's own assistant acts as the user** (§ 0005), is charged like any send (§ 0003), and fires a write only on the user's click. Open work: [`specs/roadmap.md`](specs/roadmap.md) § Host assistant.

## 0013 — Seven pieces on one spine

- **The target is a mechanism, not a module tree.** Commands come in, events are appended to one log per subject, state is a pure fold, workers react, and views project. **Why:** no cut of the directories kept real changes in one place; scored on the feature and fix commits since v0.8.19, the best cut kept about half. A change becomes local when its kind has one recipe (an event, a fold clause, a handler, a view field), not when its boxes are redrawn. Direction of travel: [`specs/backbone-v2.md`](specs/backbone-v2.md).
- **Seven pieces, in their import order: Host, Records, Accounts, Money, Pipelines, Runs and Control.** The layers stay, and a piece is a list of paths across them that the gate states (`scripts/gatehouse/layering.py::_PIECES`); an import against the order is counted and only falls. **Why:** a vertical re-hierarchy moves every file and buys little, since the cut is not the lever; a ladder rank holds several pieces (`domain/` all seven), so a piece cannot be a list of ranks; Records sits second because the archive and the logs are the port every piece files to, the order with the fewest imports against it (2026-12-09).
- **Host is a kernel and a box; its doors are Control's.** The kernel (the home and the install's frozen settings) sits under the account. The box owns launches, workers and the locks that prove a process alive. **Why:** the landing, the worker entry and health decide nothing of their own; as Host's they pulled Host above Money and Runs.
- **Pipelines holds every tunable thing, in one shape:** a user's pipeline and every optimizer, the grading rank and the model-provider port. **Why:** an optimizer's nodes import grading at nearly every edge into Runs, and a model provider is called the way a user's system is.
- **An optimizer is yaml over one library of node kinds; a third party's is a manifest folder in its workspace.** The plugin entry point is for node kinds only. **Why:** a per-optimizer driver is a second loop.
- **Money is one book, behind one send door.** A hold, a charge, a release and a refund are its lines; balance, ceiling and quota are folds. **Why:** "hold" meant three things on three logs, and four clients each settled their own calls.
- **A process is proven dead by the kernel lock its worker held, never by a clock.**
- **Human intervention is positional.** A line counts as babysat from its first human act onward: a cell measured before the act keeps its grade, and a fork inherits the flag only if it is cut after the act.
