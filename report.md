# kc1: a connector says which call keys it sends

Base `2fbe1c606`, tip `cd942465f` on `arc/kc1`, one commit. One row closed, none filed.

**How.** `Connector.sent_keys(node)` states each call key a node's cells carry and to which providers. It replaces
`price_capped_on`, which was the same fact for one key. The resolve lays it on the schema (`PipelineSchema.sends`). Readers:
the default host pin, the refusal at a start, the setup rows, the effort floor, and the price a cell is held at.
Harbor's own refusal of `route_order` on a direct provider goes: the one refusal covers it.

**Re-test** (scratch script, TermNorm's own `/pipeline`, a clone at `7e1ac42`):

| start | base | tip |
|---|---|---|
| termnorm + `route_order` | starts | refused, naming key, node and `max_price` |
| termnorm + `top_p`; `max_price` on groq | starts | refused |
| harbor + `seed`; `route_order` on groq | starts | refused |
| default pin, termnorm / harbor | Groq / Groq | none / Groq |
| setup rows, backend serving `route_order`, `top_p` | both shown | neither |

All 65 shipped and research definitions pass the start checks before and after.

**Definitions whose banked rows no longer replay: 3** — `email-tagging`, `justlogic/d234`, `justlogic/d234-held`. No research one.
Banked rows themselves were not counted: this desk holds no archive.

**Requests.** Of about 3,900 recorded optimizer requests, 25 texts and 8 id lists moved, all in potter's crossed and rebased
legs; no route or setting did. They quote ids and readings drawn from ids. Control: base with only the pinned host's name
changed moves requests in the same legs. The `/matches` body no longer carries `route_order`, which TermNorm dropped.

**Gate** `--py --web --against <base>`: 31 of 32 green. `equals-main` is red as briefed: every leg's cell keys moved, and with
them the seeded `p_best` draws and some orders, elections and eliminations. Same control: 51 of 63 potter legs move decisions
beyond ids, 48 here. That control ran potter alone; capo-pobb, controlled and nested also moved and have none.

**Digests.** Estimator, all five treatments, behaviour keys and the landing key moved.

**Lines.** package_lines 113,046 → 113,125, p_reads 280 → 282, test_lines 16,907 → 16,908, test_facts 232 → 232; three ceilings
raised, reasons in the commit. No fact added. `tests/world.py` lays a model only on a node whose connector sends one.

**Decided in-run.** An open search axis on an unsent key is refused too. The doc hunks were laid by a script, not the Edit tool.

## Call keys by connector (read from each one's code)

| key | termnorm | harbor | dbllmbench | dspy | n8n | promptpotter |
|---|---|---|---|---|---|---|
| provider | yes | yes | yes | no | no | yes |
| model | yes | yes | yes | yes | no | yes |
| temperature | yes | yes | not anthropic | yes | no | yes |
| max_tokens | yes | yes | yes | yes | no | yes |
| reasoning_effort | not anthropic; not `llm_ranking` | yes | yes | no | no | yes |
| seed | not anthropic; not `llm_ranking`, `entity_profiling` | no | no | no | no | yes |
| top_p | no | yes | no | no | no | yes |
| route_order | no | gateways | gateways | no | no | yes |
| max_price | openrouter | no | no | no | no | no |

Each "no" is refused at a start now. The start check itself was run for the termnorm and harbor cases in the table above
alone; at base harbor's `route_order` on a direct provider passed it and was refused later, by its spend bound.

## Rows closed

- **A call key the backend never sends is taken in silence** (R23)

## Rows to file

None.

## Symptoms

- `promptpotter/connectors/termnorm.py` `_SENT`, `_DROPPED`: a copy of what TermNorm's steps hand on, so a change there must
  move it. Root: TermNorm serves `accepts` per node (R23's remaining row).
- A resumed run whose filed point already names a pinned `route_order` keeps it; not run, read from the code.
