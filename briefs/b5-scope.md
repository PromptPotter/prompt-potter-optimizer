# b5-scope: two fields leave `RunScope`, and two store parts are handed the part they read (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/b5-shared.md`.

**BASE.** `origin/base/w-wave4` at `46e9c3f5b`. b5-round0 and b5-dataset run beside you. The regions they own in
files you also touch are named under **Shared**.

**Why.** `infrastructure/run_scope.py::RunScope` is a context variable with 14 fields. A field that one writer
sets and one reader reads, two calls apart, is an argument hidden in a global. Two are that today:
- **`determinism`.** Its only writer is `runner/entry.py:207`; its only reader is
  `bench/llm_call.py::_merged_config` (`run_scope().determinism`, :126).
- **`stall_sink`.** Its only writer is `send_pacing.py:97`, which always passes `budget.give_back`
  (`bench/llm_call.py:84`). Its readers are `send_pacing.py::report_throttle_stall` and
  `::throttle_stall_given_to`.

Separately, four store modules type the hub they live in, under `TYPE_CHECKING`. This chain closes two of them.
A protocol per part was built and dropped (wr4-hub), because it only renames the hub. The root is to hand each
part the part it reads.

**Links.** Each link is one commit, and the three are independent.
1. **`determinism` rides the call it clamps.** `LLMCallContext` carries the clamp, laid at its two build
   sites:
   - `bench/node_context.py::_context` (:470), which holds the cycle and the session;
   - `task_context.py::checkin_call_context` (:230), which runs outside a run and lays none.

   `_merged_config` reads it off the context. The field and its writer at `entry.py:207` go.
2. **A throttle stall gives back to the scope's own `send_budget`.** `report_throttle_stall` calls it, so
   `stall_sink` and `throttle_stall_given_to` go. Before you build, check two things and report both:
   - `give_back` returns early on a clock with no deadline (:66), which a judge's `SendBudget(None)` is;
   - the `scoped` at `llm_call.py:84` wraps the one `chat`, so an `llm_call` nested in another loses no
     give-back it has today. Name each nesting site you checked.
3. **Two hub cycles close.**
   - `store/session_pointer.py::cleanup_stub_fork_if_empty` reads `campaign_store.load` and
     `.try_delete_stub_cycle`, and has three callers. It becomes `CampaignStore`'s own method, since cleaning
     the store's stub is the store's job. This is a named move, not a relocation: its 27 lines move, none is
     new, and `type_cycles` measures it. `campaign_store.py:111` already imports the module.
   - `store/account_trail.py::workspace_lines(stores)` reads `stores.campaigns` and `stores.commands.book`.
     Hand it those two (its callers are `account.py:351,362`).
   - If typing `CampaignStore` at the back edge `campaign_store.py:77` still cycles, stop and report the import
     chain. Never add a protocol or a new carrier.

**Not this chain:**
- `instrument`. It waits until it is known whether `LaunchAsk` reaches a job file; if it does, the change is a
  survivor migration.
- `reservation` and `filed_as`, unverified.
- The `dataset_access` and `spend_book::LiveCycle` cycles, which need the operator's decision because no
  existing part holds what they read.

**Old code. Each item reaches 0 by def:**
- `RunScope.determinism` and its write at `entry.py:207`;
- `RunScope.stall_sink`;
- `send_pacing.py::throttle_stall_given_to`;
- `session_pointer.py::cleanup_stub_fork_if_empty`, which moves;
- `account_trail.py`'s `TYPE_CHECKING` import of `stores`.

**Data.** None. Every leg and digest is unmoved.

**Owns:**
- `infrastructure/run_scope.py`;
- `infrastructure/llm/send_pacing.py`;
- `application/bench/llm_call.py`;
- `application/task_context.py::checkin_call_context`;
- `infrastructure/store/{session_pointer,account_trail}.py`, plus the moved method in `campaign_store.py`;
- the callers of `cleanup_stub_fork_if_empty` and `workspace_lines`.

**Shared (regions by def):**
- `application/runner/entry.py`: yours is `launch_scope`; b5-round0 owns `_run_line`.
- `application/bench/node_context.py`: yours is `_context`'s `LLMCallContext` build; b5-round0 owns
  `walk_origin`.
- `application/initialization/open_cycle.py`: yours is `arm_run_controls`, only if link 1 touches it.

**Done when** (each fails at BASE; today's count is in brackets):
- `sed -n "/^class RunScope/,/^_EMPTY/p" promptpotter/infrastructure/run_scope.py | grep -cE "^    [a-z_]+: "`
  is ≤ 12 [14].
- `git grep -nwE "stall_sink|throttle_stall_given_to" -- promptpotter | wc -l` is 0 [8].
- `git grep -n "run_scope().determinism" -- promptpotter` is empty [1].
- `git grep -c TYPE_CHECKING -- promptpotter/infrastructure/store/session_pointer.py promptpotter/infrastructure/store/account_trail.py`
  is empty [2 and 2].
- `scripts/complexity_ledger.py`'s `type_cycles` is ≤ 8 [10].
- **Sizes** [now]: `run_scope.py` ≤ 126 [136], `send_pacing.py` ≤ 635 [647], `session_pointer.py` ≤ 70 [93],
  `account_trail.py` ≤ 176 [176], and `campaign_store.py` grows by at most the moved method.
- Every leg and the six digests are unmoved. The full gate is green.
