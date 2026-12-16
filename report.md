# r19c report

- TAKEN base `e6e37aeb8` (origin/release/next); WAITS-ON r19b ROW_PROSE 2, r16e `"reports"` 2, key `c9db3e7966ec41bb` = STEPS tail; `dashboard_fold.py` anchor present
- TAKEN census: 21; 9; five callers; 22; as briefed plus `tests/rules/test_layer_fold.py` (OUT)
- TAKEN A probes 1→0, 0→1, `laid_over` 1
- TAKEN A proof 1: stated 3 unequal → 0 (307 equal); moved 472, silent 0; untried 89; unwalked 13
- TAKEN A digests, all equal to planned (Appendix)
- TAKEN A proof 3: mint drift None, resume ran to its end, drift `['manifest']`
- TAKEN A proof 4: memberless row x:1 `4aab90b3…`→`0342ffbb…`, x:2 `c7bd5913…`→`a7f16044…`
- TAKEN A: no code executes a memberless non-gateway row (`row_members` skips it)
- TAKEN B default span: no standing default moved; table vs live 11/11
- TAKEN B probes; B proof 1 None/set/set → None/None/set
- TAKEN B proof 2: eight relaunches through `Session.record_resolved_run` (Appendix)
- TAKEN B proof 3: "1 resolved_run line(s) carried, 20 roster leaves laid…, 1 roster(s) filed whole"
- TAKEN B proof 4: 3/3 cases move the key
- TAKEN C probes; C proofs 1-5 (Appendix)
- TAKEN key `c9db3e79…` → `b30351b1…` → `4b04b9f5…`; served contract `c9fc8a09971cea9f` → `fc7582c0c18615bc`, no webapp reader
- **STOPPED: tip stop-if (1).** 91 legs UNMOVED; 4 derived MOVED, decisions UNMOVED (`capo/diverged`, `potter/l4-forked-in-walk`, `potter/l4-forked-resumed`, `potter/rebased`): link C's own decision. Base repeated "(prompt_hashes)" at every fork launch; the tip says it once, where it moved (ledgers read both sides); `rebased` names `knobs.l1_generate.schema_field_rename: False → True`, not "(manifest)". The rest is placeholder renumbering. Behaviour keys unchanged; outer root `cycle_7ca6ad296059` → `cycle_4181f6039856`, potter's `cycle_6b83e281b839` both
- TAKEN tip diff: § File set alone

`arc/r19c` (`54c104236`) carries all three links for the lander's ruling on those four legs; the brief expected no leg to move.

| link | commit | promptpotter +/− | tests +/− | package_lines |
|---|---|---|---|---|
| A | `84d40cd23` | +17/−18 | 0 | 108210 → 108209 |
| B | `2c80d8292` | +114/−19 | 0 | → 108304 (raise: the step, panel key part) |
| C | `54c104236` | +176/−59 | 0/−17 | → 108421 (raise: the step); `p_record` 12 → 13 |

`test_lines` 17743 → 17726, `test_facts` 237 → 237.

Decided in-run:
- `tests/edges/factories.py::run_wiring` deleted: no caller.
- `build_specs.py` hashes factory defaults, else B proof 4's `inner_nodes` case moved no key.
- The r05 step validated a whole `resolved_run` through the live model and refused home `437e5045` after link C; it now validates only the `read` it uses.
- Link C's step reads unknown benches both equal to the mint's as unmoved.

## For the operator

A fresh L4 outer re-buys its cells; a plain resume runs, and a campaign started before this release says once that its optimizer manifest is unknown.

- Every optimizer's treatment digest moves, with no step (`offline_run.py --digests`): capo `59b062d37b278ad1` → `7ea7909a2388c935`, capo-pobb `18fa9f081d40af63` → `ce74c16be9bee767`, gepa `2b99b32cae956b3b` → `045470ed6fd28203`, levi `490f28c1c5edaa9c` → `b24bd7c82c9c56bd`, potter `22aada3276381376` → `2f830b2272ae8efb`; estimator `e0fa60466fbdbb3b` unmoved. Your yes on this move was pending at planning: confirm it before the cherry-pick.
- A fresh L4 outer re-buys its cells: every seat key moves, so it replays no cell banked before this landing; a standing outer that is resumed keeps its own (read, not run).
- A plain resume runs: it does not stop and offers no fork (run: A proof 3 resumed to "2 of 2 rounds"). The first launch of a campaign minted before this landing says once that its optimizer manifest is unknown; the launch after it says nothing (run: C proof 2).
- Campaigns before and after are two arms in the evidence reads; the price prior and the replicate count restart, for every optimizer (read, not run).
- Both steps walk every home at the next landing: run `land-data --dry-run` on the desk and on the box first (not run: no box access). Link B's step refuses every campaign whose roster's connector is a plugin's; over the committed homes it refused 0 rosters.
- The tip's equals-main is red on four legs (checklist): the drift warning is said once at the launch it moved instead of at every later launch, and the rebased leg names the moved knob. Accept or refuse those four moves before landing.

## CHANGELOG lines

- An optimizer setting written out at its default value no longer counts as a different optimizer.
- Every optimizer's identity changed in this release. A new self-optimization run measures its cells again instead of replaying earlier ones, and campaigns started before this release are compared apart from campaigns started after it.
- A campaign you resume now tells you which default moved, with its old and new value, once, at the launch it moved; it no longer repeats the warning at every launch. The first resume of a campaign started before this release says once that its optimizer's earlier settings were not recorded.
- A panel that spells out a default, or a self-optimization panel that spells out a setting its seats already had, no longer reads as a different panel than the one a campaign measured.
- A landing refuses a campaign whose panel belongs to a plugin connector: its defaults were never recorded.

## Lander edits

- `promptpotter/connectors/protocol.py`, `experiment_model`'s docstring: "A pinned panel is its unset-free dump." becomes "A pinned panel is its whole dump."
- No other line outside § File set read false after the three links (`git grep -n "defaults_drift\|default_laid" -- docs promptpotter/*/CLAUDE.md promptpotter/*/*/CLAUDE.md`: only generated specs and `roadmap.md:81`'s `DashboardFacts.defaults_drift`, still true).

## Measured detail

**Link A proof 1** (probe_treatment.py): base stated 304 equal / 3 unequal (potter `l1_generate.n_variants_steer_cap` (unlaid) under off, review, author); link 307 / 0. Moved 472 both sides, 0 silent. Untried 89 both sides (prompt_family/prompt_version call keys; `paired_election.admission`, `escalation.escalation_ladder`, `block_pool.packs`, `minibatch_gate.thresholds`, `.bar`). Unwalked 13 (`score` ×10, `l1_score` ×3: measurement gateways, empty config). capo/author and gepa/author refused (roster edges do not close).

**Link B proof 2** (door: an `l4_panel` outer opened through `opened_round`, then `Session.record_resolved_run` again with `client.workload` swapped; `moved_panel`):

| relaunch | base | link |
|---|---|---|
| `run_seed: 0` stated | set | None |
| knob `n_variants_steer_cap: 3` stated | set | None |
| `budget.rounds: 3` | set | set |
| seat `run_seed: 7` | set | set |
| knob at 2 | set | set |
| the mint's panel again | None | None |
| CAPO dataset removed, panel cut | set, no raise | set, no raise |
| renamed key (simulated at the STANDING_ROSTER read) | no raise | ValidationError |

The standing roster is the mint's in every row. Readout: "a DIFFERENT panel than cycle <id> measured: its roster stands, and this run's rows compare to none before · pin the backend's roster or start anew".

**Link B proof 4**: key with an empty panels part `672d9efe8437cb89`, as built `b30351b114a063b9`; Seat extra field → `84a55165d574dc1e`; Seat `run_seed` default 1 → `89599149da493baa`; `inner_nodes` factory moved → `2cb2ff0dc55a284a`.

**Link C probes**: `declared=campaign.treatment` 1 → 0; `default_laid` in campaign_store.py and session.py 2, 2 → 0, 0; run_wiring.py names it on `RunWiringRecord` only (`:90`, two comments); `manifest_laid` 0 → 9 (6 files); `Step(` 66 → 67; `build_specs.py` and `build_ts_types.py` printed `wrote`; webapp grep prints nothing.

**Link C proof 1** (potter, rounds=4, rows=32, step_rounds=1): mint `None`; resume 1 (treatment hash forced, no leaf) `None`; resume 2 (a knob 3 → 5) `['knobs.l1_generate.transcripts: 3 → 5']`; resume 3 `None`; ended "4 of 4 rounds, its admitted cap".
**Link C proof 2**: resume 1 `['optimizer manifest unknown (launched before a launch filed it)']`, readout "⚠ what this campaign's declaration is a delta over moved since it was declared (optimizer manifest unknown (launched before a launch filed it)): this launch runs today's values"; resume 2 `None`.
**Link C proof 3**: mint `None`; resume 1 `['run_seed: 0 → 9']`; resume 2 `None`.
**Link C proof 4**: `test_step_homes.py test_landing_steps.py test_wiring.py` 16 passed, unedited. Step said: `437e5045d3700d5a` "7 launch(es) given the treatment they ran, 3 resolved_run line(s) carried, 7 run_wiring line(s) carried"; `88d7a519e9b05eae` "2 drifts cleared: they repeated a move an earlier launch filed, 9 launch(es) given the treatment they ran, 3 resolved_run line(s) carried, 9 run_wiring line(s) carried"; `a0c717d2e13faede` nothing to translate; second walks nothing. `88d7…` root `cycle_62e00830a34a` ledger line 132, before: `{"bench": [], "declared": {…"l1_generate": "1e1eb90cdf51bc62"…, "manifest": "cd6d775338b8191d"}, "running": {…"l1_generate": "5639a0909e3b58c3"…}}`; after: `{"bench": [], "manifest": [], "parts": ["prompt_hashes"]}`, and its fork `bb979a6c`'s lines 2 and 117 (which repeated it) read `null`.
**Link C proof 5**: `test_wiring.py` green; a refused resume (bank cut) carries `defaults_moved: None`.
**Link C proof 6**: `gate.py --changed` green; digests equal link A's.

## Rows closed

- **A panel's stated default reads as a moved panel, and the standing roster is filed as stated.** Corrected wording: the filed roster was the panel's DECLARED form (a `LaidAs` layer and `inner_nodes` as spelled), so a key stated at the value every seat resolves to banked a `moved_panel`; `exclude_unset` was half of it. Root: the roster is filed whole, and an L4 relaunch is compared as its seats resolve.
- **A knob stated at its code default is part of a treatment digest.**
- (No row: the drift notice compared hashes against the mint at every launch; closed by link C.)

## Rows to file

None.

## For r10e's brief

- Symptom 10, `application/inner/tasks.py:130-136`: `resolve_cells` keeps only each seat's `CellOptimizer` view, so `spawn.py:165` and link B's `measured_values` select again. Root R10.
- Symptom 11, `application/session.py` (`record_resolved_run`) and the pre-existing `:276-277` branch on `connector.self_optimization` to ask a panel what only an L4 panel holds. Root R10: the panel's resolved form is no declaration on `Connector`.

## For the lead

- Symptom 8, `domain/cycle_state.py:946-966`: `STANDING_ROSTER` is first-wins only because `write_resolved_run` re-files the standing roster into every later record (link B keeps that carry). Root R13 (no first-of fold). Measured: every B proof 2 row read the mint's roster as standing.
- Symptom 12: a standing roster that no longer resolves is banked as a moved panel, indistinguishable on file from a moved one (B proof 2, "CAPO dataset removed": set, no raise; readout line above). Root R14.

## Symptoms

- `promptpotter/application/maintenance/steps.py:1899` (r05 step `_start_as_asked`): validates `LaidSpan` and (until this chain) a whole `ResolvedRunRecord` through live models, so any later reshape of those records refuses old homes. Suspected root: steps typed by live models (a pure step spells its own shape).
- `scripts/build_specs.py::landing_key_table`: pydantic's JSON schema omits `default_factory` defaults; link B fixed it for the panels part only. The members, reports and kinds parts still move no key when a factory default moves. Root: one schema generator for every hashed part.
- The tip's equals-main legs expected by the brief to stay unmoved: `capo/diverged`, `potter/l4-forked-*` and `potter/rebased` file a drift at base (prompt hashes or manifest move on a fork), so link C's "said once" is visible in them.
- `application/initialization/mint.py:294`: `resolve_resume` reads the root hop's last `RunWiringRecord`, not the resumed fork's chain, for its drift detail.

## Proof scripts (verbatim)

### probe_treatment.py
```python
"""r19c proof script 1: the treatment probe. Throwaway, never committed."""

import os
import sys
import tempfile
import typing

os.environ.setdefault("PROMPTPOTTER_HOME", tempfile.mkdtemp(prefix="r19c-probe-"))

from promptpotter.application.maintenance.landing import entry_root
from promptpotter.application.optimizer_manifest import bench_choice, optimizer_names, select_optimizer
from promptpotter.config.prompt_blocks import PackShelf
from promptpotter.domain.pipeline_schema import ManifestNodeOverlay
from promptpotter.domain.prompt_block import Presumption
from promptpotter.shared.hashing import stable_hash

root = entry_root()
ADMITS = frozenset(Presumption)
SHELF = PackShelf(install=root.block_packs, account=None)


def digest(choice):
    return select_optimizer(choice, root).treatment(ADMITS, SHELF).digest


def with_key(choice, node, key, value):
    return choice.model_copy(update={"nodes": {node: ManifestNodeOverlay(config={key: value})}})


def literal_members(model, key):
    field = type(model).model_fields.get(key) if model is not None else None
    if field is None:
        return ()
    ann = field.annotation
    out = []
    for a in (ann, *typing.get_args(ann)):
        if typing.get_origin(a) is typing.Literal:
            out.extend(typing.get_args(a))
    return tuple(out)


def others(value, members):
    for m in members:
        if m != value:
            yield m
    if isinstance(value, bool):
        yield not value
    elif isinstance(value, int):
        yield from (value + 1, value - 1, value + 2)
    elif isinstance(value, float):
        yield from (value / 2, value + 1.0)
    elif isinstance(value, list):
        if value:
            yield value[:-1]
            yield [value[0], *value]
    elif isinstance(value, str):
        yield value + "x"


tot = {"equal": 0, "unequal": 0, "moved": 0}
silent, untried, unequal, unwalked = [], [], [], []
for name in optimizer_names(root):
    for gate in ("off", "review", "author"):
        choice = bench_choice(root, name).model_copy(update={"arm_gate": gate})
        try:
            selected = select_optimizer(choice, root)
        except Exception as e:  # noqa: BLE001
            print(f"{name}/{gate}: refused {type(e).__name__}: {str(e)[:100]}")
            continue
        base = selected.treatment(ADMITS, SHELF)
        print(f"{name}/{gate}: digest {base.digest} manifest {base.manifest} prompts {stable_hash(base.prompt_hashes)}")
        for node in selected.member_nodes:
            laid = selected.manifest.nodes[node].config.laid_keys()
            for key, value in selected.knobs(node).model_dump(mode="json").items():
                if value is None:
                    continue
                try:
                    d = digest(with_key(choice, node, key, value))
                except Exception:  # noqa: BLE001
                    continue
                if d == base.digest:
                    tot["equal"] += 1
                else:
                    tot["unequal"] += 1
                    unequal.append(f"{name}/{gate} {node}.{key}" + ("" if key in laid else " (unlaid)"))
        for node, row in selected.manifest.nodes.items():
            knobs = selected.knobs(node) if node in selected.member_nodes else None
            keys = dict(row.config.laid_keys())
            if knobs is not None:
                keys = knobs.model_dump(mode="json") | keys
            if node not in selected.member_nodes:
                unwalked.append(f"{name}/{gate} {node} ({row.type}) config keys {sorted(row.config.laid_keys())}")
            for key, value in keys.items():
                tried = False
                for other in others(value, literal_members(knobs, key)):
                    try:
                        d = digest(with_key(choice, node, key, other))
                    except Exception:  # noqa: BLE001
                        continue
                    tried = True
                    if d == base.digest:
                        silent.append(f"{name}/{gate} {node}.{key}: {value!r} -> {other!r}")
                    else:
                        tot["moved"] += 1
                    break
                if not tried:
                    untried.append(f"{name}/{gate} {node}.{key}")

print(f"stated: {tot['equal']} equal, {tot['unequal']} unequal: {unequal}")
print(f"moved: {tot['moved']} moved, {len(silent)} silent: {silent}")
print(f"untried: {len(untried)}")
for u in untried:
    print("  untried", u)
print(f"unwalked: {len(unwalked)}")
for u in unwalked:
    print("  unwalked", u)
sys.stdout.flush()
```

### probe_tool.py
```python
"""r19c link A proof 4: a memberless row's config moves the treatment. Throwaway, never committed."""

import os
import tempfile

os.environ.setdefault("PROMPTPOTTER_HOME", tempfile.mkdtemp(prefix="r19c-tool-"))
from promptpotter.application.maintenance.landing import entry_root
from promptpotter.application.optimizer_manifest import bench_choice, select_optimizer
from promptpotter.config.prompt_blocks import PackShelf
from promptpotter.domain.pipeline_schema import ManifestNodeOverlay
from promptpotter.domain.prompt_block import Presumption

root = entry_root()
choice = bench_choice(root, "potter")


def d(overlay):
    c = choice.model_copy(update={"nodes": overlay}) if overlay else choice
    shelf = PackShelf(install=root.block_packs, account=None)
    return select_optimizer(c, root).treatment(frozenset(Presumption), shelf).digest


print("manifest x:1 alone ", d(None))
print("overlay x:1        ", d({"probe_tool": ManifestNodeOverlay(config={"x": 1})}))
print("overlay x:2        ", d({"probe_tool": ManifestNodeOverlay(config={"x": 2})}))
```

### table_vs_live.py
```python
"""r19c link B proof (b): `_PANEL_DEFAULTS` beside each live model's defaults. Throwaway."""

import os
import tempfile

os.environ.setdefault("PROMPTPOTTER_HOME", tempfile.mkdtemp(prefix="r19c-table-"))
from pydantic_core import PydanticUndefined

from promptpotter.application.inner.tasks import InnerTasks, ResolvedInnerPanel
from promptpotter.application.maintenance.steps import _PANEL_DEFAULTS
from promptpotter.connectors.dbllmbench import DbllmbenchPanel
from promptpotter.connectors.harbor import HarborPanel
from promptpotter.domain.l4.cells import Seat
from promptpotter.domain.pipeline_schema import ManifestNodeOverlay

AT = {
    ("dbllmbench", ()): DbllmbenchPanel,
    ("harbor", ()): HarborPanel,
    ("promptpotter", ()): ResolvedInnerPanel,
    ("promptpotter", ("inner_panel",)): InnerTasks,
    ("promptpotter", ("inner_panel", "tasks", "*")): Seat,
    ("promptpotter", ("inner_panel", "inner_nodes", "*", "*")): ManifestNodeOverlay,
}
bad = 0
for (conn, path), model in AT.items():
    table = _PANEL_DEFAULTS[conn].get(path, {})
    live = {}
    for name, field in model.model_fields.items():
        if field.default_factory is not None:
            live[name] = field.default_factory()
        elif field.default is not PydanticUndefined:
            live[name] = field.default
    for name in sorted(set(table) | set(live)):
        t, l = table.get(name, "<absent>"), live.get(name, "<absent>")
        ok = t == l
        bad += not ok
        print(f"{'ok ' if ok else 'BAD'} {conn}:{path or '<root>'} ({model.__name__}).{name}: table {t!r} live {l!r}")
assert {(c, p) for c, t in _PANEL_DEFAULTS.items() for p in t} <= set(AT)
print("unequal:", bad)
```

### panel_fields.py
```python
"""r19c link B: every panel model's fields and defaults, nested. Throwaway."""

import os
import tempfile

os.environ.setdefault("PROMPTPOTTER_HOME", tempfile.mkdtemp(prefix="r19c-fields-"))
from pydantic import BaseModel
from pydantic_core import PydanticUndefined

from promptpotter.application.maintenance.landing import entry_root  # completes registries
from promptpotter import connectors

entry_root()
seen: set[type] = set()


def walk(model: type[BaseModel], depth: int = 0) -> None:
    if model in seen:
        return
    seen.add(model)
    print("  " * depth + f"{model.__module__}.{model.__name__} extra={model.model_config.get('extra')}")
    for name, field in model.model_fields.items():
        if field.default_factory is not None:
            d = f"factory -> {field.default_factory()!r}"
        elif field.default is PydanticUndefined:
            d = "REQUIRED"
        else:
            d = repr(field.default)
        print("  " * depth + f"  {name}: {field.annotation!r} = {d}")
    for field in model.model_fields.values():
        for sub in _models(field.annotation):
            walk(sub, depth + 1)


def _models(ann):
    import typing

    if isinstance(ann, type) and issubclass(ann, BaseModel):
        yield ann
    for a in typing.get_args(ann):
        yield from _models(a)


for name, conn in connectors.CONNECTORS.table.items():
    print(f"=== {name} origin={connectors.CONNECTORS.origins[name]}")
    if conn.experiment_model is not None:
        walk(conn.experiment_model)
```

### key_cases.py
```python
"""r19c link B proof 4: the landing key with and without the `panels` part, as the tree stands. Throwaway.
Run from the repo with PYTHONPATH=.:scripts."""

import build_specs

members = build_specs.shipped_members()
with_panels = build_specs.landing_key_table(members)["key"]
real = build_specs.panel_models
build_specs.panel_models = lambda: {}
without = build_specs.landing_key_table(members)["key"]
build_specs.panel_models = real
print(f"key without panels {without}  with panels {with_panels}")
```

### key_case_edit.py
```python
"""Apply one proof-4 case to the tree (reverted by git checkout after). Throwaway."""

import sys
from pathlib import Path

case = sys.argv[1]
edits = {
    "seat_field": ("promptpotter/domain/l4/cells.py", "    run_seed: int = Field(default=0, ge=0)\n",
                   "    run_seed: int = Field(default=0, ge=0)\n    probe_extra: int = 0\n"),
    "seat_default": ("promptpotter/domain/l4/cells.py", "    run_seed: int = Field(default=0, ge=0)\n",
                     "    run_seed: int = Field(default=1, ge=0)\n"),
    "inner_nodes_factory": ("promptpotter/application/inner/tasks.py",
                            "    inner_nodes: dict[str, dict[str, ManifestNodeOverlay]] = Field(default_factory=dict)\n",
                            "    inner_nodes: dict[str, dict[str, ManifestNodeOverlay]] = Field(\n"
                            "        default_factory=lambda: {'potter': {}}\n    )\n"),
}
path, old, new = edits[case]
p = Path(path)
text = p.read_text(encoding="utf-8")
assert text.count(old) == 1, case
p.write_text(text.replace(old, new), encoding="utf-8")
```

### test_zz_r19c_probe.py
```python
"""r19c throwaway probes (never committed)."""

from promptpotter.application.optimizer_manifest import ManifestSelection
from promptpotter.domain.records.run_wiring import RunWiringRecord

_real = ManifestSelection.treatment


def _forced(self, admits, shelf):
    return _real(self, admits, shelf).model_copy(update={"manifest": "0" * 16})


def _drift(world, hop):
    rec = world.stores.campaigns.last(hop, RunWiringRecord)
    d = rec.defaults_drift
    return None if d is None else d.moved()


async def test_probe_a3(world, monkeypatch):
    monkeypatch.setattr(ManifestSelection, "treatment", _forced)
    first = await world.campaign("potter", rounds=2, rows=32, step_rounds=1)
    monkeypatch.setattr(ManifestSelection, "treatment", _real)
    print("\nA3 mint drift:", _drift(world, first.hop))
    resumed = await world.resume(first.hop)
    print("A3 resume end:", resumed.result)
    print("A3 resume drift:", _drift(world, resumed.hop))
```

### test_zz_r19c_b1.py
```python
"""r19c link B proof 1 (throwaway, never committed): a HarborPanel's stated default is no moved panel."""

from typing import Any

from promptpotter.connectors.harbor import HarborPanel
from promptpotter.domain.cycle_state import RESOLVED_RUN
from promptpotter.domain.spend import Budget
from tests.edges.factories import fake_connector
from tests.world import World


async def test_probe_b1(world: World) -> None:
    async def world_rows(_stores: Any, _panel: Any) -> list[dict[str, Any]]:
        assert world.script is not None
        return [sample.model_dump(mode="json") for sample in world.script.samples]

    owning = fake_connector("panelled", experiment_model=HarborPanel, extract_experiment=world_rows)
    tokens = Budget.model_validate({"usd": "unbounded", "tokens": 10**7})
    base = {"tasks": [{"id": "t1"}], "agent": {"name": "a"}}
    hop = None
    with world.served_by(owning):
        for label, panel in (
            ("launch", base),
            ("binary_reward: false", base | {"binary_reward": False}),
            ("binary_reward: true", base | {"binary_reward": True}),
        ):
            with world.family() as held:
                held["panel"] = panel
            launched = (
                world.campaign(rows=24, step_rounds=0, budget=tokens)
                if hop is None
                else world.resume(hop, step_rounds=0)
            )
            hop = (await launched).hop
            resolved = world.stores.campaigns.read(hop, RESOLVED_RUN)
            assert resolved is not None
            print(f"\nB1 {label}: moved_panel {'None' if resolved.moved_panel is None else 'set'}")
```

### test_zz_r19c_b2.py
```python
"""r19c link B proof 2 (throwaway, never committed): an L4 outer relaunched under eight panels, through
run init's door, then `Session.record_resolved_run` again with the launch's panel swapped."""

import copy
import dataclasses
import shutil
from typing import Any

from factories import samples
from world import World

from edges.factories import L4_PANEL, l4_panel, opened_round
from promptpotter.application.inner.tasks import ResolvedInnerPanel
from promptpotter.domain.cycle_state import RESOLVED_RUN, STANDING_ROSTER, StandingRoster


async def test_probe_b2(world: World) -> None:
    l4_panel(world.stores, world.net, world.scratch)
    async with opened_round(world.stores, world.net, samples(8, "TRUE"), dataset=L4_PANEL) as outer:
        session = outer.cycle.session
        client = session.backend_client
        launched = client.workload
        stores, hop = session.store, session.hop
        minted = stores.campaigns.read(hop, STANDING_ROSTER)
        assert minted is not None
        declared = launched.experiment.inner_panel.model_dump(mode="json", exclude_unset=True)
        print("\nB2 mint: moved_panel", stores.campaigns.read(hop, RESOLVED_RUN).moved_panel)

        def edited(edit: Any) -> dict[str, Any]:
            doc = copy.deepcopy(declared)
            edit(doc)
            return doc

        def seat(name: str) -> Any:
            return lambda d: next(t for t in d["tasks"] if t["id"] == name)

        def knob(v: int) -> Any:
            return lambda d: d.setdefault("inner_nodes", {}).setdefault("potter", {}).setdefault(
                "l1_generate", {"config": {}}
            )["config"].__setitem__("n_variants_steer_cap", v)

        def rounds(d: dict[str, Any]) -> None:
            d["inner_campaign"].setdefault("optimization", {}).setdefault("budget", {})["rounds"] = 3

        def cut_capo(d: dict[str, Any]) -> None:
            d["tasks"] = [t for t in d["tasks"] if t["id"] != "capo"]

        def drop_capo_tier() -> None:
            capo = next(t for t in declared["tasks"] if t["id"] == "capo")["inner_dataset"]
            shutil.rmtree(stores.root.install_datasets_root / capo.split("/")[0])

        rows = [
            ("inner_campaign.run_seed: 0 stated", lambda d: d["inner_campaign"].__setitem__("run_seed", 0), None),
            ("inner_nodes potter n_variants_steer_cap: 3 stated", knob(3), None),
            ("inner_campaign.optimization.budget.rounds: 3", rounds, None),
            ("seat potter run_seed: 7", lambda d: seat("potter")(d).__setitem__("run_seed", 7), None),
            ("inner_nodes potter n_variants_steer_cap: 2", knob(2), None),
            ("the mint's panel again", lambda d: None, None),
            ("capo seat's dataset off the tier, panel cut to potter", cut_capo, drop_capo_tier),
        ]
        for label, edit, before in rows:
            if before is not None:
                before()
            panel = ResolvedInnerPanel.read(stores, edited(edit))
            client.workload = dataclasses.replace(launched, experiment=panel)
            try:
                session.record_resolved_run()
            except Exception as exc:  # noqa: BLE001
                print(f"B2 {label}: RAISED {type(exc).__name__}: {str(exc)[:160]}")
                continue
            finally:
                client.workload = launched
            resolved = stores.campaigns.read(hop, RESOLVED_RUN)
            standing = stores.campaigns.read(hop, STANDING_ROSTER)
            moved = "None" if resolved.moved_panel is None else "set"
            print(f"B2 {label}: moved_panel {moved}; standing is the mint's: {standing == minted}")
            if resolved.moved_panel is not None and label.startswith("capo"):
                print(
                    f"B2 readout: a DIFFERENT panel than cycle {standing.cycle_id} measured: its roster stands, "
                    "and this run's rows compare to none before · pin the backend's roster or start anew"
                )
        # A key of the standing roster renamed in its ledger line, as the standing read hands it back.
        renamed = copy.deepcopy(minted.experiment)
        renamed["inner_panel"]["inner_benchmark_renamed"] = renamed["inner_panel"].pop("inner_benchmark")
        real_read = stores.campaigns.read

        def read(at: Any, line: Any, **kw: Any) -> Any:
            if line is STANDING_ROSTER:
                return StandingRoster(minted.cycle_id, renamed)
            return real_read(at, line, **kw)

        stores.campaigns.read = read  # type: ignore[method-assign]
        client.workload = dataclasses.replace(launched, experiment=ResolvedInnerPanel.read(stores, edited(lambda d: (cut_capo(d), knob(2)(d)))))
        try:
            session.record_resolved_run()
            print("B2 standing key renamed: no raise; moved_panel", stores.campaigns.read(hop, RESOLVED_RUN).moved_panel is not None)
        except Exception as exc:  # noqa: BLE001
            print(f"B2 standing key renamed: RAISED {type(exc).__name__}: {str(exc).splitlines()[0][:120]}")
        finally:
            client.workload = launched
            del stores.campaigns.read
```

### test_zz_r19c_c.py
```python
"""r19c link C throwaway proofs (never committed)."""

import json
from dataclasses import replace
from typing import Any

import pytest

from promptpotter.application.datasets import authored
from promptpotter.application.initialization import mint as mint_mod
from promptpotter.application.initialization import wiring as wiring_mod
from promptpotter.application.initialization.mint import ConfigDriftError, resolve_resume
from promptpotter.application.optimizer_manifest import ManifestSelection
from promptpotter.domain.bank import Bank
from promptpotter.domain.records.run_wiring import RunWiringRecord

_treatment = ManifestSelection.treatment
_values = ManifestSelection.manifest_values
_default = authored.default_laid


def _forced(self, admits, shelf):
    return _treatment(self, admits, shelf).model_copy(update={"manifest": "0" * 16})


def _knob5(self):
    rows, knobs = _values(self)
    knobs = json.loads(json.dumps(knobs))
    for node, held in knobs.items():
        for key, value in held.items():
            if value == 3 and not isinstance(value, bool):
                held[key] = 5
                return [rows, knobs]
    raise AssertionError("no knob reads 3")


def _bench_moved(spec, root):
    laid = _default(spec, root)
    return laid | {"run_seed": 9}


def _drift(world, hop):
    rec = world.stores.campaigns.last(hop, RunWiringRecord)
    d = rec.defaults_drift
    return None if d is None else d.moved()


async def test_c1_four_launches(world, monkeypatch):
    ran = await world.campaign("potter", rounds=4, rows=32, step_rounds=1)
    print("\nC1 mint:", _drift(world, ran.hop))
    with monkeypatch.context() as m:
        m.setattr(ManifestSelection, "treatment", _forced)
        ran = await world.resume(ran.hop, step_rounds=1)
    print("C1 resume 1 (hash moved, no leaf):", _drift(world, ran.hop))
    monkeypatch.setattr(ManifestSelection, "manifest_values", _knob5)
    ran = await world.resume(ran.hop, step_rounds=1)
    print("C1 resume 2 (a knob 3 -> 5):", _drift(world, ran.hop))
    ran = await world.resume(ran.hop, step_rounds=1)
    print("C1 resume 3 (same patch):", _drift(world, ran.hop))
    print("C1 end:", ran.result)


async def test_c2_minted_before(world):
    ran = await world.campaign("potter", rounds=3, rows=32, step_rounds=1)
    ledger = next(world.stores.root.home.rglob("cycle_events.jsonl"))
    lines = [json.loads(line) for line in ledger.read_text().splitlines()]
    for line in lines:
        if line["record_type"] == "run_wiring":
            line["manifest_laid"] = None
    ledger.write_text("".join(json.dumps(line) + "\n" for line in lines))
    ran = await world.resume(ran.hop, step_rounds=1)
    print("\nC2 resume 1:", _drift(world, ran.hop))
    for log in sorted(world.stores.root.home.rglob("readout.log")):
        for text in log.read_text().splitlines():
            if "moved since" in text or "unknown" in text:
                print("C2 readout:", text.strip())
    ran = await world.resume(ran.hop, step_rounds=1)
    print("C2 resume 2:", _drift(world, ran.hop))


async def test_c3_bench_once(world, monkeypatch):
    ran = await world.campaign("potter", rounds=3, rows=32, step_rounds=1)
    print("\nC3 mint:", _drift(world, ran.hop))
    for mod in (wiring_mod, mint_mod):
        monkeypatch.setattr(mod, "default_laid", _bench_moved)
    ran = await world.resume(ran.hop, step_rounds=1)
    print("C3 resume 1:", _drift(world, ran.hop))
    ran = await world.resume(ran.hop, step_rounds=1)
    print("C3 resume 2:", _drift(world, ran.hop))


def test_c5_defaults_moved(built_stores, offline, declared_launch, minted_root) -> None:
    opened, held_campaign = minted_root
    rows_30 = declared_launch.rows_30
    with pytest.raises(ConfigDriftError) as drift:
        resolve_resume(replace(opened, bank=Bank.of(rows_30[:-1])), held_campaign, rows_30[:-1])
    details: dict[str, Any] = drift.value.details
    print("\nC5 defaults_moved:", details["defaults_moved"])
```

### step_said.py
```python
"""r19c: each committed home walked as `test_step_homes.py` walks it; prints the lines of the steps whose `why`
holds the given text, both walks. Throwaway. Usage: step_said.py <text in Step.why> [dump-ledger-substring]"""

import shutil
import sys
import tempfile
from dataclasses import replace
from pathlib import Path

from promptpotter.application.jobs.interlock import deploy_lock
from promptpotter.application.maintenance.landing import walk_steps
from promptpotter.application.maintenance.migration import steps_from
from promptpotter.application.maintenance.steps import STEPS
from promptpotter.config.paths import long_form
from promptpotter.infrastructure.landed import landing_key
from promptpotter.infrastructure.store.io import held_lock
from promptpotter.infrastructure.store.root import Root

HOMES = Path("tests/edges/step_homes")
text = sys.argv[1]
tmp = Path(tempfile.mkdtemp(prefix="r19c-said-"))
for home in sorted(HOMES.iterdir()):
    copy = Path(shutil.copytree(long_form(home), long_form(tmp / home.name)))
    root = replace(Root.from_env(), home=copy)
    walk = steps_from(home.name, landing_key(), STEPS)
    root.jobs_dir.mkdir(parents=True, exist_ok=True)
    deploy = held_lock(deploy_lock(root.jobs_dir), wait_s=0)
    for n in (1, 2):
        done = walk_steps(root, walk)
        if done.refused is not None:
            print(f"{home.name} walk {n}: REFUSED {done.refused}")
        for step, said in zip(walk, done.migrated, strict=False):
            if text in step.why:
                print(f"{home.name} walk {n}: {said}")
    deploy.release()
print("scratch", tmp)
```

### walk_to.py
```python
"""Throwaway: walk one committed home to the key before the last step; print where the run_wiring/resolved_run lines sit."""
import json, shutil, sys, tempfile
from dataclasses import replace
from pathlib import Path
from promptpotter.application.jobs.interlock import deploy_lock
from promptpotter.application.maintenance.landing import walk_steps
from promptpotter.application.maintenance.migration import steps_from
from promptpotter.application.maintenance.steps import STEPS
from promptpotter.config.paths import long_form
from promptpotter.infrastructure.store.io import held_lock
from promptpotter.infrastructure.store.root import Root

home = Path("tests/edges/step_homes") / sys.argv[1]
tmp = Path(tempfile.mkdtemp(prefix="r19c-walk-"))
copy = Path(shutil.copytree(long_form(home), long_form(tmp / home.name)))
root = replace(Root.from_env(), home=copy)
walk = steps_from(home.name, STEPS[-2].enters, STEPS[:-1])
root.jobs_dir.mkdir(parents=True, exist_ok=True)
deploy = held_lock(deploy_lock(root.jobs_dir), wait_s=0)
done = walk_steps(root, walk)
print("refused", done.refused)
for led in sorted(copy.rglob("cycle_events.jsonl")):
    print("==", led.relative_to(copy))
    for i, l in enumerate(led.read_text().splitlines()):
        d = json.loads(l)
        if d["record_type"] in ("run_wiring", "resolved_run", "cycle_minted"):
            print(i, d["record_type"], d.get("parent"), d.get("forked_at_offset"), "default_laid" in d, d.get("defaults_drift"))
deploy.release()
print("scratch", tmp)
```
