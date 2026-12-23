# m1: a resource is a read row at its address

**VERDICT.** By default this is **no chain of its own**: it is link 6 of `r24i`, which lands the one parser
(`read_at`) the resource door reads, and shares `read_params.py`, `host_surface.py` and `cli/main.py` with it.
Overlapping files make one chain. Dispatch this brief only on the lead's choice of the alternative below.

**ROOT: R24**, row **Two doors to one read at the MCP door**.

## The alternative: the second door goes (READY at `f19fb7f59`)
**The root sentence:** a host reads a value by its row's tool; the hand-wired resource beside one tool is deleted.
It removes a capability a host has today (campaigns and cycles listed as resources), so it runs on the operator's word.

**One link, no key.** Model: Sonnet (a decided deletion). Chain id `m1`. Push only `wip/m1`, `arc/m1`, `out/m1-report`.
**BASE:** `origin/release/next` at your claim; read at `f19fb7f59`.

**FILE SET:** `promptpotter/application/host_surface.py` (`RESOURCE_PREFIX`, `RESOURCE_TEMPLATE`, `HostResource`,
`resource_uri`, `ListResources`, `ReadResource`, `_host_resources`, `_read_resource`, and the `quote` / `unquote`,
`HierarchyParams`, `HierarchySubtreeParams`, `HierarchyCampaign`, `HierarchyCycle` imports they alone hold);
`promptpotter/presentation/mcp/server.py` (`list_resources`, `list_resource_templates`, `read_resource` and their
three `on_…` arguments); `promptpotter/presentation/cli/main.py` (the `mcp` verb's help: "campaigns and cycles as
resources"); `promptpotter/{application, presentation}/CLAUDE.md` where they name the resource.

**WAITS-ON** (any false: stop):

| Guard | Check | Must print |
|---|---|---|
| the operator's word for the removal | said in your claim | yes |
| the door stands | `git grep -c "RESOURCE_PREFIX" <BASE> -- promptpotter` | `host_surface.py` 5 |
| no test or judge names it | `git grep -cE "ReadResource|ListResources|read_resource|resource_uri" <BASE> -- tests scripts` | nothing |
| B2 and E1 are landed, or neither has `cli/main.py`'s `mcp` row open | the dispatcher's check | said |

**Change.** Delete the defs above. The server declares no resource handler.
**Probes.** `git grep -cE "RESOURCE_|HostResource|resource_uri|_read_resource|_host_resources" -- promptpotter` →
nothing. `git grep -c "resource" -- promptpotter/presentation/mcp/server.py` → nothing.
**Proof.** `gate.py --changed`; `scripts/gate.py --against <BASE>`: every leg `UNMOVED`. A printed throwaway: the
server's `initialize` answer at base and tip, differing by the resources capability alone.
**Stop-if.** A leg or a doc's worked example reads a resource: name it.

**What moves.** L, T, P, B hold (no route, no served model); no Step. No seat is voided.
**Never beside:** r24k, r24i, C2 (`host_surface.py`). After this, r24i has five links and its guard on
`RESOURCE_PREFIX` reads "nothing".

## For the lead
- **M1.** Generalise (r24i link 6; after r24g) or delete now (this brief). Generalising is the north light's end shape
  and keeps the listing; deleting is smaller and closes the row today. A page a host draws would read by address
  only if the host forwards a view's `resources/read`, which no run has shown.
- The installed SDK's server holds no subscription handler; neither form adds one.

## Report
The probes before and after; `--against <BASE>` per leg. **Ledger hunk:** strike the row. **CHANGELOG:** the host door
lists no resources; every value is read by its tool. **Symptoms** (owed even if empty).
