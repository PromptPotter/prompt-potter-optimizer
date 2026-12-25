# Observability

The cycle ledger is the trace; a viewer you already use can receive a copy of it (§ Langfuse and MLflow). Phase events (`domain/phases.py::CampaignPhase`, and each optimizer's own on `LlmNode.phase` — potter's `escalation.py::PotterPhase`) emit `enter`/`exit` pairs into the cycle ledger; each optimizer call carries its rendered prompt, output and token counts. 

## Langfuse and MLflow

Off by default. **`TRACE_VIEWERS` is the one switch** (`langfuse`, `mlflow` or both, comma-separated), in the environment or `.env`, at every entry point alike: keys and addresses alone send nothing. The clients are the `observability` extra (`pip install "promptpotter[observability]"`), in no other extra.

| Named | Needs, no address assumed | Also read |
|---|---|---|
| `langfuse` | `LANGFUSE_HOST` (the cloud is `https://cloud.langfuse.com`), `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` | |
| `mlflow` | `MLFLOW_TRACKING_URI` | the client's own variables (`MLFLOW_TRACKING_TOKEN`, …), from the process environment, never `.env` |

- **A named viewer that lacks its package, a key or its address** says so once at the run's start, by name, and the run goes on; `send-traces` says it per viewer.
- **What arrives.** One trace per round (INIT is its own), a session per cycle. Under a round stand its optimizer calls and its candidates, under a candidate its cells, under a cell its model calls; a cell's and a candidate's grades are scores. An L4 inner run stands under the outer cell that asked for it. The tree is `infrastructure/projections/run_trace.py::traces_of`, folded off the ledger.
- **Prompts, queries, expected answers and replies leave with it**, to whatever server you name.
- **Out only.** Nothing is read back, no prompt is registered, and no run starts from there.
- **What the ledger does not know is said unknown, never zero.** A call no bill priced has no cost, every step above it says how many such calls it holds (`calls_of_unknown_cost`), since a viewer's own sum leaves them out, and an MLflow trace holding one states no total. A replayed answer says so, costs nothing and stays out of the token totals. A call sent for a cell the round never took stands under its candidate, naming the cell.
- **Only the host account's runs leave** an install serving several, refused at the one door every trace takes (`infrastructure/projections/trace_sender.py::may_leave`).
- **A viewer that is down never slows or fails a run.** A round is sent on its own thread as the next one opens; the run's end waits at most 10 s for each viewer. The readout and the check desk say it once, by the client's error class or HTTP status and never its own text, which can hold the address: the server's log and your terminal say that, the address's user part taken out. The next round, the next run of that cycle or `send-traces` sends the rest.
- **Nothing is lost or doubled.** Each viewer's place in each ledger is kept, and every id is minted from a line's place in it, so a round sent again replaces itself.
- **A finished run**: `python -m promptpotter send-traces` sends what the viewers lack of every campaign, `--campaign <id>` of one.
- MLflow's client reports its own use to its makers; we turn that off unless you set `MLFLOW_DISABLE_TELEMETRY` yourself. A `file:` store also needs `MLFLOW_ALLOW_FILE_STORE=true` in the environment.

To try both on localhost with a run you already have (the MLflow server takes a terminal of its own; then open `http://localhost:3000`, signing in as `me@localhost.dev` / `local-only`, and `http://localhost:5000`):

```bash
pip install "promptpotter[observability]"
git clone --depth 1 https://github.com/langfuse/langfuse ../langfuse
LANGFUSE_INIT_ORG_ID=local LANGFUSE_INIT_PROJECT_ID=local LANGFUSE_INIT_PROJECT_PUBLIC_KEY=pk-lf-local LANGFUSE_INIT_PROJECT_SECRET_KEY=sk-lf-local LANGFUSE_INIT_USER_EMAIL=me@localhost.dev LANGFUSE_INIT_USER_PASSWORD=local-only docker compose -f ../langfuse/docker-compose.yml up -d
uvx mlflow server --port 5000
TRACE_VIEWERS=langfuse,mlflow LANGFUSE_HOST=http://localhost:3000 LANGFUSE_PUBLIC_KEY=pk-lf-local LANGFUSE_SECRET_KEY=sk-lf-local MLFLOW_TRACKING_URI=http://localhost:5000 python -m promptpotter send-traces
```

## The wall clock, and where the claim stops

The `cycle_final` record's `final.wall_clock` is folded from the ledger at finalize (`cycle_state.py::wall_clock_of`) and banked, since its source records are compactable; the readout prints it at the end (`render/phase.py::render_cycle_final`). **A resumed cycle's clock is its LAST launch's**, so a quoted clock is an unbroken run. **A campaign's clock is its line's `launch_clock` records** (`application/bench/line.py::line_launches`); `domain/campaign.py::worked_seconds` sums them less the time a gate waited on a human and unworked time — the number a head-to-head prices a lift in. A launch's clock is also a budget axis (`Budget.wall_clock_s`), afresh each launch.

**Two denominators, not interchangeable.** `phase_s` is CLOCK by phase — the legs sum to `elapsed_s`, so quote it for a share. `worked_s` is summed CALL time per bucket (`TokenUsageRecord.duration_s`), overshooting the clock under concurrency and excluding replays — quote it for a cost. `unbracketed_call_s` is clock a fresh call held outside every bracket and gate; `unattributed_s` what nothing held; `gate_s` the one HUMAN leg; `unworked_s` seconds cells were not *allowed* to spend, `None` where no cell ran under an envelope. **Publish `ledger open → first improvement`, never `clean machine → first improvement`**: install, image pull and `init_services` precede the ledger.

## Per-sample race stream

An eliminator emits a `race_standing` per candidate naming its manifest `member` (potter's `pobb`):

| Channel | Path |
|---|---|
| Run readout | `readout.log` (and stdout for the CLI or a `readout_sink`) — one line per decision-grade reading |
| Canonical replay | the ledger's `RaceStandingRecord`s |

## Display convention — `⚠ … ↳`

Optimizer findings surface as two lines — the observation in data terms, then the repair or consequence in optimizer terms; a finding without a `↳` is a bug.

```
⚠ llm_only.model = 'gpt-4o' ∉ [openai/gpt-oss-20b]
  ↳ scored 0 (no backend call); the next l1_generate reads it in l1_failures
```

The structured finding goes to the round's audit, folded off the ledger (`domain/cycle_state.py::CycleState.audit`); per-sample annotation order is `application/views/render/sample.py::fmt_query_result`'s.

## Reading what L2 wrote

`rounds/round_NNNN.json::optimizer_state.slices.l2_memory.steer.l1_generate.config` is everything L2 moved; a fire that changed nothing there bought nothing. The rendered L2 prompt and parsed answer are `nodes.l2_context` in the round's audit twin, served at `/cycles/{address}/rounds/{round_num}/audit` (`application/cycle_reads.py::round_audit`). `task_context` is operator-authored. Deep dive: [`../concepts/dispatch-hub.md`](../concepts/dispatch-hub.md).
