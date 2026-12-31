"""What an inner campaign is filed under (`promptpotter/application/inner/spawn.py::inner_campaign_id`)
and the treatment it runs under (`application/optimizer_manifest.py::ManifestSelection.treatment`)."""

from dataclasses import replace

from factories import fact_root

from promptpotter.application.datasets.authored import defaults_config
from promptpotter.application.inner.spawn import arm_edit, inner_campaign_id
from promptpotter.application.optimizer_manifest import bench_choice, select_optimizer
from promptpotter.domain.l4.cells import Seat
from promptpotter.shared.errors import InputAuthor

_INNER = "justlogic/d234"


def test_the_inner_campaign_id_separates_candidates_and_cells() -> None:
    root = fact_root()
    capo = select_optimizer(bench_choice(root, "capo"), root)
    c1 = {"l1_generate": {"instruction": "widen the axes"}}
    c2 = {"l1_generate": {"instruction": "narrow the axes"}}
    mutated = {"capo_mutate": {"instruction": "Rephrase [{{instruction}}] to {{task_description}}."}}
    breaching = {"l1_critique": {"panels": ["no_such_panel"]}}
    k, j = Seat(id="k"), Seat(id="j", run_seed=1)
    # Each row: two inner campaigns that must never merge, their measurements banked under one id with no error.
    for what, one, other in (
        ("two candidates differing in one override field", (k, c1), (k, c2)),
        ("a candidate and the floor arm", (k, c1), (k, {})),
        ("two optimizers' arms", (k, c1), (k, mutated)),
        ("a refused panel set and the floor arm", (k, breaching), (k, {})),
        ("two cells under one candidate", (k, c1), (j, c1)),
    ):
        ids = [inner_campaign_id(_INNER, s, arm_edit(e, InputAuthor.OPTIMIZER)) for s, e in (one, other)]
        assert ids[0] != ids[1], f"{what} share one inner campaign"
    config = defaults_config(root)
    rewalked = capo.manifest.model_copy(update={"initial_population_walks": "alone"})
    assert replace(capo, manifest=rewalked).treatment(config).digest != capo.treatment(config).digest, (
        "a manifest walking its initial population apart ran under the treatment of one racing it"
    )
