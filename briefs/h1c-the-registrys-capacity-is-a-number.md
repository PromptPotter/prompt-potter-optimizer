# h1c: the registry's capacity is a number

**ROOT: R24** (`docs/specs/code-debt-cleanup.md`), the row **The registry's capacity is a callable of a count nothing
varies by** (h1b, 12-23). **The root sentence:** the machine admits the operator's ceiling, one number. h1b deleted the
throttle bound, the one thing that varied it with the live count; the callable is what it left behind.

**Row it dissolves:** that row, whole. **One link, a decided sweep. No key, no step, no record, no wire move.** Model:
Sonnet. Chain id `h1c`. Push only `wip/h1c`, `arc/h1c`, `out/h1c-report`. No paid call, no xdist, no WSL gate.
**BASE:** `origin/release/next` at your claim, WITH b2c landed (it edits two of the test files; b2's link 1 alone is not it).
Start with `git checkout -B arc/h1c <BASE>`. Counts were read at `928d7871d`; recount.
**NOT LANDED:** the second guard's counts stand. **WAITS-ON:** b2c (the first guard).

**FILE SET** (any other file is a cut):
- `promptpotter/application/jobs/registry.py::JobRegistry.{attach, __init__, capacity, has_room, _heads}` and the
  `itertools.count` import.
- The 16 `capacity=lambda` sites, that argument alone: `tests/edges/{conftest, security_world, test_admission_holds,
  test_campaign_ceiling, test_cycle_holds, test_host_coupon, test_job_registry, test_landing, test_reaper, test_sign_in,
  test_spend_outlives}.py`.

## House rules
`common.md` binds you; where this brief differs, this brief wins. No new test function, no designed red, no lander file
(`CHANGELOG.md`, `roadmap.md`, `code-debt-cleanup.md` ride your report), no judge file. One commit naming `h1c link 1`.

**GUARDS** (at `<BASE>`; any false: stop, build nothing, say which):

| Guard | Check | Must print |
|---|---|---|
| b2c landed | `git grep -c 'Layer("campaign", {"evaluator"' <BASE> -- tests/edges/test_host_coupon.py` | 1 (nothing at `928d7871d`) |
| the sites | `git grep -c "capacity=lambda" <BASE> -- promptpotter tests scripts` | `registry.py` 1; `test_admission_holds.py` 4; `conftest.py`, `test_cycle_holds.py` 2 each; the other eight test files 1 each |
| each ignores its count | `git grep -hoE "capacity=lambda [a-z_]+: [A-Za-z_.0-9]+" <BASE> -- promptpotter tests` | `_live` or `_`, then a number or `settings.MACHINE_RUN_CAPACITY` |
| `capacity` has no caller | `git grep -nE "\.capacity\(" <BASE> -- promptpotter tests scripts` | nothing |
| the ceiling is set by no code | `git grep -nE "settings\.MACHINE_RUN_CAPACITY = \|setattr\(.*MACHINE_RUN" <BASE> -- promptpotter tests scripts` | nothing (run `\|` as `|`) |
| who asks for room | `git grep -c "has_room(" <BASE> -- promptpotter` | `registry.py` 4: the def, and three asks of one slot or more |

## Decided
1. `__init__` takes `capacity: int`; `attach` passes `settings.MACHINE_RUN_CAPACITY`. The argument stays: a fact holds two
   registries of two ceilings on one jobs dir (`test_cycle_holds.py`). `settings` is filled from the environment at the
   process's start and no code sets the ceiling after, so `attach`'s number is the one the callable read, and
   `access-model.md`'s "read live" (never stored on an account) stays true.
2. `JobRegistry.capacity` is deleted: nothing calls it.
3. `has_room(count)` is `occupied() + count <= capacity`; `_heads`' free slots are `max(0, capacity - live)`. Both answer
   as today for every count of one or more, a machine over its ceiling included.

## Link 1
**Change.** The three decisions; each test site's `lambda _live: N` becomes `N`, no other character of the line.
**Probes.** `git grep -c "capacity=lambda" -- promptpotter tests` → nothing. `git grep -c "itertools" --
promptpotter/application/jobs/registry.py` 1 → nothing.
**Proof.** `gate.py --changed`; a printed table of both old and new `has_room` and `_heads` arithmetic for live 0 to 5,
capacity 0 to 3, count 1 to 3: equal. At the tip `scripts/gate.py --against <BASE>`: every leg `UNMOVED`.
**Stop-if.** The table differs. A caller asks `has_room(0)`. A site's lambda reads its count.

## What moves
Nothing: L, T, B, P / SC and `--digests` equal at base and tip.

## Overlap: who shares what
**b2c** (`conftest.py`, `test_host_coupon.py`): after it. **r24g** re-points cycle addresses in `tests/edges`: never
beside; either order. **h1d** edits `jobs/reaper.py`: no file shared. **cmp2a, r24k, r24i, h1f:** no file of this set.

## Lander's checks
`--against <BASE>` on the merged tree; no generated file moves.

## Report
As `common.md` says. **Ledger hunk:** § R24, strike **The registry's capacity is a callable of a count nothing varies
by**. No CHANGELOG line. A Symptoms list, owed even if empty.
