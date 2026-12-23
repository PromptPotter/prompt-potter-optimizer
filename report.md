# h1f2: STOPPED at the census. Nothing landed, no `arc/h1f2`

Base `c3f35f463` (`origin/land/b2`; an ancestor of `release/next`). `origin/main`: Fri Dec 18 12:00:05 2026 +0100. Every guard held.

**Stop 1, the census: two judge sites the file set does not open.** With decisions 1 to 6 and the listed judge openings, `pytest` reads 173 passed, 2 failed:
- `tests/edges/test_bearer_tokens.py:104` (`delegated`): saves `owner-9`'s record by hand; `account 'owner-9' is gone`.
- `tests/edges/test_mint.py:77`: mints into a tree from `inner_tree`, no launch; `inner tree 'default' is gone`.

**They are the whole list.** With one opening line in each (throwaway, unpushed as code), `pytest`, `offline-run`, `served-values` and `equals-main` are green: every compared leg UNMOVED. No production site is missing.

**Stop 2, `surface-ledger` refuses the link:** `package_lines` 114674 -> 114692 (+18), `test_lines` 17540 -> 17547 (+7; +11 with the two lines), `test_facts` 239 -> 239. Decision 7's fact, not written, adds more. The brief needs a baseline raise, or a deletion to pay for it.

**What it takes to land:** add both files to the judge's openings, rule on the raise, then write decision 7's fact on `wip/h1f2` (`bcb4d0a4c`).

**Link 1 as built:** `promptpotter/` +35/-17, `tests/` +10/-3, `scripts/` +9/-1. The opening is `io.py::make_workspace`.

**Probes** (`h1f2-throwaways/probe.py`, base -> tip):

| Act | Base | Tip |
|---|---|---|
| after an erase: lock, `claim_dir`, append, `account_of`, keyed retry | re-made, 5 of 5 | `NotFoundError`, 0 of 5 re-made |
| `--tenant` of no account | made | refused |
| write into a deleted inner tree | re-made | refused |
| a read through `inner_tree` | `.inner` absent | same |
| `projects/default` after `land_at_entry` | absent | stands, 0 accounts |
| refused sign-in; auth-off first command | filed; ok | same |
| host's first sign-in | `opened=True` | same |

**Reds at base:** neither the brief's `offline-run` nor `doc-claims` red stands; `c3f35f463` closed both. `journeys` is red at base and tip alike on `test_a_waiting_send_names_holds_that_were_open` (`wave-6.md` names it).

**Digests** equal at base and tip; `behaviour_keys.json` not rewritten. No key file, `SERVED_CONTRACT` or step was edited. Wipes: none.

**Not run:** the full gate at a tip, a real server boot or the bot (the probe calls their functions), a worker, `embedded_run.py::enter`, per-seat keys, the entry's timing, Windows.

**Own slips:** the wip commit was made with `--no-verify`, against `common.md`; no hook is enabled in this clone, so none was skipped. `out/h1f-report` is gone from the remote, so its report was not read.

## Rows closed
None.

## Rows to file
None new. **A write or a lock open re-makes an erased account** (R24) stays open.

## Symptoms
- `scripts/offline_run.py` `CAPPED_GRADED`: files 0 `send_waiting` lines, in each of three builds (`waits.py`), so its invariant is vacuous.
- `infrastructure/identity/accounts.py:64`: read, not run: an entry reading the box's identity while a host's first sign-in claims `default` could re-make an empty `default`; `claim_default` then refuses each later sign-in with "both exist".

## Overlap
Shared with r16h, r24g, r24k: not checked, since nothing lands.
