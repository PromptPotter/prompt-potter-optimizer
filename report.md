# nx-paper: a result is taken, and any pipeline can be brought

Base `f898891` (`base/roots84`). `origin/main` is `25fa343`, Mon Dec 28 15:51:58 2026 +0100. Paper only: read, not run. Line counts are estimates of hand-written lines (Python + page), not measurements.

## The answer

1. **The four steps are three mechanisms, and two of those already stand.** The *offer* (an ended run asks, nothing waits) carries the final test and will carry the take. The *hold* (a live job waits for typed content) carries the arms gate and will carry every filled step. The third is the *key entry*. Many pipelines under one purse is a level in the existing hold tree plus a list of offers.
2. **A take is one line in the dataset's own account log**, holding a whole `CycleStart`. It must not rewrite `origin.yaml` or `dataset.yaml`: that would stop every standing campaign of the dataset from resuming.
3. **First step a person feels:** the finished run asks "Take it?" with the lift, the price ratio and the text. The sentence's numbers are already measured; it needs one command and one log.
4. **Build (a), then (c) for the step that has it today. Build (b) when someone wants to connect a pipeline on a box they do not run. Leave (d)** until one account has two pipelines connected.

## 1. The steps

### (a) `take`, and the price in a pipeline's reply

**Stands.**
- The start as a value: `lineage.py::CycleStart` (prompts, config, `came_from`, `written`), made from any candidate by `pipeline_resolve.py::run_start(..., root=True).whole`. A new campaign can already start from a candidate (`new --root LABEL:from=ADDRESS`; the page's Duplicate for a campaign's own start).
- The question's place: `hierarchy.py::FinalTestOffer(said, acts)`, built by `hierarchy_listing.py::_final_test`, drawn by `RunMasthead.tsx`.
- "8 more right": `BenchScore.vs_origin`, with `gained` and `lost`. Which rows: `evidence/comparison.py::PairwiseComparison`. Who wrote which line: `Variation.by`.
- "1.4 times the price": `round_ending.py::RunGoal.taken` over the rows both answered, worded by `Taken.said`. Today only the search's election reads it, never the held-out rows.
- The text to hand over: `cycle-export` (`views/render/export.py::export_file`).
- A backend's own price: `/matches` replies carry `step_tokens.cost_usd`. `n8n.py::_harness_reply` keeps only the answer.

**Adds.**
- `take <address>` and `take <dataset> --origin` (the authored start again), one `CommandKind` row and one payload.
- One log `taken.jsonl` beside `added.jsonl`, one row in `data_root.py::KINDS` (a survivor). A line: the `CycleStart` whole, command id, by, at. The last line stands.
- One read of it where a campaign is minted and names no `from`: it begins on the taken start, filed on its own mint like any other.
- The take question in the offer, after the test is run. A run that did not beat its start asks nothing. A run whose test was skipped asks nothing either, but the command still accepts its address: the person chose without unseen evidence, and the line says so.
- n8n: an optional `cost_usd` in the reply. Absent stays unknown, and then the sentence has no price half.

**Two traps.** (i) `RunStart.whole` carries no config: a root's model and settings are laid by `mint.py::root_lay` off the source campaign. The taken line must state them, or it takes the prompt and drops the model. (ii) `mint.py::_read_before` opens the source campaign, so a taken start would fail once that campaign is deleted. The read questions must come from the account's `questions-read.jsonl`, or the line must hold them.

**Takes out.** The name `FinalTestOffer` (becomes `Offer`).
**Lines.** About +230 −20; n8n's price about +15.
**Owns.** `command_kinds.py`, `command_payloads.py`, `tenant_dataset_store.py`, `data_root.py`, `mint.py`, `hierarchy.py`, `hierarchy_listing.py`, `bench.py`, `campaign_acts.py`, `RunMasthead.tsx`; n8n's part `connectors/n8n.py`.

### (b) A pipeline's address and secret in one key entry

**Stands.** The account's sealed keys (`wallet_store.py::TenantApiKeyStore`, `SetApiKeyPayload`, id `provider/name`, `AccountKeysTab.tsx`). Addresses are the install's alone (`connectors/protocol.py::Endpoint`), chosen by the dataset's `pipeline.endpoint`.
**Adds.** An `address` on the held key (`n8n/invoices`); the dataset names the entry. The rule that a secret goes nowhere but where its owner aimed it holds, because both are entered in one act and neither can be changed alone. Such an entry is never listed as a payer of model calls. A check-in path for n8n (only `direct` has an `upload_chain` today). An outbound guard: https only, each resolved address checked on every redirect, a size cap. The assistant's fetch by link needs the same guard (roadmap § Host assistant), so it is one function.
**Takes out.** The n8n settings block, its endpoints and its one box-wide secret, if the terminal's account uses the same entry. TermNorm's stays: it is the install's own backend.
**Lines.** About +260 −45.
**Owns.** `wallet_store.py`, `account_holdings.py`, `protocol.py`, `n8n.py`, `settings.py`, `infrastructure/backend.py`, `preflight.py`, `AccountKeysTab.tsx`.

### (c) Who fills an optimizer's step

**Stands.** `optimization.arm_gate` (`off`, `review`, `author`), the record `ArmsGate`, `command_reading.py::ArmsHold`, `host_surface.py::HostHold`, `submit-arms`. The design is confirmed (roadmap § Seats).
**Adds.** `seat` on a node, and one answer command keyed by the hold, its content read by that node's own output schema.
**Takes out.** `arm_gate`, its literal, its config key, and `submit-arms` as a special command. 68 lines of the package name one of these today.
**Lines.** About +130 −150 for the generator alone, the only step anyone fills by hand now. `agent` is not in this: it is a new tool loop, and belongs to the chat.
**Owns.** `campaign_config.py`, `optimizer_manifest.py`, `optimizer_contract.py`, `runner/round.py`, `run_state.py`, `phases.py`, `command_reading.py`, `host_surface.py`, `cycle_acts.py`. Shares `command_kinds.py` and `command_payloads.py` with (a), so they run one after the other.

### (d) Many pipelines, one purse

**Stands.** `ChargeBook`'s tree of holds, the account's queue of launches (`JobRegistry.promote`), one act minting up to 16 roots of one dataset.
**Adds.** One press that files N ordinary mints under one parent hold, and a list of their offers. No run is shared, no budget is split inside a run.
**Takes out.** From the plan, not the code: roadmap's `publish` write-back and its separate ledger of per-target changes. The takes are that ledger.
**Lines.** About +300 −0. **Owns.** `money_admit.py`, `money.py`, `launching.py`, the listing.

### What a person sees at each door

| | Terminal | Skill | Embedded | REST / MCP | Page |
|---|---|---|---|---|---|
| (a) | the ended run prints the question and `take <address>` | Claude asks "take it?" and files the yes | the result carries the offer; `take` is a call | the offer on the cycle; `POST /commands/take` | the question where the final test's stands, a Take button, the text to copy |
| (b) | asks for address and secret, never as arguments | names the entry, never sees the secret | passes the entry's name | the browser session alone sets it | one form: name, address, secret |
| (c) | prints the hold and its answer command | Claude writes the answer | a callback in the node's schema | the hold; one answer command | the hold with its drafts, as an answerable form |
| (d) | `new` with several datasets and one limit | "retune them all for $20" | a list of datasets | one mint command, several datasets | ticks in the dataset list, then the offers |

### Order

(a) → (c, generator only) → (b) → (d). (a) is first because (d) is a list of takes and (b) has nothing to give back without one. (c) depends on none of the others; it goes second because it removes about as much as it adds. n8n's price is small enough to ride with (a), or with (b), which rewrites that file anyway.

## 2. One shape

- **A yes is a line in the dataset's own account log**, and the command log records who pressed. The command log cannot be the only home: it is reset with the run data. `edit-rows` made the same choice for `added.jsonl`, and a campaign already started keeps what it drew. A take behaves the same.
- **A dataset's own start today** is laid by `prompts.py::starting_point`: the backend's served prompt, then `origin.yaml`, then the campaign's own `CycleStart`. Model and settings come from `dataset.yaml`.
- **Is taking just writing it with an author? In meaning yes, in place no.** Those files are read live, and `mint.py` compares the root's content hash on resume (`ConfigDriftError`). Writing them would refuse the resume of every campaign of that dataset, the one just taken from included. A shipped dataset's files cannot be written at all, and the file credits every line to "dataset", so who wrote what would be lost. The log avoids all three.
- **Is (c) the final test's question? No.** The final test is asked by an *ended* run: no process, slot or money is held, it never expires, and ordinary commands answer it. A filled step is asked by a *live* run: it holds its slot and reserve, the answer is content in a schema, and it ends with its process. Merging them would give an ended run a process or a live one none. They share only how they are drawn (`Said`, `Act`), and that is already one thing.
- **Take and final test are one mechanism** (the offer: test it, then take it). **Every filled step and the arms gate are one mechanism** (the hold). **(d) is no mechanism**, only many offers under one hold of money.

## 3. Reasons against

- **Nobody has pressed (b) or (d).** Together they are over 500 of the roughly 900 added lines. (b) also makes the box dial addresses its users type, which it does not do today and must then guard forever.
- **A price reported by the pipeline is not a limit.** It can fill the sentence "1.4 times the price". It cannot enforce "works inside your limit" before a request goes out, because nothing bounds that request. A dollar limit on an n8n pipeline stays refused until its owner states a most-per-answer. Until then the limit is rounds and time.
- **The taken start moves the zero.** The next run's "8 more right" is against what was taken, not the first origin. Each sentence must name what it is over, and gains of successive runs must never be added up.
- **A take can go stale.** If the pipeline's prompts change shape, the taken start may name a node that is gone. The next start must refuse and name both ways out: take again, or go back to the origin.
- **Smallest first step:** the question and the text, on runs that already end with a tested winner. If even the log is too much, the same line can offer "Start the next run from this", which works today; but then nothing is remembered.
- **Leave out:** `publish`, a ledger of changes beside the takes, a picker for taking single lines (a mix nobody measured), the `agent` seat, seats for L2 and L3, a schedule or a "new model" watcher, taking without a press, and one budget divided among pipelines by an allocator.

## 4. Questions for the operator

1. **May a yes be given on a run whose final test was skipped?** Recommended: yes by command, never offered, and the line says "not tested on unseen rows". The other way: refuse until the test is run.
2. **Does a take apply to every new campaign of the dataset?** Recommended: yes, for your account only, unless the start names another; comparisons too, with the start named on each root. The other way: comparisons always begin on the authored origin.
3. **May the hosted box call an address a user types?** Recommended: not yet; (b) first for a self-hosted install, and for hosted users only behind the outbound guard. The alternative is roadmap's R2, where the user's side fetches the work and the box dials nothing.
4. **Does `publish` leave the roadmap?** Recommended: yes. "Nothing is ever written into your systems" and "writes back through a connector's declared `publish`" cannot both stand.

## For the collector

- **Decided in-run:** the log over the file; the offer and the hold kept apart; (c) before (b); the new log's record is not called `Taken`, since `round_ending.py::Taken` already means what an arm cost.
- **Rows to file:** none; `docs/specs/roadmap.md` line 15 and its "Retune's `publish` and its ledger" wait on question 4.
- **To verify when (a) is built:** that `questions-read.jsonl` alone covers `_read_before`, and that a held-out `Taken` pairs only rows both arms answered with a known price.
- **Not done:** no code, no tests, no gate run, no paid call.
