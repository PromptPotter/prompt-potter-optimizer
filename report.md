# bl1: a reset lands any home the last release wrote

`arc/bl1` = `ab53a5bd3`, on `f58f37ca1` (not yet an ancestor of `release/next`; the brief names it). `origin/main` is `60157bd`, Fri Dec 18 12:00:05 2026 +0100.
**Full gate `--py --web --against f58f37ca1`: 32 of 32 green; `equals-main` moves no leg.**

**A v0.9.2 home lands with one `land-data --reset`, every account file byte for byte. A v0.9.1 home needs v0.9.2 first.**

## The root
`jobs/box.jsonl` was filed SURVIVOR. Its lines: asked, queued, offered, claimed, adopted, admitted, landed, started, ended, step_passed. Readers: registry, daily quota, sweep, listings, `machine-status`, latest launch, the `home:warm` probe, holds. No account, grant or money rests on any: a hold whose job is gone is released (`holders.py::hold_released`), bills are the book's. So nothing in it must survive, no new file is needed, and its one row in `KINDS` is now RUN. **Lost, as ruled acceptable: today's launch counts, so daily quotas restart.** The queue goes too.

## Links
| link | commit | package + / - | tests + / - |
|---|---|---|---|
| 1 to 3 | `dfdf595f8` | 21 / 24 | 10 / 16 |
| 4 | `ab53a5bd3` | 0 / 0 | 0 / 0 |

LEAN: `package_lines` 110,868 → 110,865, `test_lines` 16,908 → 16,902, `test_facts` 231 → 231. No test added: the existing reset fact now holds the bill over a job log this build cannot read (loss: money), and its quota half went.

## Rehearsal (offline; homes written by each release's own tree: two accounts, user, terms, API key, token, grant, blocklist, coupon, spend, a finished campaign and its fork, a queued launch, command log)
| home | `land-data` | `--reset` |
|---|---|---|
| v0.9.2, at base | exit 3, "move the box log out" | exit 3, the same |
| v0.9.2 | exit 3, names `land-data --reset` | exit 0, 15 account files identical |
| v0.9.2, last line torn; garbage mid-log | exit 3, the same | exit 0, 15 identical |
| v0.9.2, a live v0.9.2 job | exit 3 | exit 3, names the live writer |
| v0.9.1 | exit 3, unnamed files | exit 3, nothing written |
| v0.9.1, reset by v0.9.2 | exit 0 | exit 0, 15 identical |

- Values read by v0.9.2 before and this tree after are equal: user, terms, key, token, coupon 5.0, spent $0.00072. On that home uvicorn answers `/health`, and both accounts ran a campaign, bills continuing.
- Not run: `update.sh` itself (it needs systemd). The live box was not read.

## Decided in-run
- v0.9.1 bills are `charges.jsonl`; only v0.9.2's steps carry them. No translator is allowed, so the refusal stands. Its old remedy, "move it out", would have lost the bills: it now says an older release's file may hold money, land each release between.
- A box log no fold reads names no job (`reset.py::live_jobs`); a reset then rests on the producers' locks.
- As RUN the box log is no longer fsynced: a power loss may drop its last lines. Every job dies with the power, but a queued launch could be lost.

## Digests
Estimator and all five treatments unmoved. Landing key `884bc0d7a2e351ac` → `a53c76ef9a037be4` (box log's fate). No holdout file touched. Wipes: none outside scratch homes.

## Rows closed
ln18's unfiled one: the box log is a SURVIVOR whose schema changes with the code.

## Rows to file
None.

## Symptoms
`reset.py::_live`: a queued launch whose line loads refuses a reset, though no process holds it; only the old release can withdraw it (README says so). A v0.9.2 one does not load, so it goes.
