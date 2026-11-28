# s2-notices: Stage-2 move E4, a notice filed with its outcome; an account deletes itself (cloud · Opus)

`briefs/common.md` and `briefs/bb-shared.md` bind you (BASE `origin/release/next`, `783ca5509`). Spec:
`briefs/stage2-edges.md` § 5 row **E4**, and the rows its § 7 maps to E4:
- an operator notice with no account behind it leaves no readable outcome;
- an empty visits digest says counting began at its own minute;
- a landing that drops other accounts' run data refunds nobody. E4 gives that notice a filed outcome,
  so W's refund notice has a reader.

Root: a notice's outcome lives only where an account's trail files it, so a notice about no account (an
operator notice, a landing's) leaves none. File every notice and its outcome through one door in
`infrastructure/outbound.py`, whoever it is about. A notice is run data: one `data_root.py` row, which a
reshape wipes. The visits digest reads the day counting began from `store/visit_records.py`, never from
its own clock.

**Fork 2 is settled (operator, 2026-11-28): yes, an account may delete itself, behind a typed
confirmation.** The host keeps the press for any account. That is the `delete-account` row of
`domain/command_kinds.py` (one row since N12 landed) and a typed-confirm control on the webapp's
Profile tab (`webapp/components/account/AccountProfileTab.tsx`). Close the debt row "An account cannot
find how to delete itself" (w11-walk2) by its Re-test.

Owns:
- E4's file set in § 5;
- `domain/command_kinds.py` (the `delete-account` row only);
- `webapp/components/account/AccountProfileTab.tsx` and its tests;
- the docs of these.

Two files are SHARED with chains running beside you; touch only your rows in each:
- `infrastructure/store/data_root.py`: add the one notice row. `s2-models` edits the catalogue and
  snapshot rows.
- `presentation/admin_bot.py`: the `/trail` relay only. `s2-reads1` re-derives the read relays.

Also running beside you: `bb-fence2` (optimizers, the contract, `bench/`, `scripts/gate.py`,
`scripts/offline_run.py`) and `s2-measure` (read-only).

The surface-ledger check may read `ladder_edges` 131 against 126 at the merge-base on an untouched
tree. That is a known ledger defect, fixed on the orchestrator's side. Do not raise that ceiling for it:
name it in the report.

No wipe of existing data (the notice row is new) and no re-key. Done when:
- an operator notice and a landing's notice each leave a filed outcome a read returns;
- the digest names the day counting began;
- an account deletes itself only after typing the confirmation, and the host still can;
- the full gate is green and equals-main is unmoved;
- the size is reported against § 5's S (+90).
