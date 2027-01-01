# nx-join: the series is built, and one judge stands in its way

`arc/nx-join`, five commits on `base/roots87`. **The full gate is red: 27 of 28 checks pass, `journeys` fails one fact.** No paid call was made.

**Needed first, from a judge's author (I did not edit it).** `the_winner_is_right_then_cheap` skips every round whose goal holds `more_right`. The shipped goal now always holds 3, and the leg's `GOAL` (`scripts/offline_run.py:232`) leaves the field unset, so the rule reads no round and says "held vacuously". It names no wrong decision. Adding `more_right=None` to that line, tried in a scratch tree, turns all 9 journeys green and moves no key. Red from commit 4 on, by its cause; I ran the journeys only at the tip. The charge itself (3 in 100) then still has no journey: a new scenario.

**Commits** (package lines; base 104045)
1. `a29e3833` faces, first: 103870.
2. `c1bf7a68` faces, second: 103795.
3. `00dd427e` dead lines: 103793. `Names.optional` is gone. The labelled half of `failing_samples` and `MISS_PANEL_CHARS` stay: L4's `panels` lever can put that panel before the critique.
4. `7fbf8574` price: 103793.
5. `830602f8` L4, outer and seats as one: 103803, 10 more (its `Size:` line says why). Tip: 242 under the base; test lines 9894 to 9803.
At each commit the named checks and `tests/rules` were green.

**What met, and how it was settled**
- **Price is charged once.** `family.yaml`'s own `more_right: 2` is gone, L4 runs on the shipped 3 through `RunGoal.charge`, and the barrier "a crown needs a lead of 0" is gone with it.
- **A goal is always held**, L4's outer included, so every "no goal" branch went.
- **`stand_decline` now asks `chosen`**, as the election does. Its lead is the plain reading: where a goal has a time or price limit, the election's lead is weighed by that and this one is not.
- **The race's cut is left as it is.** It compares draws of ability on a logit scale, and the charge is a share of right answers, so it is no constant shift. It would take: each draw turned into an expected share on the shared cells, each arm's price at every look, and both filed for the replay. Until then a much cheaper arm far behind can be cut before its price is read.
- **The writer's thinking is a lever of its call**, so the seats' `_call_levers` folded into the faces' `_lever_fields`.

**Rehearsal** (faked provider; 3 fresh and 3 stuck seats, one by `came_from:`; 2 held out; origin and two rounds)
- Crowned at about 0.4 of the optimizer's price, 0.8 points behind: "fitness 0.780 against C0's 0.788 on 6 cells, fewer right, but worth it: 0.5 times the price".
- The planted worse arm (`questions_shown` 20) was cut. An arm 2.7 points better at 3.5 times the price lost. Three settings at once was refused before a cell. Held out: 0.780 to 0.850.
- In all 35 filed inner campaigns, the whole laid config, each knob and each call differ from the origin's only in what the arm named, or inherited from its parent.

**Offline legs against the base.** Commits 1 to 3: all 577 files equal. Commit 4: requests and the filed goal move, no decision does. Commit 5: only `nested/l4`, `potter/l4-mixed` and `potter/l4-forked-in-walk` move, since their inner runs have other settings and keys and so draw other fake answers. Keys: all six moved with the price, potter's and the estimator's again with L4.

**Sentences that changed**
- Potter's request: "counting right answers, then the cheaper" → "…, twice the price for 3 more right in 100, half for 3 fewer". Memory: "has the larger lift" → "is worth more after what it takes". The goal line reads the same way.
- Page: "Of two prompts as right, take the cheaper/faster" → "Beside right answers, count the price/time". Help: "Blank, … always wins …" → "A prompt that takes twice as much wins only with more than this many more right in 100, and one that takes half may get up to this many fewer. Blank, more right always wins, whatever it takes." The `--set` help follows.
- Verdicts: new "fewer right, but worth it: 0.5 times the price"; "it has not separated from the adopted" → "its lift over the adopted on its round's draw does not clear zero".
- A campaign begun from another run's winner: "is a first draft that nobody has improved yet" → "was written by an earlier run and is good, but not finished". No leg covers it, so it is an unmeasured change outside L4.
- L4 only: the writer is told its rows are whole optimizer runs; each setting shows "— now …"; the console row drops `θ Δ`.

**From a pool file to the first paid round.** The file: `draw: 0`, `searched: 24`, `held_out: 8`, `seats:`, each `{id, inner_dataset, run_seed}`, with `held_out: true` if held out; a stuck one adds `start: {llm_only: {instruction: "…"}}` and `came_from: <campaign id>` or `read: [ids]`. Half of each role must be stuck. Put `PROMPTPOTTER_SELF_SEATS=<file>` and `OPENROUTER_API_KEY` in `.env`, then:
`python -m promptpotter new promptpotter-self/run --set config.sp_budget_origin=24 --set config.optimization.nodes.adaptive_queue.config.sp_budget_round=24 --set config.optimization.elimination_n_min=8 --set config.optimization.budget.usd=<cap> --max-rounds 1 --preview`; drop `--preview` to start. In the faked world this previews.

**Still owed:** the judge's line above, then a green gate; a real `--preview` price (no provider here; the faked one said "Nothing measured prices them"); the cut reading price.
