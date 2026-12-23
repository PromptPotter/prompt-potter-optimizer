# r24i: a read is a row, asked at its address from every door; no door holds a read of its own

**NOT READY** at `f19fb7f59`: r24g, r24k, E1 and B2 are not landed, and rulings I1 to I3 are open (§ For the lead).

**ROOT: R24** (`docs/specs/code-debt-cleanup.md`). **The root sentence:** every read is one `ReadParams` row; its
address is its route, filled; one parser turns an address into the row's call, and the terminal's verb, the host's
resource and the route are printings of it. No door wires a read by hand, and none describes one a second time.

**Rows it dissolves** (§ R24): **Three terminal reads have no row** (links 3 to 5) · **Two doors to one read at the MCP
door** (link 6; filed to chain m1, folded here because it shares the parser and three files). **Rows out:** every
other row tagged r24i (§ For the lead I3).

**Six links.** Model: Opus. Chain id `r24i`. Push only `wip/r24i`, `arc/r24i`, `out/r24i-report`. No paid call.
**BASE:** `origin/release/next` at your claim. Read at `f19fb7f59`: the def is the cite. **Recount at your base.**

**FILE SET** (any other file is a cut):
- `promptpotter/application/read_params.py`: `ReadParams` (one def of a route's slots, `read_address`), `read_at`
  beside `PARAMS_FOR_READ`, up to three new rows. (12-23, with r24g: both defs land here, since nothing at r24g's tip
  reads a Python printing; r24g lands the browser's, `webapp/lib/api/reads.ts::readUrl`, which this chain does not
  open. The name is the lead's: eleven rows hold a wire field `address`, the cycle's, after r24g.)
- `promptpotter/domain/command_kinds.py::ReadKind` (up to three members); `domain/read_inputs.py` (a row's fields
  where a verb takes flags).
- `promptpotter/presentation/api/deps.py::read_input`; `scripts/build_ts_types.py::_emit_read_queries` and what it writes.
- `promptpotter/presentation/cli/main.py`: `READ_VERBS`, `ReadVerb`, `read_verb`, the `ab`, `trail`, `compact-archive`
  and `mcp` rows of `_WRITTEN_VERBS`; `cli/commands/reads.py` (`cmd_read`, `cmd_trail`), `commands/measure.py::cmd_ab`,
  `commands/writes.py::cmd_compact_archive`.
- `promptpotter/application/account.py` (`Trail`, `tenant_trail`, `trail_by_email`), `application/views/trail.py`,
  `application/views/render/{answers, maintenance}.py` (a renderer per new row),
  `application/maintenance/archive_maintenance.py` (`inventory_measurement_archive`, `_refuse_unowned_home`).
- `promptpotter/application/host_surface.py` (`RESOURCE_PREFIX`, `RESOURCE_TEMPLATE`, `HostResource`, `resource_uri`,
  `ListResources`, `ReadResource`, `_host_resources`, `_read_resource`); `presentation/mcp/server.py` (the three
  resource handlers).
- Docs naming the verbs: `docs/developer/stable-api.md`, `promptpotter/{application, presentation}/CLAUDE.md`, and each
  doc the census finds (`docs/operations/mask-projection.md`, `docs/developer/dspy-optimizer.md`).

## House rules
`common.md` binds you; where this brief differs, this brief wins.
1. **No new test function, no designed red, no lander file, no judge file, no step.**
2. **Entry-point parity is the chain:** a new row reaches the route, the tool, `embedded_run.py::answer_read` and the
   verb through the table; you add no door.
3. **No new dependency.** The parser is stdlib.
4. **Never opened:** `application/evidence/ab_replay.py` and `application/initialization/scoring_scope.py` (called,
   never edited), `webapp/lib/**` but generated files, `application/maintenance/steps.py`.
5. A link is one commit naming `r24i link N`; push `wip/r24i` after each.

**WAITS-ON** (content checks at `<BASE>`; any false: stop, say which):

| Guard | Check | Must print |
|---|---|---|
| r24g landed (it owns `_addressed`, `cmd_read`'s address join and every cycle route) | `git grep -c "descend" <BASE> -- promptpotter/application/read_params.py` | nothing |
| r24g landed whole (the browser holds no parser; `readUrl` prints a read's address) | `git grep -c "pathOfAddress" <BASE> -- webapp` | nothing |
| r24k landed | `git grep -c "def folds" <BASE> -- promptpotter/application/read_params.py` | 1 or more |
| E1 landed (it edits `cmd_ab`) | `git grep -c "class PartText" <BASE> -- promptpotter/domain/evaluator.py` | 1 |
| B2 landed (it edits `archive_maintenance.py`, `cli/main.py`) | `git merge-base --is-ancestor <B2> <BASE> && echo ok` | ok |
| the lead's answers to I1, I2, M1 | said in your claim | given |
| no parser yet | `git grep -c "def read_at" <BASE> -- promptpotter` | nothing |
| the hand-wired resource | `git grep -c "RESOURCE_PREFIX" <BASE> -- promptpotter` | `host_surface.py` 5 |
| nine described verbs | `READ_VERBS`' rows, counted | 9 |
| terminal-only reasons | `git grep -c "terminal_only=" <BASE> -- promptpotter/presentation/cli/main.py` | 11 |
| the slot regex, twice in the package | `git grep -c 'findall(r"\\{(\\w+)"' <BASE> -- promptpotter scripts/build_ts_types.py` | `deps.py` 1, `build_ts_types.py` 1 |
| the SDK carries no subscription | `python -c "import inspect, mcp.server.lowlevel.server as s; print('subscribe' in inspect.getsource(s))"` | False |
| the keys, recorded | `landing_key.json`'s `key`; `SERVED_CONTRACT` | as printed |

## Symptoms at BASE (read before link 1)
1. `host_surface.py::_read_resource` builds `HierarchySubtreeParams` by hand behind `promptpotter://hierarchy/`; the
   same read is the `hierarchy-subtree` tool. No other read has an address at that door.
2. `cli/main.py::READ_VERBS` describes nine reads in help texts beside their rows' docstrings; thirty-one rows have no
   verb. `ReadVerb.fields` sits in `domain/read_inputs.py` so a lazy `--help` imports no application model.
3. `trail`, `ab` and `compact-archive inventory` are written verbs with a `terminal_only` reason, each building its own
   answer dict (`cmd_trail`'s, beside `views/trail.py::trail_fields`).
4. `tenant_trail` includes the box's own notices (a blank `about`) because "whoever holds the terminal runs the box";
   `trail_by_email` reads every workspace on the box. `inventory_measurement_archive` reads an archive home that may
   be the install's, shared by every account.
5. The `ab` verb enters as `Entry.LANDS` (the default), and `open_diagnostic` binds a cycle session and arms scoring.
6. A route's slots are parsed by one regex in `deps.py::read_input` and `build_ts_types.py::_emit_read_queries`, and
   again in `webapp/lib/api/reads.ts::readUrl` and `scripts/offline_world.py::served_reads`.

## Decided
1. **The address is the row's route, filled,** then each field the route does not fill as a query, a list repeated.
   The query is sorted by name, a slot percent-encoded whole, as the browser's `readUrl` prints it (r24g).
   `ReadParams.read_address` prints it (the lead, 12-23: a row's wire field `address` is the cycle's);
   `read_at(address)` parses it: rows in `ReadKind` order (route precedence), slots and query read as text into the
   row's model, refused as every door refuses. A `POST` row has no address (its subject rides a body); a stream's is
   its route.
2. **One def says a route's slots,** read by `read_input`, `_emit_read_queries`, `read_address` and `read_at`.
3. **The generic verb is `read ADDRESS`:** `read_at`, then `cmd_read`'s own tail (answer, the row's renderer or JSON).
4. **A named read verb is described by its row.** `ReadVerb.help` goes; the help is the docstring the route and the
   tool read. Where the row's model lives in `application/`, its docstring moves to its fields model in
   `domain/read_inputs.py` and the row inherits it, so `--help` stays lazy.
5. **A terminal read becomes a row, scoped by its caller, never by its door.** `trail`: the caller's own account;
   `email` is refused unless the caller is the host (I1). The archive inventory: beside `ArchiveDatasetsParams`,
   refused by `_refuse_unowned_home` as every pass is. Each declares `folds` or `hashed` (r24k).
6. **`ab` is a row only if its session writes nothing** (I2); else it stays terminal-only, named, and says why.
7. **A resource is a row at its address:** `promptpotter://` and the address less its leading `/`, which today's one
   resource already is. One template per `GET` row a host may call, derived. No subscription.

## Link 1: one parser, one def of a route's slots
**Owns.** Decisions 1 and 2.
**Proof.** A printed throwaway: for every `GET` row, an instance built from the `potter/resumed` leg's home,
`read_at(row.read_address) == row`; a `POST` row and an unknown path are refused.
**Stop-if.** A field's text form does not read back into its strict model (a list, an alias): name the row and field.

## Link 2: the generic verb, and a verb described by its row
**Owns.** Decisions 3 and 4; `reads.py::_unread_flags`.
**Probes.** `git grep -c "help=" -- promptpotter/presentation/cli/main.py` falls by nine.
**Proof.** `read /hierarchy` and `cycles` print the same; `--help` of each named verb imports no `application` module
(print `sys.modules`). `SERVED_CONTRACT` printed: a docstring moved verbatim moves nothing.
**Stop-if.** A docstring cannot move without its text changing: name before → after; never a stop.

## Link 3: `trail` is a row
**Owns.** `account.py::{Trail, tenant_trail, trail_by_email}`, `views/trail.py`, `cmd_trail`, the verb's row.
**Change.** One served model replaces `cmd_trail`'s dict and `trail_fields`. `terminal_only` goes.
**Stop-if.** I1 unanswered.

## Link 4: the archive inventory is a row
**Owns.** `inventory_measurement_archive`, `render_inventory`, `cmd_compact_archive`'s `inventory` arm and the verb's
`mode` choices.
**Change.** `compact-archive` keeps the modes its kind carries; if nothing written remains, the verb is derived
(`command_verb`) and `cmd_compact_archive` goes.
**Stop-if.** A doc or skill tells an operator to run `compact-archive inventory` before a reclaim: re-point it, named.

## Link 5: `ab`, if it is a read
**Census first.** What `open_diagnostic` and `ab_replay_cycle` write under a root (a ledger opened, a lock, a claim).
**Owns.** `cmd_ab`, the verb's row, a renderer holding its text.
**Stop-if.** It writes: no row. The verb stays, its `terminal_only` says what it writes, and the report's ledger hunk
rewords the row to two reads.

## Link 6: the resource door reads the parser (last)
**Owns.** The resource defs of `host_surface.py`, `mcp/server.py`'s three handlers, the `mcp` verb's help.
**Probes.** `git grep -c "RESOURCE_PREFIX" -- promptpotter` → nothing.
**Proof.** No test or judge file names a resource request. A printed throwaway through `HostSession.answer`, base and
tip: `ListResources`' URIs equal; `ReadResource` of each equal; at the tip a second row's address answers its tool's body.
**Stop-if.** A URI listed at base does not read at the tip.

## What moves
- **L, T, B hold; no Step.** A read is recorded nowhere.
- **P (`SERVED_CONTRACT`) moves** at links 3, 4 and 5 (a route and a model each), named before → after.
- **Every leg `UNMOVED`.** No banked L4 seat is voided: no member, toolkit, manifest or scoring file is opened.

## Overlap: never beside
E1 and B2 (`cli/main.py`, `measure.py`, `archive_maintenance.py`, `read_params.py`); r24g (`_addressed`, `cmd_read`);
r24k (`read_params.py`, `host_surface.py`); C2 (`host_surface.py`). cmp1 and p1: no file of this set.

## Operator ruling (2026-12-23, after his real-host test) — supersedes M1 below
The hand-wired resource door is DELETED now by chain m1 (the model in the real Claude app only calls tools). **Link 6
is struck from this chain**: r24i lands the parser, the generic verb and the rows (links 1 to 5), which is the shape a
resource would later be a few lines on. Its `RESOURCE_PREFIX` guard reads "nothing" at base once m1 lands.

## Lead rulings (2026-12-23)
I1: the host alone, refused by the row. I2 yes: `ab` is a row only if it writes nothing. M1: generalise (link 6 stays;
the delete-now m1 brief is not dispatched: it removes a host capability). I3: the seven older rows get their own ids
at the ledger regroup; none is this chain's.

## For the lead (answered above)
- **I1.** Who reads a trail by email and an install-owned inventory: recommended, the host alone, refused by the row.
- **I2.** `ab`: a row only if it writes nothing. Recommended.
- **I3.** Seven older rows carry the tag r24i under other file sets: the four node-config rows of r24h
  (`pipeline_schema.py`, `node-config.ts`, `launching.py`), "Hand words with no served table" and "The terminal words
  a served value by hand" (`views/render/`, `webapp/components`). They need their own ids.
- **M1.** Link 6 generalises the resource door. The other way deletes it now (the m1 brief).

## Report
As `common.md` says, and: link 1's round trip; link 5's census; the keys per link; `--against <BASE>` per leg.
**Ledger hunk:** strike the two rows in. **CHANGELOG:** `read ADDRESS`; `trail` and `archive-inventory` at every door;
`compact-archive inventory` is `archive-inventory`. **Symptoms:** the slot regex in `reads.ts::readUrl` and
`offline_world.py::served_reads` (owed even if empty).
