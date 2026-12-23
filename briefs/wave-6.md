# Wave 6: rules shared by r16h, r16f, r19d, lv1, l4w1, r24g and h1f

These win over a chain's brief and over `common.md`. A chain's own stub wins over these.

- **BASE for every chain: `origin/land/b2` at `2a7ecf5d0`.** It is release/next (`928d7871d`: B1, r19e, i2, h1, cmp1, p1,
  cmp0, h1b, h1e, m1, e1) with B2 merged on top, its full gate still running. Start with
  `git checkout -B arc/<id> 2a7ecf5d0`; every `--against` and every census reads that sha. Wherever a brief says
  `<BASE>`, `release/next` or an older sha, read this one. Recount each count there: a count that moved because of a chain
  named above is a re-point you print, not a stop. A def your brief rewrites that is gone or has another meaning stops you.
- **One red at base:** `test_served_leg.py::test_a_waiting_send_names_holds_that_were_open`. No leg files a
  `SendWaiting` since B2, so the fact has nothing to read. Touch neither it nor the legs for it, unless your stub says so.
- **Two more reds at `2a7ecf5d0`, the lander's and being fixed on `land/b2`:** `offline-run` rewrites all five fingerprints of
  `behaviour_keys.json` (the file was merged stale: the true base values are capo `634465519ff529a3`, capo-pobb
  `4bc59d6c59d2a485`, gepa `fc4b62d661dfd90d`, levi `3c39b95ef1facab2`, potter `6ce9101ff2e3f074`), and `doc-claims` names
  `domain/archive_row.py::Grading` in the ledger. Compare your fingerprints with those five values.
- **Sharing a file is not a wait.** Every "never beside", "waits on" and "not landed" guard that rests only on a shared file is
  struck. `STEPS`' tail, `landing_key.json`, `behaviour_keys.json`, every generated file, `BASELINE`, CHANGELOG and the ledger
  are merged by the lander: regenerate each on your own branch, and never rebase onto a sibling.
- **Your `Step`, where you ship one,** goes from the base's tail key `b4a64a69a794c846`. The lander re-points it.
- **These run beside you:** e2b, r16h, r16f, r19d, lv1, l4w1, r24g, h1f, and later cmp2a. In a file you share, touch only the defs
  your brief names, and list each shared def you did touch in the report.
- **Rulings:** where a brief leaves a choice, take the smaller shape that closes the root, name it in the report and go on. Stop only
  for a moved choice or request the brief does not accept, for a missing def, or for data that would be lost.
- **Report early:** push `out/<id>-report` after each proven link, so a later chain can stack on it. Name the link's sha and
  whether its proof is green.
- No paid call. No xdist, no WSL gate. Push only `wip/<id>`, `arc/<id>`, `arc/<id>-2`, `out/<id>-report`.
