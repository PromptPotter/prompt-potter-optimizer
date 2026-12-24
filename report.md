# mo1: money is read once and held at what is sent

Base `df632a6bb`; `origin/main` last commit Fri Dec 18 12:00:05 2026 +0100. Tip `arc/mo1` = `1d72cb0`. `wip/mo1` holds the same tree under older hashes: one commit body was reworded before the arc push.

| Link | Commit | package +/- | web +/- |
|---|---|---|---|
| R16 host spelled another way | `1a18f28` | 41/10 | 10/9 (generated) |
| R16 a start's bound | `f19a4f2` | 8/6 | 0 |
| R16 the reserve covers the drawn bench | `17efa09` | 11/9 | 0 |
| R37 an outer round's spend, two nits | `7a83c27` | 38/21 | 0 |
| Nit: two ruler folds at once | `1d72cb0` | 15/10 | 0 |

Whole: 17 files, +123 -65 over promptpotter, tests, webapp. `package_lines` 110,992 to 111,049 (+57, reasons in the bodies); `test_lines` 16,935 and `test_facts` 230, unmoved.

**Gate** `--py --web --against df632a6bb`: 31 of 32 green. `equals-main` is red by the named move alone: `potter/crossed` and `potter/crossed-resumed`, whose reserve goes from 1 row ($0.019284) to 5 ($0.09642), and with it the "spend $X of $Y" line of their prompts, dashboard and readout. Every other leg is unmoved. `--digests`: none moved. Nothing wiped, no paid call.

**Re-tests, before and after**
- Host: `DeepInfra` was refused as `model_unpriced`, and `Together` in the clamp minted silently; both are now `host_unlisted`, naming the listed tag. `deepinfra` and `deepinfra/fp8` still mint, and so do the shipped defaults.
- Start's bound: the cell was $0.019284 against the mint's $0.0104133; now equal. An origin-only start reads $0.4628, now $0.2499.
- Outer round: the outlay read, which runs on the loop at each close, first read with the book and own ledger warm: 804 to 5 ms (`l4-pin`, 21 inner runs), 1461 to 5 ms (made-up root, 63); a repeat read 55 and 81 ms to 0.6 ms. The figure is equal bit for bit on 11 L4 roots. I timed that call, not the loop's longest stretch in a live round.
- Ruler: two processes, 100 paired folds: 100 rows filed twice, now 0.

## Rows closed
R16 "A start's bound prices its held-out cells…", R16 "A reserve sized off a stopped origin pass…", R37 "An outer round's spend refolds…" (R37 is DONE). Nits: `CampaignStore.append`, `billing_ledger` (already gone at base), `ruler_store.py::fold`.

## Rows left
- **R07 "`grant.json` is a second holder of the coupon" stays, no code changed.** v0.9.2 writes the file before its book line (`wallet_store.py:221-225` there). A v0.9.2 home killed between the two holds a $25 `grant.json` with no `Granted` line, so dropping the file would lose that grant. This base writes the line first and cannot. To close it: check each standing home for a `grant.json` with no line, and re-grant those.
- **R16 "A host spelled another way" is cut to its open half**, below: closing it moves a shipped default.

## Rows to file (already in the ledger on the arc)
- **The catalogue's own default hosts are spelled as names, not listed tags** (R16): full text in `code-debt-cleanup.md`. The mismatch is inferred: openrouter.ai is blocked here, so I could not read the live list. Proof: read each default's list and see whether `Groq`, `Together`, `OpenAI`, `Cerebras` serve a row.

## Files of a sibling touched
`domain/spend_rollup.py` (wr2): `SpendRollup.search_incurred_usd` only, a property that is now a method.

## Symptoms
- `optimizers/potter/dispatch/injections/panels.py:1013`: the optimizer reads "spend $0.0964 of $1000.00" where nearly all of it is the bench's reserve, not spent. Root: the line reads the cap's count, which includes what is set aside, and words it as spend.
- `head_to_head_price.py:218` `_seat_usd`: prices cells of prompts not written yet at the present prompt's size, worded "at the most it may cost". Root: `start_cost` keeps the backend's limit for those; this does not.
- `served_dashboard.py:763`, `views/readout.py:280`, `runner/entry.py:122` still read a cycle's spend through its inner ledgers (`LEDGER_SPEND`); the last two at a stop only.
