"""Every landing step walked over each home the code at a key before it wrote, by the defs `land-data` runs
(`promptpotter/application/maintenance/landing.py::pending_steps`, `walked_and_read`)."""

import shutil
from dataclasses import replace
from pathlib import Path

from promptpotter.application.jobs.interlock import deploy_lock
from promptpotter.application.maintenance.landing import pending_steps, walked_and_read
from promptpotter.application.maintenance.steps import STEPS
from promptpotter.config.paths import DEPLOY_LOCK, LANDED_SCHEMA_FILE, long_form
from promptpotter.infrastructure.landed import landed_as_stamped
from promptpotter.infrastructure.store.io import STAMP_FILE, held_lock
from promptpotter.infrastructure.store.root import Root

# Each home filed by the landing key its code wrote it under, and stamped at it (`tests/CLAUDE.md` § Step homes).
_HOMES = Path(__file__).parent / "step_homes"
# What a walk itself writes (the landed stamp, and the stamp its write moves), and the lock it runs under.
_WALK_WRITES = (LANDED_SCHEMA_FILE, STAMP_FILE, DEPLOY_LOCK)


def _bytes(home: Path) -> dict[Path, bytes]:
    return {p: p.read_bytes() for p in sorted(home.rglob("*")) if p.is_file() and p.name not in _WALK_WRITES}


def test_every_step_walks_each_older_home_to_a_root_that_loads_twice_as_once_and_every_translator_bites(
    tmp_path: Path,
) -> None:
    keys = [*(step.leaves for step in STEPS), STEPS[-1].enters]
    homes = sorted(_HOMES.iterdir(), key=lambda home: keys.index(home.name))
    bitten = set()
    for home in homes:
        # Long-form, as `paths.py::home_from_env` hands every process its home: an inner tree nests past MAX_PATH.
        copy = Path(shutil.copytree(long_form(home), long_form(tmp_path / home.name)))
        root = replace(Root.from_env(), home=copy)
        stamped = landed_as_stamped(root.jobs_dir)
        assert stamped is not None and stamped.key == home.name, f"{home.name}: no stamp at its own key: {stamped}"
        walk = pending_steps(root)
        # As `deploy-linux/update.sh` runs a landing: under the deploy lock it holds.
        deploy = held_lock(deploy_lock(root.jobs_dir), wait_s=0)
        once = walked_and_read(root, walk, reset=False)
        assert once.refused is None, f"{home.name}: {once.refused}"
        bitten |= {step for step, said in zip(walk, once.migrated, strict=True) if "nothing to translate" not in said}
        deploy.release()
        before = _bytes(root.home)
        again = walked_and_read(root, walk, reset=False)
        assert again.refused is None, f"{home.name}: a step refused its own output: {again.refused}"
        counted = [said for said in again.migrated if "nothing to translate" not in said]
        assert not counted, f"{home.name}: a second walk counted: {counted}"
        assert _bytes(root.home) == before, f"{home.name}: a second walk moved a byte"
    oldest = keys.index(homes[0].name)
    unbitten = [step.why for step in STEPS[oldest:] if step.translate is not None and step not in bitten]
    assert not unbitten, f"no home from {homes[0].name} on makes these steps count; add one at their key: {unbitten}"
