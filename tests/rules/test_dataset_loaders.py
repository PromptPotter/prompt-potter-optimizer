"""Rules of a dataset recipe's identity (`promptpotter/application/datasets/loaders.py::recipe_modules`)."""

from promptpotter.application.datasets import loaders, tabular_ingest
from promptpotter.domain import dataset_source
from promptpotter.infrastructure import dataset_hub


def test_a_recipes_identity_reads_the_code_it_imports_and_no_other() -> None:
    for recipe, imported, why in (
        ("table", {loaders, tabular_ingest}, "a recipe's identity missed code it imports"),
        ("columns", {loaders, dataset_hub, dataset_source}, "a recipe's identity missed the reader or cut it runs"),
        ("rows", {loaders}, "a recipe's identity took code it does not run"),
    ):
        assert set(loaders.recipe_modules(recipe)) == imported, why
