# rt-fit: a provider is known before anything is priced

Base: `4df87b587a` on `origin/base/roots46`. Read `briefs/common.md`, `briefs/roots_common.md`, and `promptpotter/application/CLAUDE.md`. Work on `arc/rt-fit`.

**The root.** Whether a call can be sent is asked at five places in five ways, and a start can pass all of them and then fail on its first row. After this chain one place says it, from the registry's own rows, and every door reads it: opening a dataset, a check-in's edit, the price, Start on all five entry points.

**Symptoms, each reproduced on the offline world (`docs/developer/offline-run.md`); reproduce each first, and again after:**
1. A plain prompt accepts `provider: anthropic, model: claude-haiku-4-5`: the check-in is ready, the preview prices it, Start makes the campaign, then every row fails with `Unknown LLM provider` and the run halts as "unhealthy origin". `connectors/direct.py` has no check; `connectors/harbor.py:425` refuses the same thing in words. First ask whether `direct` can simply send there, since the account can hold such a key: if the client needs only a row in a table, that is the better answer. Otherwise refuse by name, before the price.
2. A dataset on `connector: termnorm` with a model and no provider is priced, started, and stops at `no_rate`. `pipeline_resolve.py::task_routes` skips a node without a provider, so `preflight.py::_unpriced_refusal` never sees it. It is refused by name where the others are; no provider is guessed or laid under it.
3. A misspelled provider (`open-router`) is an `AttributeError` out of `llm/registry.py` (`host_key_attr`, `host_key`), on opening the dataset and on the check-in's edit. `account.py::check_provider` has the right sentence: one of the two stays.
4. The advice in `model_unpriced` (`budget: {usd: unbounded, tokens: N}`) is refused again from a check-in, because `preflight.py` reads the campaign config's budget alone. The start's own budget counts, or the sentence says what works.

**Small ones in files you hold anyway:**
5. A goal of `within_s: 0.04` is accepted, rounds to 0 and removes the answer time already set (`domain/draft_edit.py`): a value the field cannot hold is refused. With a composite `fitness` of the person's own, `within_s: 5` is refused as "parts read each other in a ring: fitness -> fitness": the sentence names what the person did.
6. A time cap that is no whole number of minutes drifts (500 s comes back as 499.99999999999994), so the dock offers "Set caps" with nothing typed (`webapp/lib/hooks/useCapDrafts.ts`): seconds are kept as seconds.
7. Sentences that are no longer true: `docs/developer/stable-api.md:100` (the `package` tier is gone) and `:106` (`?at=` is gone), `docs/operations/backend-integration.md:36` (`Connector.payload_bound` is now `sent_spend_bound`), `promptpotter/application/runner/round.py:142` (`_arms_word` is `arms_word`).

**Files another chain holds, touch only the named function:** `application/pipeline_resolve.py` (`task_routes`), `application/hierarchy_listing.py`, `application/pipeline_responses.py`, `domain/command_payloads.py`, `application/datasets/draft_patch.py`, `scripts/offline_run.py`: rt-steer. `application/jobs/launcher/admission.py`, `infrastructure/llm/spend_book.py`, everything about keys (`wallet.py`, `preflight.py`'s sentences on keys): being changed elsewhere; keep your edits there to single lines and list them.

**Size:** more goes than comes. No new test unless a loss would be silent and beyond undoing. No visible control on the page changes; words may, list each.

**Report** (`out/rt-fit-report`, at most 60 lines): per symptom before and after, what went, lines + and −, what stays open.
