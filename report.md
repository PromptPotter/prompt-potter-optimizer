# rt-series: the series laid once more

**Take `arc/rt-series-2`** (tip `70c571e08`, 44 commits on `25fa3438bc`). `arc/rt-series` holds the same 44 trees; its
messages 42 and 44 leave out settings that v0.9.3 took and these commits refuse, so I pushed a second time.

## The commits (number · sha · title · members · lines + −)
1 · aba72909e · refactor: generated files leave git and are written where they are read · 1 · +595 −8732
2 · 9fc6fd543 · fix(runs): a run shows what is its own, a start its held-out rows · 2 · +287 −260
3 · c47cb9684 · feat(landing)!: a run this release cannot read stays, marked as old · 3 · +458 −622
4 · 70f0dd3aa · refactor(checkin)!: a draft holds the roots and limits of its Start · 4 · +371 −518
5 · 62ae2247f · feat(prompt)!: PromptPotter sends a plain prompt, exports a finished one · 6 · +817 −924
6 · 24d7dfa9c · feat(money)!: a run spends out of one purse, one ring of keys pays · 7 · +1284 −1417
7 · 79355c492 · feat(webapp)!: a pressed step opens what happened, the page stays at now · 8 · +425 −773
8 · dcd66c853 · refactor(settings)!: every value one can change is one row · 9 · +603 −773
9 · 6a6c34bf6 · refactor(reads)!: acts and changes are served once, drawn by one part · 10 · +1428 −1731
10 · 72a54a4b0 · refactor(launch)!: one door says whether a call can be sent · 11 · +116 −130
11 · 738dd9f1e · refactor(fork)!: a steered fork is a draft like any setup · 12+43 · +731 −1189
12 · ee3a4e083 · feat(money)!: a call out counts until billed, a run files who pays it · 13 · +1576 −1012
13 · f17482acb · perf(reads): what a log adds up to is kept, a write reads its run alone · 14 · +418 −218
14 · 8ffa7a990 · fix(setup)!: a setup says what a setting takes, its start has one budget · 15 · +347 −384
15 · 650688c9c · fix(webapp)!: an open page says what holds, and asks only for what moved · 16 · +702 −727
16 · 0a07249f2 · feat(bench)!: a limit covers the final test, which waits for a yes · 17 · +491 −412
17 · 192d0cc17 · refactor(account): sign-in stands alone, /health says what is still open · 18+48 · +2267 −2254
18 · 45b4a09aa · perf(reads): a cycle's files follow its log, and a server starts sooner · 19 · +699 −706
19 · 5e085fedf · refactor!: what nobody uses goes · 20 · +632 −2451
20 · 7845d1a1e · feat(webapp)!: storage in one place, activity with its time · 21 · +239 −412
21 · 17d0144b4 · feat(checkin)!: Duplicate opens the filled setup, the Origins list goes · 22 · +235 −430
22 · bc209aebb · refactor(cli)!: one address names a run, one path a setting · 23 · +223 −252
23 · c36be440a · feat(goal)!: one field says what a run is for, one rule picks the winner · 5+24+52+54 · +820 −305
24 · 1645fead3 · feat(l4)!: L4 picks the optimizer's model, a seat scores its run's lift · 25 · +229 −315
25 · 30d4779d1 · feat(runs)!: a run lists what was done to it by hand, and by whom · 26 · +408 −330
26 · 0be442981 · perf(store): among a hundred runs a written line remakes one row · 27 · +162 −172
27 · 2d93924fa · feat(blocks): a file of prompt blocks can be handed in and drawn from · 28 · +231 −94
28 · cbeed2b4e · feat(prompts)!: a prompt in use starts the run word for word · 29 · +596 −308
29 · faf42c234 · feat(authors)!: every line says who wrote it, as one small icon · 31+49 · +633 −403
30 · f93f796c3 · feat(blocks): a round of prompts can be laid out of a set of blocks · 32 · +94 −29
31 · c29e7cc97 · refactor(domain)!: seven facts written twice have one home · 33 · +253 −583
32 · b7c96e625 · feat(setup): a setup says its bounds and what a run should cost · 34+51 · +345 −274
33 · 0f8487de4 · feat(gate): a proposed candidate can be changed before it is measured · 36 · +202 −87
34 · 282aec9a4 · feat(runs)!: the final test alone reads the lift over the start · 37 · +348 −1157
35 · ef8cbf485 · feat(datasets)!: added questions make a new version, in the set one says · 38 · +861 −430
36 · 3fcbf3ec3 · feat(ingest)!: a file is read as it says, and says what it was read as · 30+45 · +264 −177
37 · d507febc9 · feat(llm)!: a press sets how many calls are out; CoreWeave by default · 39+47 · +298 −328
38 · 1f56a13fd · build(deps): newer pyarrow, minimatch and js-yaml in the locks · 41 · +48 −33
39 · 9894d0fba · feat(doors): what is given is used or refused, and the page says which · 42+44 · +397 −325
40 · 736ab1212 · feat(start)!: one value holds what a run begins with · 35+46 · +441 −452
41 · ace19735b · fix(money)!: a run stops before its limit · 50 · +92 −280
42 · fb51ce30f · refactor(scoring)!: the second formula goes · 53 · +520 −1481
43 · 9aa9cfb90 · feat(bench): what a writer reads is a fourth side no race asks · 55 · +226 −78
44 · 70c571e08 · feat(potter)!: a round is one request, the whole instruction comes back · 40+56 · +1268 −2368

## Where I left the table (numbers here are members)
- **Setup row (15+34+51): 15 stands alone, 34+51 at 34's place.** 51 edits the final test's offer, which begins at 17;
  15 moved behind 17 would need 17's launch code written for two budgets first.
- **Calls-out row (13+50): 50 stands alone, before 53.** It makes the run's limits a plain budget; at 13 they still
  carry the lives, which go at 20.
- 55 stands right before the round's row. No middle commit was joined with a neighbour to get green.
- Files row (30+45): the reading of a workbook's sheets is laid in the form 44 gives it.
- 37 lays `CycleFacts.verifies` in the form 35 gives it.
- 34+51 leaves the start's warning on undrawn blocks to 42+44, where its check begins.

## Proof (numbers from here on are the new ones)
`git diff origin/base/roots83 HEAD` printed nothing (0 bytes).

- Every commit: `gate.py --only landing-key,ts-types,ruff-check,ruff-format,layering,mypy,tsc` and `pytest tests/rules`
  green, run on commits of the same trees before the last change of messages; 23 to 37 had the
  newer packages that 38 locks installed.
- The whole offline run was made at each of the 44 trees: no leg failed. The key moved in 21 of them, 23 to 43, by
  the new order; each holds the file its own run wrote. `--digests` is the same on tip and base.
- Each count that rises is stated as measured from commit to commit.
- The whole gate on the tip, its tail:
```
offline-run             py         ok    45.7s
journeys                py         ok    13.9s
gate[py+web]: 28 checks green in 60.2s (65.3s of checks), 23 unchanged since green
```

## Still reads as a fix of a fix
- 23 → 42: the goal's code reads the second formula in a few places (52 brought it), and 42 takes them out.
- 43 → 44: the offline leg with a rebase states "no shown questions" in 43; 44 replaces that line.
- 14 → 32 and 12 → 41: the two pairs above that were left apart.

## Messages not confirmed in their diff
- Measured figures no diff can show: times and sizes in 9, 13, 15, 18, 22, 26, shares right in 5, cost and time in 37.
- Left out of 32, as I did not confirm it: "a run whose worker died counts its open call at its hold on every row".
- 4, 41 and 42 had no `BREAKING CHANGE` line; each has one, read against the v0.9.3 tag.
