# h2c: link 3 stands proven; link 4, the page, waits on the operator's install

**Base** `22f815422` (`1749106d6` + h2's `32c877e05`, `3e403115f`, cherry-picked clean). `origin/main` is of 2026-12-18. **Tip** `arc/h2c` = `20811103d`; `wip/h2c` holds the same tree as two `wip:` commits. **Nothing lands before link 4:** no page is built, so no host is offered anything yet.

| Link | `promptpotter/` | webapp | `package_lines` | `test_lines` | `test_facts` |
|---|---|---|---|---|---|
| 3 `20811103d` | +163/-10 | +3 (generated) | 114753 → 114906 | 17524 → 17524 | 239 → 239 |

**LEAN:** net growth, as the brief expects: two request arms, one resource. No def on `ReadParams`: `enveloped` already answers sync and async rows (Symptom 3 was closed at base).

**Guards at base:** `def read_at` 1; `class ReadEnvelope` 1; `ActiveSessionResponse` has `address`, no `hop`; `resource` in `mcp/server.py`: nothing.

**Proof:** `gate.py --against 22f815422`: 33 checks, one red, `journeys`, on the known `test_a_waiting_send_names_holds_that_were_open` alone. `equals-main` green, every leg `UNMOVED` (five capo legs file no trace, so only their derived files compare). Digests equal. No fact, step, wipe, route, row or judge hunk.

**`tools/list`** (in-process sessions, handshake and 2026 wires):

| Page | Client | Tools | Resource |
|---|---|---|---|
| none | any | 65, byte-equal to base | not advertised |
| scratch | no `ui` | 65, byte-equal to base | list empty |
| scratch | `ui` | 67: + `show-run`, `read` | `ui://promptpotter/run` |

**Decided in-run**
- **The brief's "no command is a read row" is false by address:** `/commands/pause` parses as the `command` read of id `pause`. `read` refuses a command kind there, with Decision 11's sentence (`read_only`).
- With a page built, a client without `ui` still sees the `resources` capability (and, on the 2026 wire, the `ui` extension): the server advertises before it knows the client.
- Whether the page is built is asked once per session, at its opening.
- Views offered: leader, candidates, spend, heatmap, samples, optimizer; default leader and candidates. The input schema's enum lists them, not the description's prose.
- A bare campaign id is refused as a bare cycle id is.
- The display modes (`inline`, `fullscreen`) sit on the resource's `_meta.ui`, as the ext-apps types say.
- CHANGELOG is link 4's: its sentence is untrue until the page exists.

**Shared defs touched:** `host_server`'s `list_tools`, `call_tool`; `build_ts_types.py::main`.

## The two doors, per row
On a copy of `potter/resumed`'s home, offline network. For 32 of the 33 GET rows a host may call, the body equals the route's bytes, the validator equals its `ETag`, and asked again with it `read` answers `body: null` where the route answers 304. The 33rd, `backend-health`, stamps `checked_at`, so two asks of the route differ too: "unchanged" at neither door. Refused with the sentence: `api-tokens` (`host=False`), `cycle-export` (file), `cycle-events`, `feed` (streams). The three `POST` rows have no address.

First answer's bytes; every "unchanged" is 66 B:
hierarchy 13571; hierarchy-steps 93019; hierarchy-subtree 83021; cycle-dashboard 270440; cycle-round 31067; cycle-round-audit 35384; evidence 20713; dataset-cells 63722; campaign-pipeline 111197; config-map 71138; draft 127821; cycle-file 319390; dataset-pipeline 7697; answer 3210; activity 2507; cycle-files 1201; the rest under 1.5 kB.

`show-run`: no address pins the followed run; a named address and an id prefix resolve; a bare id and an unknown address answer "No run stands at …: read `hierarchy` for its address."

## One idle beat per view, at the server's side
Bytes are measured per call (66 B of answer text, without the JSON-RPC frame). **The calls are read off the hooks, not measured:** no page mounts them yet.

| View | Reads asked | Calls | Bytes |
|---|---|---|---|
| any (shared) | hierarchy, subtree, dashboard | 3 | 198 |
| Leader | + evidence, round | 5 | 330 |
| Candidates, Spend | shared alone | 3 | 198 |
| Heatmap, Samples | + dataset-cells | 4 | 264 |
| Optimizer | + round-audit, campaign-pipeline | 5 | 330 |

## Rows closed
**A host's page cannot ask "unchanged"**, struck in this commit. Re-test at base: HTTP alone framed the envelope; at the tip the MCP door frames the same one. It holds only once the chain lands with link 4.

## Rows to file
None.

## Symptoms
- `promptpotter/application/read_params.py::CommandParams`, `/commands/{command_id}`: a read's route and `POST /commands/{kind}` share one path, told apart by method alone, so an address alone does not say which it is. Root: the two routes' spelling.
- `promptpotter/application/read_params.py::ActiveSessionParams`: its docstring, a host tool's description, still says a null `hop`; the field is `address`.
- `promptpotter/application/host_surface.py::_jsonable` keeps a NaN on every other tool answer.
- `promptpotter/presentation/mcp/server.py::_answered` sends each other answer twice.
- Decision 4's held read would remove the beat; not built.
- A box older than a restarted server is told nothing of a changed contract.
- `HOST_VIEWS` (generated) has no reader until link 4.
- `common.md` says `--against /tmp/hb`; the gate's `--against` takes a revision.
