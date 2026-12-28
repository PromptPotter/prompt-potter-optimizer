# rt-stamp: what a campaign was made with is not what somebody types now

Base: `d5b7bf1be7` on `origin/base/roots23`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0 and § 0.5, and the `CLAUDE.md` of each folder you edit.

One missing distinction shows as five faults, each reproduced on an offline world at `f9e363879b`. A layered setting carries a stamp of who laid it (`promptpotter/domain/layer_fold.py`); two readers ask the stamp a question it cannot answer. Build the shape in which each question has its answer, net smaller; five separate repairs are not wanted.

1. **A clear outlives the value it cleared.** A dataset sets `top_p: 0.9`; clear it at a check-in or with a `null` in a new campaign's config; then the dataset drops the line. The check-in can no longer be opened, edited or started, only discarded ("nobody set a value there, so there is nothing to clear"), and the campaign refuses resume, fork, `from=` and a check-in from it in the same words. Wanted: only the patch pressed now may be refused for meeting nothing; a clear already on file that meets nothing is simply met. A definition that changed is then named as that, as before `ecadd51275`.
2. **A campaign made under a grant is refused resume, fork and `from=` once the grant is gone**, because `application/free_tier.py::free_tier_refusal` reads the values it was minted with as typed now ("`config.sp_budget_origin` takes 20"). Wanted: what it was minted with stands, under the ceiling that binds it; what is typed at this press is what the tier asks about.
3. **The same question at every press.** A mint, a root, a resume and a fork ask it of the values their own press carries, in one place.
4. **A free account can run no optimizer but potter**: the tier's node settings (`assets/free_tier.yaml`) are laid under any optimizer, so gepa, capo and levi are refused with "optimization.nodes names ['adaptive_queue'], which optimizer 'gepa' does not declare", which the person never typed. Wanted: a setting of a node is laid where the optimizer has that node.
5. **A refused level names the wrong path**: `reasoning_effort: high` typed on `optimization.nodes.l1_generate` is answered with "`config.optimization.call_target` takes none". Wanted: the path of the value that was typed, never one found by comparing model names.

**Proof:** each of the five as a small offline script, before and after, in the report. Clears carry through a fork, a fork of a fork, a resume and `from=` as they do today (some 50 clears were tried and held). No optimizer's request, decision or key moves. No new test unless a loss is silent and cannot be undone (`tests/CLAUDE.md`).
One link, or two if the clear and the tier turn out to share nothing.
