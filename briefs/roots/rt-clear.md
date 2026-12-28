# rt-clear, second pass: the same end state, in a smaller shape

**Read this part first; the first brief stands below it.** Your work is on `origin/wip/rt-clear` (tip `1cdc43e074`): it does what was asked and it grew by 70 lines, so it was rightly not pushed as done. It is taken once it is no larger than its base. Start by rebasing it, squashed to its two commits, onto the new base: `4f4716856c` on `origin/base/roots17` (three changes landed meanwhile; `pipeline_resolve.py::resolved` is one of them).

**What stands and stays:** a clear reaches the value whichever layer set it (`Lay.PATCH`, the null kept for the fold below); a key no run goes without refuses its null at its field; the declared axes read off the laid document; a dotted node key is one key; `label=` refused by name; the page's commit; the comparison's patch between two treatments.

**What is too much, and the shape that replaces it.** Whether a null cleared anything is judged by resolving the whole run twice and comparing (`Resolution.runs`, `idle_clears`, `refuse_idle` at four doors, each building its own "without the edit": `laid_session` calling itself, `root_plans` laying a session for the clears alone, `draft_patch` building a third pipeline and weeding with `without`, `launch_resolution` split off for it, `clears` walking the patch). But the fold is where a null meets what stands below it, so **the fold already knows whether anything stood there**: a null of the edit's own layer that finds no key in any layer under it clears nothing, and is refused there, once, by its path, for every door. No second resolution, no list of idle paths, no weeding.
- A value nobody set, that runs because it is a default, is such a case: nobody set it, so there is nothing to clear. It is refused with the same sentence, or let through if refusing takes a second mechanism: such a clear asks for exactly what runs. What must never pass in silence is a name nobody declares, and a value that goes on running after its clear.
- A null whose layers lie in two folds (a node's call: the campaign's over the dataset's over the backend's) is judged by the last of the two.
- `Resolution.runs` may stay if the config map reads better with it than without; not for the clear.
- The test keeps its one table of doors and shrinks with the mechanism.

If the fold cannot say it, stop and write why in ten lines: do not build a third way.

**Done means:** `promptpotter/` at or below the base in lines and in functions, tests at most 35 lines up with one fact, the same table of doors as before in the report (only what differs from the first pass), the pictures as they were. The gate, the legs and the behaviour keys as in the first brief. Push `arc/rt-clear`.

---

# rt-clear: a cleared setting is cleared, or its press says why not (R41)

Base: `d4dfe7ef0f` on `origin/base/roots15`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0, `docs/specs/backbone-v2.md`, R41 in `docs/specs/code-debt-cleanup.md`.

Every change of a campaign's settings is one `ConfigPatch` (`campaign_config.py`), and `null` in it clears a value. An independent reader ran every door by script and found that a clear often reaches nothing, and that nobody says so.

**The root.** A clear is filed at one layer, while the value it names stands in another that no null reaches: a dataset states its nodes in the `pipeline:` half of its file, below the campaign's layers. So the clear is filed or dropped, and the value runs.
- A check-in on a dataset: emptying a value the dataset sets files `{}` and the page's box fills again; the same for an evaluator's part and an optimizer node's knob, which `new NAME --set` does clear.
- `new NAME --set config.pipeline_overlay.llm_only.temperature=null` still runs 0.0, though the help on `--set` names exactly this "to drop the dataset's own".
- A fork: a null over such a value, over a model or over a whole node answers "clean", starts a paid fork and runs the settings unchanged.
- A comparison: a campaign that cleared its dataset's knob, copied beside other roots, gets the knob back (`mint.py::root_lay` lays the source's treatment over the act's; it is a patch between the two, nulls kept). Copied alone it is right. The comparison then reads another treatment than the one it names, unsaid.
- A null under a name nobody declares (`evaluator.nope`, `optimization.nodes.nope`, `optimizer_narrowing.nope`) previews clean, starts a paid run and changes nothing. Under `pipeline_overlay` the same slip is refused by its path.

**The end state, one rule at one place:** laid over whatever stands below it, a clear either changes what runs, or is refused by its path. A key that cannot be without a value (a model, `optimizer`, a formula's `fitness`, a whole block) is refused in the same words at the preview and at the press, never as a server error: today `evaluator: null` on a fork and `optimizer: null` on a root raise where the payload should refuse. The fold that runs a campaign and the preview that shows it are one function; if they are two, that is part of the root.

**Beside it, in the same files:** the terminal splits the dot in a node's own key, so `resume --set config.pipeline_overlay.llm_only.output_schema_descriptions.answer=…` is refused while the refusal lists that very key: under a node's call the rest of the path is one key. `--root b:label=x` is taken and ignored: refuse it by name.

**The second row of R41:** a schema written at a check-in on a saved dataset serves no row for its descriptions, because `pipeline_resolve.py::Resolution.declared` reads the schema off the dataset's definition alone. The declared axes are read off the laid document, as everything else is. When both rows close, the root goes with them.

**On the page, in the same place:** `IngestConversation.tsx::RefusalDoors` draws two links with nothing between them, so they read as one address; and a refusal's path stands there in raw backticks. The sentence stays whole for the terminal and REST; the page draws what stands between backticks as code, by the one helper that already does so elsewhere, if there is one.

**Smaller, or say why not.** The readers that mend a clear by hand should go (`git grep -n "is None" -- promptpotter/domain/cycle_config.py promptpotter/application/datasets promptpotter/application/initialization/mint.py` is where to start). Fewer functions; lines at most even.

**Files:** `domain/{campaign_config,cycle_config,pipeline_params,layer_fold}.py`, `application/datasets/`, `application/initialization/mint.py`, `application/pipeline_resolve.py`, `presentation/cli/commands/`, the check-in's page where a box is emptied. Other chains work in `application/scoring/`, `application/evidence/`, `domain/{evaluator,scoring,pipeline_params}.py` and in `pipeline_resolve.py`'s `resolved` and `Resolution.evaluator`: there a renamed import and nothing else.

**Proof.** One property through the real doors with offline sends, as a throwaway: for every path a door may set, a clear changes the resolved run or is refused, on a shipped dataset, an upload, a fork at a named candidate, a fork of a fork and a copy beside other roots. One check stays in the suite, and only one, since a clear that reaches nothing is silent and pays for a run. No optimizer's decision, request or key moves. Pictures, light and phone: the check-in and the fork panel before and after a box is emptied.

At most two links. In the report: a table of doors by kind of path, before and after; every word a user sees that changed.
