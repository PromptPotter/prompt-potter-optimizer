# r24i: a read is a row, asked at its address from every door

Links 1 to 5 built. **`arc/r24i` = `7c21f7bf1`** (`wip/r24i` the same). BASE `8b96bc984`: `9dc731579` + r24g's `4477109ec`, `4e13fb290~1`, `4e13fb290` (one conflict, `BASELINE.package_lines`). `arc/r24k` ends on `9dc731579`'s tree: nothing to pick. `origin/main`: Fri Dec 18 12:00:05 2026 +0100.

| link | commit | `promptpotter/` | tests | webapp (generated) |
|---|---|---|---|---|
| 1 `read_at`, `read_address`, `route_slots` | `1749106d6` | +54/-4 | 0 | 0 |
| 2 `read ADDRESS`; a verb's help is its row's | `06ba65ad1` | +125/-123 | 0 | 0 |
| 3 `trail` | `c42ca95b4` | +127/-103 | 0 | +31/-1 |
| 4 `archive-inventory` | `5d250f3b5` | +49/-36 | 0 | +27/-1 |
| 5 `ab` is no read | `7c21f7bf1` | +1/-1 | 0 | 0 |

- **LEAN: missed.** `package_lines` 114703 → 114792 (+89): the parser, two rows and one served model. `test_lines` 17524 and `test_facts` 239 unmoved. No fact added or deleted; no wipe, no step.
- **Tip gate** `--against 8b96bc984`: 33 checks, 1 red, `test_a_waiting_send_names_holds_that_were_open` (known). equals-main: 107 lines, none moved; the 5 `capo/{gated,interrupted*}` print `derived UNMOVED` alone.
- **Per-link gates:** `--changed` ran on the base and link 1. Links 2 to 5 were gated together, by the tip's full gate. Link 2 alone is 2 lines over its `package_lines` ceiling; link 3 raises it.
- **Digests:** all equal. Landing key `9a4e58f35a06b620` unmoved. **`SERVED_CONTRACT`:** `a2a7585a7dcbed11` through link 2 → `702f63ff091895bd` (3) → `fad1fd2e180e8fd3` (4, 5).
- **Round trip:** every GET row, bare and full, reads back equal; the text equals the browser's encoder on a string of its special characters. POST rows and unknown paths are refused.
- **Verb:** `read` and the named verb print the same for six reads. No `--help` of a read imports an `application` module.
- **Re-tests:** `trail` and the inventory are `ReadKind`s; slot regex 2 → 0; `terminal_only=` 11 → 10.

**Decided in-run**
- `ab` writes, so it has no row: see the census.
- The operator's notices on a trail are the host's alone. They were terminal-only text, and the row now reaches every account.
- The host may ask a trail by email over the API too, by "its caller, never its door".
- An install-owned inventory is refused to anyone but the host; before, the terminal alone asked it.
- `trail --json` renames `actor` to `by`, `campaign_id` to `campaign`, and adds `dataset`. The briefing webhook's line is unchanged.
- `compact-archive` stays written: its report is what the operator consents on. It lost `inventory`.
- `read` refuses a stream; `read_at` does not.

## Link 5's census
`open_diagnostic` → `wiring.py::_session`: `put_bank` files the dataset's bank; `build_panel` where the connector owns its panel; `claim_machine` where its cells hold the machine; it dials the backend. Read off the code: `ab` could not run here (no `TERMNORM_ENDPOINTS`).

## Rows closed
- **Three terminal reads have no row** (deleted in link 5: two are rows, `ab` is no read)
- "Two doors to one read at the MCP door" is not in the ledger at base.

## Rows to file
None.

## Symptoms
- `webapp/lib/api/reads.ts:50` (`readUrl`) and `scripts/offline_world.py:1474` (`served_reads`): each parses a route's slots by its own regex. Root: the browser needs its own printing; `served_reads` could print `read_address`, but it is a judge file.
- `application/read_params.py::ReadParams.read_address`: no production caller yet; the round trip alone used it. h2 is its likely reader.
- `infrastructure/store/account_trail.py:73`: the comment counts the admin bot, the `trail` verb and a delete as the trail view's payers; any server process now serves it.

## Files past the brief's set
- `presentation/admin_bot.py`: its hand-kept `"trail"` goes; the row is `relayed`.
- `application/notices.py`: it read `trail_fields`.
- `application/commands/campaign_acts.py`: a docstring naming the `inventory` mode.

## SDK guard
`'subscribe' in mcp.server.lowlevel.server` prints True, not False. It served link 6 alone, which is struck.

## Verb help, before → after
Nine helps are now the row's docstring, moved verbatim. Lost words: "Read-only, zero spend", `--json` prints the body, and for `cycles` that `run_phase` is written to no file.
