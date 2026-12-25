# fx9: six findings of rv4 and rv5, four commits

Base `2fbe1c606` (`arc/ln28`), tip `arc/fx9` = `17cc45c1c`. Every proof is offline, on both trees. No paid call. No test added, removed or edited.
Each commit's base output reproduces its finding. The evidence commit comes first because it frees the lines the others use under the ledger's ceiling.

| finding | commit | base -> tip, one output line each |
|---|---|---|
| rv4 1, a long reply counted in bytes | `0224587f` harbor | limits 28000 and 35000: `commands run 3/14`, a paid summary on each later turn -> `14/14`, one summary. 40000: `14/14` on both |
| rv4 4, one unsent row makes the set-aside unknown | `f13b1b19` bench | nine sent, one not: `aside usd=None; next send refused NO_RATE` -> `aside usd=0.02 tokens=1500; next send goes`. No row sent: unknown on both |
| rv5 2, a null under a shipped default | `17cc45c1` config | `--set`, `--root` and `--config`: `Error: optimization.arm_gate: Field required` -> exit 0, `arm_gate=off`, `demo=0` |
| rv5 3, a split campaign refuses the whole read | `a6ca08da` evidence | `evidence justlogic/d234`: `REFUSED log_criteria_differ` -> B read, A in `unread_subjects`: "two evaluators grade it, one its origin and one its fork, so it is read alone" |
| rv5 5, one answer, two formulas | same | A alone: answer `evaluator_2aafa22a`, bench row `evaluator_80c61454` -> both `evaluator_2aafa22a` |
| rv5 6, the words of `graded_by` | same | "whose campaign's evaluator" -> "whose cycle's evaluator" |

## Roots
- **Harbor:** `_AgentModel._sized` counts a reply it was billed for at that bill's output tokens, wherever a history repeats it. Text nobody counted stays in bytes.
- **Bench:** `line.py::_to_send_again` prices a row no send of which left at the mean of the pass's sent rows; `recorded_amount` answers None for it. A row whose sends no door counted, or none billed, stays unknown.
- **Config:** `ConfigLayers.folded` lays its fold over `defaults.yaml` once more. REST was not driven: its start files the `MintCampaignPayload` that `--root` files. A fork can name only `budget`, `nodes` and `evaluator` text, so it can send no null over a shipped default (by reading).
- **Evidence:** `comparison_grader` is the one owner: the oldest campaign that one evaluator grades whole. `_compared` is deleted. The campaign answer went the same way: `None, not read` at base; now a verdict over the other roots with a note naming A, or `apart` where fewer than two are left.

## Lines (base -> tip)
`promptpotter/` +79 -80. `package_lines` 113046 -> 113045 (ceiling 113046; each commit is under it). `test_lines` 16907 and `test_facts` 232, both unmoved. Webapp: generated types only.

## Gates
- Per commit, `--changed --against 2fbe1c606`: 31 of 32 checks ok at `a6ca08da`, `0224587f` and `f13b1b19`. `17cc45c1` has the full gate alone.
- Tip, `--py --web --against 2fbe1c606`: 31 of 32 ok. The red one each time is `equals-main`, on the legs below and no other.

## Digests
`offline_run.py --digests`: equal at base and tip.
`equals-main` reads `potter/graders-capped` MOVED in all four gates, and `-reversed` in the full one: `backend_cells`, and the derived files that show it. The legs do not repeat themselves, so this is not the chain: run alone, the unchanged base counts 156, 157, 155, 155 (reversed 155, 157, 155, 156, 155, 155) and the arc 155, 155, 156, 155 (reversed 155, 157, 156, 156, 155, 156). The base entry filed here is a 156, so a usual 155 reads as moved. It is also red at `0224587f`, which touches `harbor.py` alone.

## Rows to file
- `potter/graders-capped` and `-reversed` count one or two backend cells more or fewer from run to run on one tree, so `equals-main` can be red on any landing. The holdout is not mine to edit.
- `--set config.optimization.budget.usd=null` is accepted and changes nothing, on both trees: the budget model drops a null.
