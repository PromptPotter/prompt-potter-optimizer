"""r19b link B throwaway: each shipped template beside a twin stating its unset fields as '' (equal render)."""
import dataclasses
import promptpotter.application.maintenance.landing  # completes the registries
from promptpotter.infrastructure.store.root import Root
from promptpotter.config.paths import enter_home
from promptpotter.application.optimizer_manifest import bench_choice, select_optimizer
from promptpotter.domain.optimizer_template import OptimizerPromptTemplate

enter_home((root := Root.from_env()).home)
for name in ("potter", "capo", "capo-pobb", "gepa", "levi"):
    sel = select_optimizer(bench_choice(root, name), root)
    base = sel.prompt_hashes()
    for key, tpl in sel.manifest.resolved_prompts.items():
        unset = [f for f in OptimizerPromptTemplate.model_fields if f not in tpl.model_fields_set]
        twin = OptimizerPromptTemplate.model_validate({**tpl.model_dump(exclude_unset=True), **dict.fromkeys(unset, "")})
        assert twin.render() == tpl.render() and twin.prompt_fields() == tpl.prompt_fields()
        man = sel.manifest.model_copy(update={"resolved_prompts": {**sel.manifest.resolved_prompts, key: twin}})
        hashes = dataclasses.replace(sel, manifest=man).prompt_hashes()
        runs = [n for n in base if base[n] != hashes[n]] or "equal"
        print(f"{name:10s} {key:28s} unset={len(unset)} stated={sorted(tpl.model_fields_set)} -> {runs}")
    print(f"{name:10s} hashes {base}")
