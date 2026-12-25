"""What an inner campaign is filed under (`promptpotter/application/inner/spawn.py::inner_campaign_id`)
and the treatment it runs under (`application/optimizer_manifest.py::ManifestSelection.treatment`)."""

from dataclasses import replace

from factories import fact_root

from promptpotter.application.datasets.authored import defaults_config
from promptpotter.application.inner.spawn import arm_edit, inner_campaign_id
from promptpotter.application.optimizer_manifest import bench_choice, select_optimizer
from promptpotter.config.prompt_blocks import PackShelf
from promptpotter.domain.l4.cells import Seat
from promptpotter.domain.prompt_block import Presumption
from promptpotter.shared.errors import InputAuthor

_INNER = "justlogic/d234"


def test_the_inner_campaign_id_separates_candidates_and_cells() -> None:
    root = fact_root()
    potter, capo = (select_optimizer(bench_choice(root, name), root) for name in ("potter", "capo"))
    c1 = {"l1_generate": {"instruction": "widen the axes"}}
    c2 = {"l1_generate": {"instruction": "narrow the axes"}}
    mutated = {"capo_mutate": {"instruction": "Rephrase [{{instruction}}] to {{task_description}}."}}
    breaching = {"l1_critique": {"layout": {"thinking_style": ["no_such_panel"]}}}
    k, j = Seat(kind="seat", id="k"), Seat(kind="seat", id="j", run_seed=1)
    # Each row: two inner campaigns that must never merge, their measurements banked under one id with no error.
    for what, one, other in (
        ("two candidates differing in one override field", (k, c1, potter), (k, c2, potter)),
        ("a candidate and the floor arm", (k, c1, potter), (k, {}, potter)),
        ("two optimizers' arms", (k, {}, potter), (k, mutated, capo)),
        ("a refused layout arm and the floor arm", (k, breaching, potter), (k, {}, potter)),
        ("two cells under one candidate", (k, c1, potter), (j, c1, potter)),
    ):
        ids = [inner_campaign_id(_INNER, s, arm_edit(e, InputAuthor.OPTIMIZER), sel) for s, e, sel in (one, other)]
        assert ids[0] != ids[1], f"{what} share one inner campaign"
    held = frozenset(Presumption), PackShelf(install=root.block_packs, account=None), defaults_config(root)
    rewalked = capo.manifest.model_copy(update={"initial_population_walks": "alone"})
    assert replace(capo, manifest=rewalked).treatment(*held).digest != capo.treatment(*held).digest, (
        "a manifest walking its initial population apart ran under the treatment of one racing it"
    )
