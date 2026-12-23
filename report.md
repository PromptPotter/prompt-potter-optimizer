# lf1: a run's ledger reaches Langfuse and MLflow

**Heavy tree:** the lock adds 21 packages and moves none. `mlflow-skinny` 3.19.0 brings databricks-sdk, google-auth, gitpython, sqlparse and the OpenTelemetry SDK with protobuf; `langfuse` 5.3.0 brings backoff, wrapt and the OTLP exporters. Only `[observability]` installs them, never `[all]`. pip-audit: no known vulnerability.

**LEAN target missed:** 908 lines in four new modules against the old 893. Counted without blanks, comments and docstrings: 706 against 756.

**Owed to you:** a real Langfuse and a real MLflow server. The five commands are in `docs/operations/observability.md`; I have not run them.

- **Commit:** `arc/lf1` c6307b51e, on `origin/arc/nm1` (14f1f3371), so nm1 lands first. `promptpotter/` +938 / -0, tests 0. `test_lines` 16733 → 16733, `test_facts` 226 → 226. No fact added.
- **Gate** `--py --web --against 14f1f3371`: 32 checks green, no offline leg moved. Five capo legs (gated, interrupted, interrupted-twice and the two `/new`) print only the derived comparison, also unmoved. Digests and the landing key are unchanged. No wipe.
- **Settings, for the website:** `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_HOST`, `MLFLOW_TRACKING_URI`.
- **Host only:** `trace_sender.py::may_leave`, asked in `send_run`, the one door for live and finished runs.
- **Raised ceilings:** `settings_env` 32 → 36, `p_record` 12 → 13.

## Proof by hand

A local collector stood in for Langfuse; MLflow wrote a file store. Both equalled the ledger:

| Run | Calls (+ replays) | Cells | Tokens in / out | Cell scores | Cost |
|---|---|---|---|---|---|
| live potter | 349 | 340 | 247868 / 153194 | 1700 | $0.001620 |
| finished L4 | 516 (+669) | 1150 | 350764 / 223144 | 4579 | $0.010080 |

- Run killed with 106 of 163 calls sent: `send-traces` sent the rest, none twice. Killing `send-traces` itself: same.
- Collector down mid-run: one warning, then it caught up by itself.
- Viewer never up, never answering, or the extra missing: the run finishes with one warning per viewer. One that never answers holds the run's end 10 s.

## Decided in the run

- New terminal-only verb `send-traces [--campaign]` for finished runs.
- MLflow's client reports its use to its makers; we turn that off.
- A call that could belong to several cells stands under its candidate, marked unknown.
- Langfuse scores go as a list, which needs a recent server. MLflow spans use the client's private `_upload_trace_data`, hence the `<3.20` pin.
- Roadmap § MLflow interop: steps 1 (opt-in) and 5 (cells as traces) closed; the real-server check is the new step 1.

## Rows closed

None.

## Rows to file

None.

## Symptoms

- `domain/records/llm_calls.py`, `domain/records/money.py`: an `LLMCallRecord` and its `token_usage` line share no id, so a reader pairs them by tokens and seconds. Suspected root: one call is filed as two unlinked records.
