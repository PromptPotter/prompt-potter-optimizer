# rt-files: four kept files that nobody reads go (R37)

Base: `a963be2725` on `origin/base/roots6` (`promptpotter/assets/behaviour_keys.json` is not yet rebuilt there: leave that file). Read `briefs/common.md`, `briefs/roots_common.md`, `scripts/CLAUDE.md` if there is one, `tests/CLAUDE.md`, and the `CLAUDE.md` of each folder you touch. The line numbers below were read at this base; check each claim yourself before you cut, with `git grep`, and stop at a piece whose claim is wrong.

**The operator:** "vibecoding a lot of unnecessary growth instead of our dogma of simplification", "performance is our worst bottleneck", "drop tests that we do not strictly require, they should not slow us down".

**The root.** Four things are generated or shipped, and every diff, search, clone and gate carries them, though their one reader is gone or could ask the source itself.

**Links, one commit each, each able to land alone**
1. **The two kept descriptions of the API** (`docs/specs/openapi.generated.json`, `docs/specs/events-asyncapi.generated.json`). The running app serves the same at `/docs` and `/openapi.json`. The event file is read by nothing but its own writer. The API file has two readers, both checks: `scripts/gatehouse/doc_claims.py` needs one type of it, which `CampaignConfig.model_json_schema()` gives; `scripts/complexity_ledger.py` counts served fields nobody reads (`p_served`). Give `p_served` the source that costs the least time in the gate and counts the same rows: show that the number is unchanged. The check that a request refuses unknown keys stays. The browser's types are still generated from the app. `docs/developer/stable-api.md` and `docs/developer/backend-integration.md` name the files: they name `/docs` instead. Whatever else the scripts wrote only for these two goes too.
2. **Price rows of providers no node can name** (`promptpotter/infrastructure/llm/data/rates.json`). A node names one of the hosts in `llm/registry.py::_HOST_KEY_ATTRS`; keep those hosts' rows as they stand, drop the rest. This is the list used before the first download of the full one. Say in the report what is lost: a user's own program on another provider has no price until that download. Prove that no offline leg, test or dataset in the repository reads a dropped row.
3. **Two old n8n workflow exports** (`promptpotter/connectors/resources/optimization-workflow.n8n.json`, `websearch-entity-profiling.n8n.json`), if really no file names them. The n8n connector stays, and so does the packaging pattern where other files need it.
4. **The example answers kept for two browser tests** (`webapp/lib/served-values.generated.ts`, `test-fixtures.ts`, the part of `scripts/build_ts_types.py` and of the offline world that builds them, the `served-values` check). Only `series.test.ts` and `node-config.test.ts` use them, for a few fields: each test states the fields its case reads, typed by the generated types. If one of the two tests holds nothing that would be both silent and unrecoverable, it goes instead; say which and why. The docs that name the check follow.

**Shared files.** Another arc cuts the test suite and touches `scripts/offline_world.py`, `scripts/gatehouse/graph.py`, `scripts/gatehouse/selection.py`, `scripts/offline_run.py`: in those files make the smallest cut that removes your subject, and move nothing. Read `origin/wip/rt-tests` before link 4 and write it so that both lay cleanly.

**Proof.** The package builds and its wheel holds what an install needs (`publish.yml`'s smoke, run by hand where the runner allows). The gate, whole. For link 4 also: gate time before and after on your one machine, three times each.

**Report:** hand-written and generated lines apart, for each link; what is lost, by name; what you found that contradicts this brief.
