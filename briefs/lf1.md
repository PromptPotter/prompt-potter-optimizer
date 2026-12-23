# lf1: a run's trace goes out to Langfuse or MLflow

You are chain **lf1**. Read `common.md` and `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over all.

- **Root:** the ledger is the trace, and nothing carries it to a viewer the operator already uses. `395e016db` removed `infrastructure/tracing/` (893 lines: a translator, a fan-out, two sinks);
  the return it promised, a projection of the ledger, was never built. The operator asked for it on 2026-12-23. **Model: Opus. BASE: `14f1f3371`** (`origin/arc/nm1`):
  `git checkout -B arc/lf1 14f1f3371`. It lands after the freeze: move no behaviour key, treatment, request or decision.
- **Scope: out only.** Traces, scores, tokens and costs leave; nothing is read back, no prompt is registered, no run is started from outside. The ledger stays the record.
- **The shape:** one projection over the typed ledger records gives one neutral tree: a run, its rounds, its candidates, each model call with its prompt, reply, tokens, cost and the model
  that answered, and the scores. Two thin writers send that tree, one per service. No second event vocabulary, no hook in the run loop, no buffer the ledger does not already hold. It reads
  the ledger as the live streams do, and remembers how far it sent, so a pause, a crash or a resume neither loses nor doubles a call. A finished run can be sent afterwards by the same code.
- **Honest numbers:** what the ledger does not know is left out or said unknown, never zero. A replayed answer says it was replayed and costs nothing. An inner run sits under its outer row.
- **On and off:** off by default, no flag of our own. Langfuse is on when `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` are set (`LANGFUSE_HOST` optional); MLflow when `MLFLOW_TRACKING_URI`
  is. Settings only, read where the other settings are, so all five entry points have it alike.
- **Whose data:** on an install that serves several accounts, only the host account's runs leave. Another account's rows never reach the operator's Langfuse. State where that is enforced.
- **A viewer that is down never stops, slows or fails a run.** It is said once in the run's readout and on the check desk's existing notices, and sending catches up later.
- **Packages:** the extra `observability` = `langfuse` + `mlflow-skinny`, both approved by the operator, imported only when on. Nothing else is added. `uv lock` moves only their entries: print the
  packages it adds. If either pulls a heavy tree, or an advisory stands on it, say so at the top of the report.
- **Prove by hand:** an offline run sent to a local HTTP collector standing in for Langfuse, and to an MLflow file store; print the tree each received beside the run's own totals (calls, tokens,
  cost, scores equal). Kill the sender halfway and resume; take the collector down and bring it back. A real Langfuse and a real MLflow server are owed to the operator: write the five
  commands that try it on localhost, in `docs/operations/observability.md`.
- **Facts:** none, unless a silent loss is reachable no other fact reaches. **LEAN:** well under the 893 lines that left; say the count. Name in the report every setting name, for the website.
- **Docs:** `observability.md`, README's list, CHANGELOG, roadmap § MLflow interop (which steps this closes). Proof: `scripts/gate.py --py --web --against 14f1f3371`, all green.
- Push `wip/lf1`, `arc/lf1`, `out/lf1-report`, under 80 lines. No paid call, no outside service contacted, never `--no-verify`.
