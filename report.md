# nx-map: the roadmap says what is true now, and in which order

Base `f8988914` (`base/roots84`); `origin/main` of Mon Dec 28 15:51:58 2026 +0100. One commit on `arc/nx-map`, `docs/specs/roadmap.md` alone: +442 −627, 678 → 493 lines, 7,952 → 6,117 words. No code line, function, type or test moves. `backbone-v2.md` needed no edit.

**Checks.** Full `gate.py` at the tip: "28 checks green in 86.1s". Not run: `--digests` and equals-main against the base, as no file outside `docs/` differs. No paid call.

## Every item of the old text

| Old item | Now | Shown by, or overtaken by |
|---|---|---|
| Backbone; retune | alive | § Later, Retune |
| Block picker: one setting / earned blocks at check-in | done / alive | `4cc4e6f4` / Variation and pools |
| Forks: decided, kept, still open | alive, shortened | same heading; the dates went |
| "Two lanes", two windows for key moves | overtaken | § The order: potter's files shut after step 2 |
| Seats at the pin; one authored round with a known-sign arm | alive | step 3; § L4 closure 1–2 |
| Window B: election on unread rows; errored cell a hole; ruler statistics; one walk | done | `2c1eebe15`; `scoring.py::MeasuredCell.hole`; `9308002ca`; `scoring/walk.py::Walk` |
| Window B: `rewrite` kind, own manifests; `p_best_shares`; knobs off their model | done | `284b52b88`; `rasch.py::p_best_shares`; the old ledger's "Done" line |
| Window B: μ0 and τ as a reading; the mechanism axis on the wire | overtaken | the reading went (last seen `2bbc3b927`), only `hold_up` is served; line edits went in `0420dd9f` |
| Window B: #97, #94 | alive, part built | `TranscriptKnobs` stands, L2 does not write it; crown and `next_parent` are knobs |
| Window B: recombination at $0 / its paid comparison | done / alive | `8b1bfa2a2` / Variation and pools 1 |
| Window B: anytime-valid stop, early-winner stop | done as a switch / alive as default | `9308002ca` (`stops_on`) / The right winner |
| Window B: row weight; BBEH's wider bench | alive | Small open items; The bench 1 |
| Spine: setup on the server; TermNorm `/version` | alive | Small open items; Connectors, The old ways |
| Condensing: webapp steps 2–5 / route roster / cheaper gate | alive / done / alive | `webapp-v2.md` / `Resolution` holds it, its root left the ledger in `515a52c65` / Small open items |
| #101, #95, #96, #98, #99, #41, #90, #92, #93, #128 | alive | all ten open on GitHub, each at its lane |
| Preprint: N-arm start / runs, ablation rows | done / alive | `new --root` / The bench 1–3 |
| Old way: a score typed as `:.4f` in a prompt | done | `f847c9b1`; no `:.4f` left in the package |
| Other old ways | alive | table unchanged |
| honest, local; deep; anon | alive | Money and local models; Evolving agent harnesses; Hosted beta |
| bench: errored cells, a round's price by treatment / CAPO's bound, `{bench: 100}` | done / alive | `CUT_STOPS`, `optimizer_round_price` / The bench, two questions |
| Lanes A and C | alive | Hosted beta; § Later. Letter codes dropped |
| Presets' members, PUCT, SIFT, TypeQL | alive | under The bench |
| Tuning: bar and path | alive | board; block screen now has its setting (`d5011a4f`) |
| Tuning: whole engine at a tenth of its price | overtaken, method kept | `85b0535c`, `0420dd9f` replaced that engine; the tenth itself was never read |
| Board 1, 2, 4, 6 (proxy, bench size) | kept as findings of the old engine | board 1–5 |
| Board 3 (three arms or five); board 5 (row in two clusters) | overtaken; done | one candidate a round; `schemas.py::_struck` |
| Board 6: one ruler a seat; bench 100; compare campaign / seat screen | done / alive | `l4.md`; `family.yaml` / § L4 closure 1. The wider clip is overtaken: at 100 rows it binds past 50 |
| Leads: warm gate; L2 runaways | alive, with events | board, Leads |
| L4 1 (cheap default); 3 (outer election never run) | done | `family.yaml` $2.50, two rounds; benchmarks, the `trec` rounds |
| L4 2, 4, 5, 6, 7, 8, 9 | alive | § L4 closure, Survey round; model lever and spend term are done (`a8195637`) |
| Variation and pools; survey; probe | alive | § Later. The `seed-screen` verb is gone (`8f1cc69ef`) |
| The right winner: false cuts, one crown, pooling, tie, price of a row | alive | § Later; mostly bites with several candidates a round |
| Host assistant; check-in; embedding; connectors; emits; MLflow; judged; harnesses | alive | § Later; R1's token is done (`30af50704`), as are the MCP doors |
| Small: look-ahead ceiling | overtaken | `7cb788af`, one press bounds all calls |
| Small: exit gate on `l1_generate_hash`; schema axes; all others | alive | Small open items; that hash and `proxy_lift_corr` are in no code, so said in words |

## Pointers to mend (not edited)
- `paper/README.md:8` "§ Sequence" → § The bench; `:63` "stages 5–6" → items 1–2.
- `paper/plans/comparability.yaml:1` "Order item 5" → item 1; `budget-dimension.yaml:1` "Order item 6" → item 2. Both were stale before.
- `docs/research/benchmarks.md:275`: "the election is Window B's, which now goes first" names what is gone. Its "board, item 4" still holds.
- `family.yaml:97` calls the manifest's ε 0.05; it is 0.2.

## Hardest to judge
1. **The waits and starting events.** The brief gives the order, not what steps 4 to 6 wait for, and few old items named an event. Those are mine: read steps 4–6 and each "Starts when" as proposals.
2. **The right winner.** With one candidate a round most of it has nothing to act on, yet L4's outer race still runs three. Kept whole, under Later.
3. **Which old findings still bind.** I kept what rules something out and dropped replicate tables. The hotpotqa and legalbench replicate figures stand in no other document, only in git.
