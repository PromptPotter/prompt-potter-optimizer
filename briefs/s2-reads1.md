# s2-reads1: Stage-2 move R1, one row per read (cloud · Opus)

`briefs/common.md` and `briefs/bb-shared.md` bind you (BASE `origin/release/next`). Spec:
`briefs/stage2-reads.md` § 5 row **R1**, the concepts in its § 2 that R1 owns, and the rows its § 7 maps
to R1. Its forks are settled:
- a served field no door reads is deleted server-side;
- generated types move with each read landing;
- one `group` read serves head-to-head and the retune ledger, but that is R7's, not yours.

Root: each read kind's facts are spread across the catalogue (`ReadKind`), the router, the CLI's render
names, the admin bot, and per-subject version functions. A read's text has more than one home. N12
already made each command one row (now on your base). Do the same for reads: one row per read holds
every per-read fact, and every surface derives from it. Text lives in `views/render/`.

Owns: R1's file set in § 5, its tests and docs. Running beside you: `bb-fence2` (optimizers, the
contract, `bench/`, `scoring/` row modules, `intelligence/`, `scripts/gate.py`, `scripts/offline_run.py`),
`s2-models` (`infrastructure/llm/`, `data_root.py`, three lines of `pipeline_resolve.py`) and `s2-measure`
(read-only).

No wipe and no re-key. `types.generated.ts` gains the one map § 5 names; regenerate it, never hand-edit.

Done when:
- A test-only read kind needs one row, and the REST route, CLI verb, MCP tool and admin-bot relay pick
  it up.
- No per-read table remains outside the row.
- The full gate is green and equals-main is unmoved.
- The size is reported against § 5's ≈ −350.
