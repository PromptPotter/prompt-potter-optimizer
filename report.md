# fx1: 15 of 16 findings closed, 11 not built

Base `baf4ba819`, tip `9819e6c5` on `arc/fx1`, four commits. `origin/main` is `60157bde`, dated Fri Dec 18 12:00:05 2026 +0100.

| Commit | Findings | `promptpotter/` | `tests/` |
|---|---|---|---|
| `956aa4c9` connectors | 13, 15, 16 | +68 -28 | +36 -3 |
| `060b08be` scoring | 14 | +8 -8 | 0 |
| `10bdb151` webapp | 1, 2, 5 | +8 -8 | 0 |
| `9819e6c5` docs | 3, 4, 6, 7, 8, 10, 12, 17 | +8 -8 | 0 |

**Gate:** the full gate (`--py --web --against 276af8ceb`) at the tip is green, 32 checks; `equals-main` UNMOVED throughout. `--changed` was green per commit.
**Lines:** `package_lines` 112773 → 112813, exactly the +40 allowed. `test_lines` 16784 → 16817, `test_facts` 229 → 230. The ceilings are raised in commit 1.

- **13:** a DSPy program's own outage now leaves a hole. Only a parse, value or syntax error after a reply, found anywhere in the cause chain, is charged to the prompt. New fact `test_a_dspy_programs_raise_is_charged_for_the_reply_alone`: a wrong zero would be banked and replayed for good. Red at the base, green after.
- **14:** a text naming a cell's value beside its race terms is refused at the start. The base took all 6 bad texts I tried; the tip refuses the 6 and takes 12 good ones, the shipped ones among them.
- **15, 16:** the dbllmbench status is read off the harness's exit line (401, 402, 503 and 400 each class correctly), and a failed cell files its bill. The n8n half of 15 already stood at the base.
- **1, 2, 5:** "vs adopted" is the one spelling, and unselected dots draw as rings. `phase.py` already said "adopted".
- **7:** potter-self lines 49 and 69 were already right. **10:** the `p_better` at `race.py:342` was already gone. **17:** `cell_bindings` needs no line; the changelog already says `cell_terms` is gone.
- **8** edits `roadmap.md:706`, which `common.md` forbids and the stub assigns.
- **11 not built:** `money_on`'s unused `until` is in `infrastructure/store/read_model.py`, reserved for io1.

**Digests:** only potter's move, all from finding 3's two knob descriptions; no decision or prompt moves. Behaviour key 4fa2fb8831371d76 → 3fa4d973be1ecef4; treatment d8263a12460ffb26 → 92df1e46443d6c97. The estimator, capo, capo-pobb, gepa and levi stand. `vs_reference_name`'s served words changed, and `data-root.generated.json` was regenerated.
**First full gate:** one red, `offline-run`. Two words changed in `row_policy.py` had re-keyed capo, capo-pobb and gepa, so I put that file back. `wip/fx1` (`a4a61a2e`) still holds that older commit 4: land `arc/fx1`, not `wip/fx1`.
**Not run:** a whole DSPy compile with a live retriever, a full campaign for 14 (proven where the text is read), and a Docker build for 12 (a built wheel does carry both patches). 4 was walked on a scratch copy with a stand-in `sudo`, as far as the box key.

## Rows to file
- **Keyed texts still say "parent" for the adopted**: `race.py`'s reasons (~1030, 1037, 1076), `domain/ruler.py:159`, `domain/arms.py:195`, `row_policy.py:46,52`. Changing them moves keys or stored text.
- **Left of 10**: `family_ray_queries.py:15` names `encoded_path` (io1's folder); `dispatch-hub.md:257` says `L3_ESCALATION_TRIGGER` for `L3EscalationTrigger` (I was allowed one sentence of that file).

## Symptoms
- `connectors/dbllmbench.py`: when a stalled cell is sent again, its row files only the last attempt's bill. Suspected root: the bill is kept per attempt, not per cell.
