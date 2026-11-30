# b10-resolution: a run's budget is run state on its span; the cycle's config is its resolution's (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `98e2c9cc0f`.

**Why.** A running cycle's config has three carriers that drift apart:
- `PreparedRun.campaign_config` (`initialization/open_cycle.py:76`);
- `Cycle.config`, which is set again each round (`runner/loop.py:61–63`);
- `session.bound_resolution.cycle.config`.

Fourteen defs take a session and a `config` beside it. Critique 7 (`.scratch/wave-10/standpoint7.md` § 4.1) and the
§07 row "A fork's session copies its parent's resolution" are this chain's.

**Measured, so do not re-derive** (a per-field probe over all 54 offline legs at `9609a2577`, `sys.monitoring` on each
def's start):
- The ONLY config path that ever differs from `bound_resolution.cycle.config` is `optimization.budget.usd`. It
  differs at 21 of about 107 launches: `Cycle.start`, `_enter_init`, `launch_origin`, `run_preflight_checks`,
  `declare_run_wiring@open_cycle.py:112`, `close_cycle@entry.py:347`, `run_round_loop`, `declare_line_bench@origin.py:146`
  and `@entry.py:136`, and `DifficultyView.open`. It also differs at 84 of `round_bounds`' 455 rounds.
- Equal everywhere: `_description_to_decompose`, `declare_run_wiring@mint.py:669`, `@open_cycle.py:238`
  (`onto_fork`, which now resolves the fork's own cycle) and `close_cycle@entry.py:221` (the rebase).
- So the drift is run state riding config copies. Two copies cause it:
  - `open_cycle.py:102` lays `budget.admitted` onto a copy (`session.span.held = budget` follows at `:110`);
  - `loop.py::round_bounds` returns `budget.over(standing)` and sets it on `cycle.config` (comment: "SET on the
    config every reader holds… a moved cap reads one way").

**Decided.**
- **A run's budget is run state.** The admitted budget and a standing raise ride the run's span: `session.span.held`,
  plus the standing record `round_bounds` reads. Every run-path reader of the budget reads that one place, so a moved
  cap still reads one way. The config keeps its declared budget, and a reader off any run (a draft, a preview,
  `authored.py`, `config_map.py`, `pipeline_responses.py`) still reads the declared one.
- Then every config the 14 defs are handed equals `session.bound_resolution.cycle.config`. Their `config` parameter
  goes, and they read the resolution. Delete:
  - `open_cycle.py:102`'s copy;
  - `round_bounds`' config copy and its set at `loop.py:63`;
  - `PreparedRun.campaign_config` and its writers (`open_cycle.py:140`, `entry.py:260`) and readers (`open_cycle.py:238,348`,
    `entry.py:221,291`). The rebase's overrides are already in the fork's resolution.
  - `Cycle.config`'s second spelling: it reads its session's resolution.
- **The fork row.** `session.py::Launch.bound` stops copying `resolution`, and a bound cycle's resolution is resolved
  for that cycle. `onto_fork`'s rebind then goes. Check `onto_fork`'s kept `bank`, `recorded` and `prompted_by` against
  what a fresh resolve gives the fork, and name any that differ.
- **`select`-beside-`config` pairs** (critique 7 § 2) go where the selection's def now reads the resolution:
  `check_cap_funds_round`, `check_couplings`, `refuse_arm_below_round`, `unpriced_routes`, `route_refusal`,
  `outside_free_tier` and `_arm_price`. `check_cap_funds_round` reads the budget: it reads the span's, as above.
- **`root` rides the selection** on `steered_selection`, `base_optimizer_template`, `cell_optimizer` and
  `optimizer_node_configs`. `ManifestSelection` carries the root it was made under, and those four parameters go.

**Links.** Each link is one commit.
1. **Partition the run-path budget readers.**
   - Every `optimization.budget` read (32 lines at BASE), as one of two kinds: on a running cycle, which reads the
     span, or off any run, which reads the declared budget. List them in the report.
   - If a run-path reader cannot reach the span, stop and report it. Never add a fallback.
   - Then move the readers.
2. **The copies go,** and the 14 defs read the resolution.
3. **The fork row, the pairs, and `root` on the selection.**

**Done when:**
- `git grep -n "campaign_config" -- promptpotter/application/initialization/open_cycle.py promptpotter/application/runner/entry.py`
  is empty.
- `Launch.bound` builds no `resolution`.
- `git grep -nE "selected: ManifestSelection" -- promptpotter/application/preflight.py promptpotter/application/free_tier.py`
  is empty.
- Re-run the probe's question in a fact: a launch with an admitted budget below the declared one reads one budget at
  `run_preflight_checks`, the wiring record, the loop's stop and the close.
- `promptpotter/` nets negative, the full gate is green, every leg reads UNMOVED (derived included), and the digests
  are equal at base and tip. A moved leg is a fail, never a re-key: report it and stop.

**Owns:** `application/session.py`, `initialization/{open_cycle,mint}.py`, `initialization/wiring.py` except
`:225–231`, `runner/{entry,loop,round}.py`, `preflight.py`, `free_tier.py`, `config_map.py`,
`pipeline_responses.py`, `head_to_head_price.py`, `datasets/draft_build.py`, `inner/{tasks,spawn}.py`,
`optimizer_manifest.py`, `bench/{cycle,difficulty,line,fork}.py`, `origin.py` and `jobs/holds.py`'s budget line. It
also owns the changed defs' call lines in `tests/`.

**Not yours:** `infrastructure/llm/spend_book.py` (b10-book's), `initialization/wiring.py:225–231`,
`connectors/*` and `infrastructure/docker_host.py` (b10-token2's). Both run beside you.

**Data.** No on-disk shape changes. The span is in-process run state.
