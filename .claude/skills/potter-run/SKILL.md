---
name: potter-run
description: >-
  Launches (`new` / `resume`), supervises and diagnoses PromptPotter campaigns, and onboards a new
  dataset. Fires on "/potter-run", "start a campaign", "run promptpotter-self", "resume", "watch
  it", "how's the run", "why did round N do that", a dataset named to optimize, or a campaign
  already in flight that needs supervising.
model: opus
---

# potter-run — launch, supervise, diagnose

**Argument (optional):** a dataset name (the account's `.promptpotter/projects/{tenant}/datasets/` over the
shipped `promptpotter/assets/datasets/`), a raw file path ([onboarding.md](reference/onboarding.md)), or nothing.

## Mode — declare it in the entry line, never ask

- **bug-hunting** (default): the run is an INSTRUMENT; the deliverable is the bug. Signals:
  `promptpotter-self` / `justlogic/d234`, a dirty tree, "why", "what broke". Read past the headline into
  the round's LLM I/O; halt, fix at the root (default: potter's optimizer prompts,
  `promptpotter/assets/optimizers/potter/pipeline.yaml`), relaunch within the autonomy mode.
- **campaign-supervision**: the RESULT is the deliverable. Signals: a tenant dataset, a fresh ingest,
  "just watch it". Report and interpret; touch no prompt, config or code; never kill the run.

## Entry — re-read from disk every time

1. `python -m promptpotter dashboard` (no address: the latest launch) → the LATEST launch only; parallel
   runs: `python -m promptpotter cycles --attached` (`--inside <campaign>::<cycle>` for an L4 inner run's).
2. `python -m promptpotter dashboard <campaign>[::<cycle>]` (the served dashboard, `--json` for
   the body) + newest `rounds/round_NNNN.json`. Trust its `run_phase`, `pause` and `admission` (the verb
   the cycle admits).
3. That cycle's `readout.log` tail.

Then **one line**: `mode · what's live · next action`. Nothing before it. Node I/O:
`GET …/rounds/{n}/audit`. Hand a result on with `export --tier <prompt|chat|report|curl|preset|deploy>`.

| State | Go to |
|---|---|
| A run is in flight | **Supervise** |
| Nothing live, dataset named | **Launch** |
| A finished round named / "why did it do that" | **Read a round** |
| A raw file, a new tenant dataset, or a cold machine | [reference/onboarding.md](reference/onboarding.md) |

## Launch

Who launches is the autonomy mode's call. Never block a foreground shell on a campaign
(`promptpotter-self` is the exception: `/potter-self`). Verbs and flags:
[`persistence-and-state.md`](../../../docs/operations/persistence-and-state.md) and `--help`; a dataset's defaults
are `{dataset}/dataset.yaml::campaign`, never guessed. **A start names its roots**: `new <dataset>
--root LABEL[:from=ADDRESS][,PATH=VALUE…]`, repeated, `--into <campaign>` to join one. One root `from` a
campaign is a copy of it on the next draw; `from` a candidate starts from that candidate; two or more
are one comparison, graded on rows held out by `--set config.dataset_split.bench=N`. `--preview` prints
what a start may cost, an L4 panel's inner runs priced beside its cap, and each root's measured price, or its refusal, at $0. **`edit-campaign <root> --into NAME`** joins a root that already
ran to a campaign at $0 (`null` takes it out, `--label` renames it); `evidence`, a
`--subject` per root, reads the campaign's verdict, or says what it is missing. `pause` is the HALT; a queued launch takes
`cancel-queued <job_id>` (`machine-status` names it). A run sends one call at a time: turn the speed up
(`--lookahead`, `set-sample-lookahead`) only when the person said so for this run, or told you to do it always.

**Every ending states its next verb** (the readout's `cli:` line). **The final test on held-out rows is never
sent unasked**: the ending's `Bench` line says its price, kept aside under the cap, and the command for each answer. Put
the three to the operator (`held-out` runs it, on a comparison root by root; `resume --max-usd` searches
on; `held-out --skip` drops it), and until it ran say the result is not tested on unseen rows. `set-limits` answers the caps as
ARMED, each against its own book (`ArmedCaps`, also `dashboard`'s `caps`): a raise past the account
allowance says `armed $X (asked $Y, allowance)`, and the spend counter is the CAMPAIGN's, cumulative
across resumes and cycles. A hard
kill loses nothing: every query lands in `measurements/cells/{config_key}.jsonl` at once.

## Supervise

Self-firing cadence (~150–270 s), each wake a full reading pass (`/potter-self` § Live-run supervision).

**Check node health before calling a round healthy**: the round's `health` (`grade`, `cause`,
`dominant_node`, `node_failure_rates`) and per-sample `step_statuses`. Cause `evidence_starved`, or one
node dominating the failure rates, makes the measurement noise: HALT — *"Evidence node `{dominant_node}`
is down (failed on {pct}% of samples) — a backend fault, not a prompt problem. Fix the backend and `resume`."*

**A defect visible in the ORIGIN cell is a halt trigger** when it will recur: candidates producing no
measurement (`no_op_variant`, answer-collapse), optimizer calls blowing `max_tokens`, a drifting panel, a
prompt growing every round. Halt, fix the root, relaunch; wave one through only when it is cell-specific,
and say which.

## Read a round

```
ROUND {N} COMPLETE
  Winner:   C{x}/{total} — {acc}% ({delta} vs prev best)
  Layer:    {L1/L2/L3}    Patience: {x}/{max}    Queries: {evaluated}   Cache: {hit_rate}%
CRITIQUE: {2-4 key lines — what failed, what to try next}
NEXT:     {continue L1 / escalate to L2 / etc.}
```

Finished cycle: the stop block of `cycles/<id>/readout.log` (its stop reason is the ledger's terminal `run_phase` record: label, outcome
and next step come from `STOP_REASON_INFO`; compose no other).

**A held potter round is not proof the candidate failed**
([`candidate-elimination.md`](../../../docs/methods/candidate-elimination.md)): a tail of 1s is the difficulty
ORDER, never a surge; the race (buy more?) and `improved` (adopt?) can disagree, neither broken — on
`improved: false` read the final `paired_breakdown` in the ledger's `race_standing` records, report both,
never retune `epsilon`; a `vs_reference` rate on an arm whose `partial_panel` is true is not a standing.

## Style

- **The operator acts on the first line**: a sentence, a compact box, or 3–5 bullets. Interpret; never dump CLI output.
- Configs are the source of truth: `{dataset}/README.md`, `{dataset}/dataset.yaml::campaign` and `::pipeline`
  (CHECK a campaign's `pipeline_overlay` against [`datasets.md`](../../../docs/operations/datasets.md) § The model a
  dataset runs). No parameter tweaks unbidden.
- **Warn only from this allowlist**: on a dataset naming `connector: termnorm`, its `/status` non-200 or
  refused (`TERMNORM_ENDPOINTS` in `.env`, locally `:8000`); the active pointer naming another dataset than requested; recent
  `measurements/cells/{config_key}.jsonl` with empty `predicted` strings.
- A propagated backend 5xx means halt. **A `⚠ rate-limited · <provider>` readout line is told to the operator at
  once**; `✓ … answers again` ends the hold.
- **A run keeps the keys it started on** (`config.keys`: `new --set config.keys.openrouter=openrouter/team`). Stopped
  for its key or a used-up allowance, `resume --keys PLACE=KEY` moves it: say which key, on whose word.
- **Relay a security notice to the operator at once**: the `… has a security flaw …` line `new` and `resume` print
  on entry, with its upgrade line.
- **Never wipe project data without asking**: spell out the full path first.

Stuck-run triage: [`persistence-and-state.md`](../../../docs/operations/persistence-and-state.md) § Diagnosing a live or stuck run.
