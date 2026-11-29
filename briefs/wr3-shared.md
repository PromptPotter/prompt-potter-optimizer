# wr3-shared: the third remainder (binds every `wr3-*` brief, and `wr2-origin`)

**BASE.** `origin/base/w-wave2` at `5442906bd` (also `origin/release/w`): main, which now holds #82, then W's four, then
the second wave's eight landings. Run `common.md`'s ancestor check against `5442906bd` and report it. Read
`git log -9 5442906bd` first; every name in those messages is current. The plan of record is
`briefs/endstate-map.md`: find your rows there by title.

**The rest of `wr2-shared.md` binds you as written**:
- the done rule: every old-code item deleted or re-homed with its reason, and a rename is no deletion;
- one collapse per brief, with its design reported if it cannot be built;
- the data rules (W's one wipe);
- equals-main against `5442906bd` over every leg, with `--digests`;
- the report's extra items.

Its "Running together" table is replaced by this one. The second wave left three facts every brief needs:
- `type_cycles` is 19. The +1 is the `panel_precision` knot (`l4/proxies.py` → `stop.py`).
- `CycleState` folds the facts, the standing budget, the audits and the chat.
- One `Resolution` is bound on the session.

**Running together.** wr2-origin, wr3-chain, wr3-launch, wr3-subtree and wr3-scope run at once on `5442906bd`. Each
brief's **Owns** is its own. A file two briefs name is listed here with each brief's region:

| File | Regions |
|---|---|
| `runner/entry.py` | wr2-origin: the `open_origin_round` call in `_run_line`. wr3-launch: `run_held`, `run_watched`, `declare_run_stop`, `run_optimization`'s prep |
| `domain/cycle_state.py` | wr3-chain owns it. wr2-origin: a round-0 read only, if one is needed |
| `domain/records/rounds.py` | wr2-origin: round 0's record shape. wr3-chain: none, unless the narration's close row needs it |
| any file importing `run_scope` | wr3-scope: the import lines only. Every other brief owns the bodies |

wr3-scope lands last: its import edits are rebased onto the others' bodies.
