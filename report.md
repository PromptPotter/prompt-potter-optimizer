# h1f3: the link is built and proven; one window of the second symptom stays open

Base `0ac7a0245` (`release/next`). `origin/main`: Fri Dec 18 12:00:05 2026 +0100. Tip `arc/h1f3`, one commit, `8196c48ed`.

**Link 1.** `promptpotter/` +41/-19 (one doc sentence included), tests +33/-6, `scripts/` +12/-4. `package_lines` 114854 -> 114876, `test_lines` 17530 -> 17557, `test_facts` 239 -> 240; the baseline is raised to these, the reason in the body. LEAN: no; I looked once for lines the root makes dead and found none.

**Fact added:** `test_host_surface.py::test_a_call_in_flight_across_its_accounts_erase_re_makes_nothing`. Loss: privacy (an erased account's directory comes back). It fails with the two workspace anchors removed.

**Judge hunks:** one `make_workspace` call each (plus imports) in the sites h1f2 named and the two you allowed. No third site; no assertion changed.

**Second symptom, run (`h1f3-throwaways/race.py`; is the next claim refused with "both exist"?):**

| Interleaving | Terminal record | h1f2's work | Tip |
|---|---|---|---|
| A: entry reads the identity, host signs in, entry makes the directory | yes / no | refused / refused | ok / ok |
| B: host's claim returns, a whole entry runs, then the host's record is written | yes | ok | ok |
| B | **no** | **refused** | **refused** |

- **A is closed in the opening:** `land_at_entry` reads and makes the box's workspace in one hold of the accounts lock. The wait has no limit, so a long delete delays a worker's start and does not fail it.
- **B is open.** The claim and the host's record are two holds of that lock, and between them no file names the host. Closing it means one hold over both, in `browser_sign_in.py`, which h1f2's rule 5 forbids. It is filed below; your call.

**h1f2's probe:** after an erase, 5 of 5 acts re-made the account at base and 0 of 5 do at the tip. Its other rows read as in h1f2's report.

**Also run:** a real server boot on an empty home: health 200, `projects/default` stands. An entry on a landed home takes 0.08 ms at base, 0.36 ms at tip.

**Full gate `--against 0ac7a0245`:** 33 checks, one red, the allowed `test_a_waiting_send_names_holds_that_were_open`. `equals-main`: every compared leg UNMOVED, derived UNMOVED. `--digests` equal; `behaviour_keys.json` unchanged. No step, landing key or wipe.

**Not run:** the bot, `embedded_run.py::enter` by hand, per-seat keys, Windows.

## Rows closed
**A write or a lock open re-makes an erased account** (R24). `docs/` holds no such row at this base, so there was nothing to strike.

CHANGELOG line: a request still running when its account is deleted is refused and leaves nothing behind.

## Rows to file
- **A host's claim and its record are two holds of the accounts lock** (R24). `browser_sign_in.py::sign_in_oidc` claims the terminal's tree (`accounts.py::claim_default`), then opens the account (`account.py::arrive`). Where the terminal held no `user.json`, an entry between the two reads no host and makes an empty `default`; each later host sign-in then rings "did not claim this box: both exist". The sign-in itself still succeeds. Close: claim and arrival in one hold. Re-test: `race.py`, row B with no terminal record.
- **A sign-up refused at the account ceiling leaves an empty workspace** (R24). **New with this link:** `account.py::sign_in` opens the directory before `arrive` asks the ceiling, so each refused person leaves a bare `projects/<id>/` with no `user.json`. No account count reads it. Close: open it inside `arrive`'s hold, past the ceiling, for a sign-in alone. Re-test: `race.py`, last line.

## Symptoms
- `account.py:499` takes the accounts lock and then the admission gate; `browser_sign_in.py::claim_box` takes the gate and then the lock. Read, not run: a delete during a host's claim could make each wait on the other until the 5 s lock timeout. Suspected root: no declared order for the two.

## Overlap
Files shared with other `wip/` branches: `scripts/complexity_ledger.py` (cmp2a2, ln2, ln4, l1c, r24k, r16h: the three baseline values), `scripts/offline_run.py` (cmp2a2, ln2, r24k: the import and one line in `stand_in_fetch`), `tests/factories.py` (ln4: `workspace`).
