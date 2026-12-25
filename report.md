# sc10: commits 21 to 27

Series `040ed82a7` over `60157bdea`, laid again on `arc/sc10` (`e632f6cc6`). The checker finds a fault in **21 and 22**, both from one cause in commit 20. 23, 24, 25, 26 and 27 are ok. Reading finds three texts that are false or ahead at their commit (23, 24, 26). No real fault of the end state was found.

## Faults the checker names (`faults.json`)

| commit | what | cause | change of the plan |
|---|---|---|---|
| 21, 22 | `page types` and the hook's `tsc`: `webapp/lib/served-values.generated.ts` does not fit the types | Follows from **20**, which lays the file of a much later state: it has `fix_axis` (code: 29), `regraded` and `host` (41), and lacks `RunStanding.lift`, which the code drops only at 40. 26 then lays a copy older than 20 (no `press`, which 20 brings), 28 one that fits again. | In **20** lay commit 28's copy of the file without its two `"fix_axis"` entries. Take the file out of **26** and **28**; 29 brings `fix_axis`. |

- Proof: that copy type-checks with 0 errors on the trees of 20 (`arc/sc9`), 21 and 22. It is the copy the checker itself settled on for 23 to 27, and it stands on `arc/sc10` from 23 on.
- 23 to 25 carry the same misfit in the series. The checker passes them only because its search for a fitting copy reaches 28 from 23 on, not from 21 or 22.
- The proof is of the types. I did not regenerate the file from an offline run at commit 20.

## Text that is not true at its commit, or belongs to another

| commit | what | change of the plan |
|---|---|---|
| 26 | `docs/developer/stable-api.md` § 4 says `dispatch/facade.py::injection_table()`. The function stands in `injections/registry.py` until 36 moves it. | That line's hunk from 26 to **36** |
| 26 | same file, § 5: "one arm that cannot run refuses the whole answer (`payload_invalid`), and the round still holds". The code for it (`runner/round.py::_arms_refusal`) comes with 32. | That clause from 26 to **32** |
| 24 | `bigbench-multistep-arithmetic-d22x4/8b/README.md` 24-25: "A seat of an L4 panel is graded by this same evaluator: each seat reads its own dataset's." At 24 the panel's own `em_match` still grades every seat (`promptpotter-self/family.yaml` 147). | That sentence from 24 to **25** |
| 23 | `code-debt-cleanup.md`: row and section R37 (what a scored cell costs the event loop) have nothing to do with traces. Its clause "an L4 seat pairs no origin and walks no sibling" is true only from 25. | R37 from 23 to **22**, that clause to **25**. R39 stays. |
| 23 | `CHANGELOG.md`, bullet "**`update.sh`** copies the data root before each upgrade…": that behaviour came with 2. | The bullet from 23 to **2**. 23 keeps only "It installs what `.env` asks for, so run it once after setting `TRACE_VIEWERS`". |
| 26 | `stable-api.md` § 5, "over the adopted, the last crowned candidate (`vs_reference`)": true, but not about fixed labels. | Small: to the commit that brings the word, 11 or 16 |
| 21 | the head line of `host_surface.py` loses the word "resources", which were gone from the MCP server by 19. | Small: to the commit that removed them |

Every `file.py::name` cited in a line added by 21 to 27 (68 citations) was looked up as a definition in its own commit's tree: only the `facade.py` one above is missing.

## Passing states

- No hunk of ten or more lines in 21 to 27 is laid only to be replaced.
- Lines later gone (over 25 characters, absent at 47): 21: 4, 22: 10, 23: 0, 24: 3, 25: 24, 26: 8, 27: 0. Apart from the texts above, they grew naturally: imports, call shapes and docstrings that 28 to 47 extend.
- 26 and 27 touch the same text: 27 rewrites a comment and a `form=` sentence in `matchers.py`, and one CHANGELOG line, that 26 lays or leaves. 27 is a change of its own, so this can stay.
- 25 adds the lever `crown` to Potter's row, which its message does not name (wording below).

## Messages and list lines to mend

Subjects and body lines are true at their commits. Two could say more:

- **25**, body, add: "An outer run may vary how sure a crown must be, and an arm off its row's menu is refused before a cell."
- **22**, body, add the reason for `domain_any_maps` 50 to 51, which `CLAUDE.md` asks for on a raise.

| commit | last column of the list | my wording |
|---|---|---|
| 21, 24, 25, 26 | true, and what a user notices first | none |
| 22 | "opens as fast as a new one" says too much: a start stops re-reading old campaigns | a start no longer re-reads every old campaign, a long-running server stays small, and requests right after its start no longer fail |
| 23 | true, but leaves out that it is off by default | your runs can appear in Langfuse and MLflow once you name the viewer; nothing is sent before |
| 27 | too wide: `em_match` and `aime_match` keep their example | prompts for fixed labels and for `####` numbers no longer show an example answer a model could copy |

## Tests at commit 27 (on `arc/sc10`)

- `gate.py --only pytest`: green, 51.5 s.
- `gate.py --only vitest`: green, 2.6 s.
- No red test, so nothing to class as too early, too late or real.
