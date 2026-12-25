"""The derived numbers of the report: pairs by spread, and what 12 pairs find today."""
from scipy import stats

for n, sd, pair in (("rules", 15.4, 1.815), ("house", 14.6, .604), ("public", 9.6, 4.5), ("pooled", 14.5, 1.815)):
    p = [z ** 2 * sd ** 2 / 25 for z in (1.645 + .8416, 1.96 + .8416)]
    print(n, "pairs for +5", [round(x, 1) for x in p], "cents", round(p[0] * pair), "| pairs for +3", round(2.4866 ** 2 * sd ** 2 / 9))
for shrink, name in ((1, "last score"), (.92, "area")):
    print(name, "12 pairs, 5% one-sided:", {e: round(1 - stats.nct.cdf(stats.t.ppf(.95, 11), 11, shrink * e / (14.5 / 12 ** .5)), 2) for e in (5, 10)},
          "pairs needed", round(52 / shrink ** 2, 1))
