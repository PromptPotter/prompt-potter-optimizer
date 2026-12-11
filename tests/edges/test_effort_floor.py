"""An optimizer llm node's effort floor (`application/optimizer_manifest.py::_effort_floors`): laid off its
model's catalogue row as that row stands at the selection, never as a cached selection read it."""

from promptpotter.application.optimizer_manifest import ManifestSelection, bench_choice, select_optimizer
from promptpotter.infrastructure.llm.model_catalogue import host_catalogue
from promptpotter.infrastructure.store.root import Root


def floored(*refused: str) -> tuple[ManifestSelection, dict[str, str | None]]:
    """CAPO's selection under a host catalogue whose row of each llm node's model refuses *refused*, beside
    each such node's laid ``reasoning_effort``."""
    host_catalogue().unlink(missing_ok=True)
    root = Root.from_env()
    models = {str(n.current_config.model) for n in select_optimizer(bench_choice("capo"), root).schema.declared_nodes}
    rows = "".join(
        f"  {model}:\n    profile: {{refuses_efforts: [{', '.join(refused)}]}}\n"
        "    accepts: {reasoning_efforts: [none, low, medium, high], context_length: 200000}\n"
        for model in sorted(models - {"None"})
    )
    host_catalogue().parent.mkdir(parents=True, exist_ok=True)
    host_catalogue().write_text(f"models:\n{rows}", encoding="utf-8")
    chosen = select_optimizer(bench_choice("capo"), root)
    return chosen, {n: chosen.node_config(n).reasoning_effort for n in chosen.llm_nodes}


def test_a_selection_lays_the_floor_its_models_row_files_now_and_again_once_the_row_moves() -> None:
    # A node sent below its model's measured refusal is refused by the provider, every call of the run.
    _, laid = floored("none")
    assert laid and set(laid.values()) == {"low"}, f"guard: no llm node takes a floor: {laid}"
    # One process, the manifests unmoved: a selection cached on them alone would lay the first row's floor.
    _, moved = floored("none", "low")
    assert set(moved.values()) == {"medium"}, f"the row's new refusal laid {moved}"
