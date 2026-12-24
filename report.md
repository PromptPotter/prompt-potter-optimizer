# hp1 · a comparison states its whole price and its seed

Base `17b139f02` (`arc/ln23`); `origin/main` last commit Fri Dec 18 12:00:05 2026 +0100. Tip `arc/hp1` `fab6641`, three commits.

**Rows**
- R16 *The roots' expected price leaves passes out*: closed, `a57ba75`. `_root_price`, `_bench_passes`, `_verify_cells` and `priced_on_floor` are gone; `head_to_head_price.py::_Passes` is the one list the expected price, the "at most" and the L4 estimate read. What only the run can price is named, under `≥`.
- R35 *A held-out start cannot state the seed its searches drew on*: closed, `9f47c81`. `MintCampaignPayload.run_seed`, laid beside the split; `--set config.run_seed=N` on a dataset name; REST, MCP, preview and `embedded_run.run_roots` take it off the payload. A check-in's draft already held it; the webapp's start form shows no split, so no seed. Searches on several seeds send none and are refused in words, as before.
- Sweep of the comparison view: `fab6641`. The table of absent verdicts (it borrowed a paired reading's states and mirrored to a webapp that read none) and the root's origin pass (unread) are gone.

**Same shape, closed too:** the price also left out the origin-panel cells a round buys after it elects (`runner/measure.py::measure_overlap`), found by the proof.

**Proof** (offline scratch scripts, no paid call)
- Price, potter and capo, one round, a judge, `origin_replicates` 3. Bill without judge calls: potter $0.312, capo $0.193.
  - Base: `80 + 20` $0.200, `44 + 20` $0.129, Total $0.329, nothing named.
  - Tip: `94 + 62` ≥$0.312, `58 + 62` ≥$0.241, "Total ≥$0.553, not counting graders' calls, the fresh check of a pick at full marks".
  - "At most", same at both: with the judge "Unpriced: a model grades its answers, and nothing bounds a grader's call…"; without, $2003.16. Capo reads high: its origin stood, and the price takes each round to elect a new pick.
- Seed, potter and capo on `run_seed: 2`, no rows held out, joined.
  - Base: 1 act; "Its start is refused: the prompt this starts from quotes 1 example row(s) this split keeps outside its demo pool…".
  - Tip: 2 acts, the first ending `--set config.run_seed=2. It costs at most $2.70`; carried, both roots ran on seed 2 and the answer became a verdict.
- Sweep: verdict, line, notes and guards over one root, a pair, a pair beside an ungraded root, and all three joined: identical at base and tip, ids aside.
- Gate `--py --web --against 17b139f02`: 32 checks green; `equals-main` unmoved on every leg. `--digests`: identical at base and tip.

**Lines:** `promptpotter/` +223 / -225 (net -2; ledger 111706 → 111704). `test_lines` 16841 → 16841, `test_facts` 230 → 230; no test added.
**Keys:** the landing key moves (`mint-campaign` gains a field). No shipped default, prompt text or model moves.

**Shared files, the defs touched:** `commands/launching.py::_mint_layers` (cl1's); `views/render/answers.py::_roots_price`; `command_payloads.py::MintCampaignPayload`; `cli/commands/launch.py::_named_mint` and `_SEED`; `cli/main.py`'s `new` row.

**Decided in-run:** `RootPrice.bench_cells` is `pass_cells`, since it now holds replicates too, and `left_out` is new. One CHANGELOG line covers the price; it went in with the seed's commit.

**Proposals from the sweep** (each moves a served field, so none is built; line counts are estimates)
- `HeadToHead.verdict`: no screen reads it; `verdict_line` says it. Its one reader is an invariant in `tests/journeys/served_leg.py`. About 3 lines.
- `RootPrice.rounds_basis` says only whether `usd` is null; the terminal's table alone reads it. About 3 lines.
- `serial_s` (a root's and the total's): the terminal alone prints it. About 8 lines.
- `HeadToHeadRow.purpose`: no screen reads it; it labels a run by kind. About 2 lines.

**Rows to file:** none.
