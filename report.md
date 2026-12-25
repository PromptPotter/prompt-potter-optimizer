# mx6: the same points for less: the price of an answer

## 1. In five sentences
- Within a round, a prompt that makes the solver write more is not a better prompt, yet the candidates of one round often differ in answer length by a factor of two to three, so some money can be saved without losing points.
- The surest saving is to switch off a re-asking pass that no decision reads: 9 to 10% of a run's whole bill on the public sets, about 4% on the small own sets, no point lost, no line of code.
- On the own sets, letting the crown count price (5 points per doubling) leaves the user with a prompt about 17% cheaper per use, and stopping a candidate that is twice as dear and not ahead halfway saves about 6% of a round's answers.
- On the public sets both rules bring next to nothing (5% in use, 1% of the answers): there most candidates cost about the same, because the solver mostly pays for reading the question.
- The first is certain by construction; the other two held on the second half of the own sets, the crown rule at half its size, and both are small in cents: 0.03 to 0.04 a run each.

## 2. The table
Points are against today's loop, over all sets; the two halves are in section 3. Errors are over datasets (11 public, 30 own).

| mechanism | in one line | points at a run's end | cents a run | confirmed on the second half? | where, lines |
|---|---|---|---|---|---|
| A. overlap pass off | the crowned prompt is not asked the start's rows again | 0 (nothing reads it) | public -0.18 to -0.22 (by half 8.7+-0.6 and 9.8+-0.9% of the bill); `d_*` -0.03 (3.9 and 4.4%) | yes | `origin_panel_cells: 0`, a setting that exists; 0 lines, or a deletion |
| B. price in the crown | rank by points less 5 per doubling of price | public +0.10+-0.44, own -0.52+-0.23, at most | public -0.03 (1.3%), own -0.04 (4.9%); **price in use: public -5%, own -17%** | own yes, at half the size; public: no effect worth having | `election.py::RoundWinner.decide`, about 5 (estimate) |
| C. stop the dear one | half the rows asked, price at least 2x the standing prompt's, not ahead: stop | public -0.1+-0.2, own -0.1+-0.1 | public -0.015 (1.0+-0.4% of the rounds' answers), own -0.035 (6.2+-1.5%) | own yes, public no | `race.py::PoBBCheck.check`, about 10 (estimate) |
| (D. answer ceiling 768) | half of today's 1536 | at most -0.1 to -0.2 | 3 to 5% of the solver's cents | yes | dataset setting; see section 3 |
| today | most points wins | 0 | 2.2 public, 0.8 own | | |
| no information | a random fully asked candidate stands | a round, against holding, hunting half: public +2.9 (today +3.3), own +6.0 (today +10.0) | as today | | |
| cheapest crownable | of all that beat the standing prompt, the cheapest | public +0.1+-0.7, own -1.5+-0.4 | 3 to 4% less; in use -12 and -13% | | far end of a tie-break |

The far end for points: with a true spread of 6 to 8 points, a perfect choice among three or four fully asked candidates would stand 6 to 7 above their mean each round. That is arithmetic, not a replay; price does not touch it, and it is mx0's question.

"Points at a run's end" is the loss of one round times the rounds of a run (4.2 public, 3.0 own). That is an upper bound: today's own replayed gains sum to about 10 and 30, the hidden rows show 8 and 22.

## What was measured on the way
- **Reproduced**: 45.3 / 54.3, 33.2 / 43.0, 45.0 / 52.4.
- **Points against length inside a round** (length read on one half of the rows, points on the other): a doubling goes with -1.3+-0.5 points on the public sets (9 of 11 downwards), -1.7+-1.0 on the own ones. Among candidates asked every row: -0.9+-0.5 and +0.3+-0.4. Length buys nothing.
- **Longer prompts are another matter**: on the own sets 100 more prompt tokens go with +2.2+-0.6 points (complete candidates), probably because there the rule itself has to be written down; on the public sets +1.2+-2.1.
- **Over a run** answers grow x1.5 on both kinds, the prompt by 122 (public) and 83 (own) tokens. 1,000 uses cost 3.75 cents at the start and 4.93 at the end (public), 0.53 and 0.80 (own). The growth is split between a longer prompt (+0.68, +0.16) and longer answers (+0.72, +0.10).
- **Dear stays dear**: children give back only 20% (+-6 to 8) of what their parent was dearer than its own. With the other 80% passed on, today's growth per round chains to x1.55 and x1.76 on the hunting half; measured on the hidden rows of all sets, x1.52 and x1.72. The price effects at a run's end above use this chain.
- **What the solver is paid for**: reading is 59% of its cents on the public sets, 44% on the own ones.
- **The optimizer's two calls** (MiniMax or DeepSeek, no reasoning): input is about 80 to 95% of their tokens and 45 to 80% of their cents (`ship`: critique 80%, proposer 50%).
- **The fixed text** is about 1,000 tokens of the proposer's 4,800 and 700 of the critique's 4,400 (4,173 and 2,981 characters, at about 4.2 a token; the reply schema and the task text come on top and are not in the table). By `dispatch/layout.py` it already stands before what changes.
- **A cached prefix** at a tenth of the price ([MiniMax M3.1 flash: 0.15 and 0.015](https://openrouter.ai/minimax/minimax-m3.1-flash/api); [DeepSeek's own API discounts more](https://api-docs.deepseek.com/quick_start/pricing)) saves at most 0.08 cents of a `ship` run (3%) and 0.014 of a `ds` run (0.7%), if every call hits. There is nothing to build: the order is right, the rest is the provider's. These prices come from a web search summary, the live page was not reachable; the runs were billed about 0.12 / 0.55 and 0.02 / 0.10.

## 3. What to build, in this order
**A. Switch the overlap pass off.** Rule: `origin_panel_cells: 0`.
- `runner/measure.py::measure_overlap` says "No election, crown or stop reads the reading". None of its 9,901 paid answers was used again by a later round. The self-optimization datasets already lay the 0.
- It can delete `measure_overlap`, `line_origin_panel` and the views on them.
- What goes: the reading "each pick against the start on the same rows", optimistic by the docs' own words. The final check is the honest one.
- Paid test: none needed.

**B. Price in the crown.** Rule: `u = 100*lift - 5*log2(price / price of the standing prompt)` over the rows both answered, price = the whole answer at list price, prompt included. Of the arms today's `crown` text reads true for, those with `u > 0` are ranked by `u`; if none, the standing prompt stays.
- Smallest place: the ranking in `RoundWinner.decide`. It REPLACES the tie rule "more cells, then the first walked".
- Price must be weighed in one place: a dataset with `keep(tokens, 0.08, ...)` in its objective would pay twice. That `keep` weight, replayed on price, gives 3.1+-0.8% a round on the own sets at -0.11+-0.06 points; B gives 7.5+-2.0% at -0.17+-0.08.
- By half, a round: own hunt -0.29+-0.10 points, -9.4+-3.1% price; own confirm +0.01+-0.11, -4.4+-1.5%; public confirm +0.13+-0.20, -0.7+-0.2%. In the 257 rounds with every candidate complete: own -0.05+-0.23, -10.8+-4.6%.
- What can go wrong: sets where the good prompt has to reason aloud. A prompt eight times as dear needs 15 points. 3 points a doubling is the careful choice (own -13% in use, -0.35+-0.19 points).
- Left open: whether proposals grown from cheaper parents are as good. Test: own sets, DeepSeek in both roles, today against B, 30 runs an arm: 60 runs, 18 to 27 cents. It shows a 17% cheaper prompt at two errors (two runs of one set differ by 0.36 in log price); if the smaller second half is the truth, about 80 an arm are needed. It cannot settle half a point (two runs differ by 15).

**C. Stop a dear candidate that is not ahead.** Rule: with half of the round's rows asked, an arm whose price is at least 2x the standing prompt's and whose lift is not above 0 stops.
- It comes beside the p_best cut and replaces nothing, so it is the least welcome of the three: only if B is built, from the same price reading. The same 60 runs test it.
- By half: own 6.0+-1.8 then 6.6+-2.7% of the rounds' cents, -0.04+-0.04 then +0.02+-0.02 points a round; public 1.8 then 0.4%.

**Not recommended, but worth a look: the ceiling (D).** 7% of all solver cents buy answers that ran to 1536 tokens and score 1 to 2 of 100. A ceiling of 768 costs at most 0.09 and 0.24 points (public halves), 0.10 and 0.04 (own), counting every longer answer as lost. The house rule is that a long answer is cured by the prompt, not by a cap; `calc-repair-order` and `justlogic` would lose up to 0.9.

## 4. Tried and dropped
27 crown rules and 24 stop rules on the hunting half; 6 and 3 of them were then run on the second. Five ceilings were looked at on all sets before the halves were read, so D is the weakest confirmation.
- Cheapest among exact ties: -1.2+-0.2% a round, 0 points. B contains it.
- Cheapest within 5 / 10 points of the best (hunt): own -3.3 / -5.1% for -0.3 / -0.6 points. Worse than a weight.
- The same with the standing prompt among them, 10 points (hunt): -12.5% for -1.0 points.
- Weight on answer length alone, 3 points (hunt): own -8.6% for -0.23 points; as good as price, but blind to the prompt.
- Veto on 2x price unless 10 points ahead: own -4.9+-1.8% a round, -0.08+-0.05 points. Cruder than B, nearly as good.
- Veto on 1.5x price whatever the points (hunt): own -5.7+-1.1 points a round.
- A cheaper prompt crowned without winning points, 5 a doubling (hunt): own -11.8% for -0.27+-0.14; not run on the second half.
- Fewer rows for dear candidates (stop at a quarter, 2x, not ahead): own 10.2+-2.5% of cents, but -0.16+-0.06 points a round. At half the rows and 1.25x: 7.8% for -0.22+-0.08.
- Ceiling 512: up to 2.3 points lost on one own set, 4.3 on one public.

## 5. Wrong or worth knowing in the table and the docs
- **"Two thirds to nine tenths of a run's bill are answers of the cheap solver" does not hold on the small own sets with a dear optimizer**: 30% in `d_ship`, 17% in `d_glmw` (69% in `d_ds`). There the optimizer model is the bill.
- **"Answers" misleads for the public bill**: more than half of the solver's cents are for reading, not writing.
- **The 102 tokens a row of the previous release** read 98 here, paid rows without the final check (139 for `ship` agrees).

## How it was replayed
- Crown: 3/4 of a round's rows elect, the other 1/4 judge points and price, 40 random splits (60 in the hunt). The public draws `-s1` to `-s3` count as one set; halves are split on that name.
- A cut arm can never be crowned in the loop, so it is not electable here. For C, only rows really asked count as saved, and points are lost only when the stopped arm would have been crowned.
- One bias remains: the race had seen the judging rows when it let an arm live. It is the same for every rule.
- Prices are fitted from the table (Llama 0.0485 / 0.0813, DeepSeek 0.0198 / 0.10 dollars a million), so a provider's mood does not elect.
- In `scripts/mx6/`: `MECH=<folder of cells.py> python <name>.py`; `b_where.py` first, `j_confirm.py elect` before `j_confirm.py chain`.
