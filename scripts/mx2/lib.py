"""Shared by the mx2 replays: rounds as matrices, a leave-one-campaign-out row bank, errors over datasets."""
import hashlib, re, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "briefs" / "mech"))
from cells import HIDDEN, HOUSE, PUBLIC, held_out, load, rounds  # noqa: E402

GROUPS = {"public": PUBLIC, "house": HOUSE, "hidden-rule": HIDDEN}
ALL = PUBLIC + HOUSE + HIDDEN


def base(name):  # p_old files one name per seed; the dataset is the unit, so the seed suffix goes
    return re.sub(r"-s\d$", "", name)


def half(name):
    return int(hashlib.sha1(name.encode()).hexdigest(), 16) % 2


def group(exp):
    return "public" if exp[0] == "p" else "house" if exp[0] == "d" else "hidden-rule"


class Bank:
    """Every campaign's graded answers on a dataset's rows; `rate` leaves one campaign out."""
    def __init__(self):
        self.c = defaultdict(lambda: defaultdict(dict))  # (dataset,row) -> campaign -> {arm: score}
        for e in ALL:
            d = load(e)
            run = {r["cycle"]: r for r in d["runs"]}
            for c in d["cells"]:
                if c["score"] in ("", "err"):
                    continue
                r = run[c["cycle"]]
                self.c[base(r["dataset"]), c["row"]][e + r["campaign"]][c["arm"]] = float(c["score"])

    def rate(self, ds, row, skip, prior=(0.5, 1.0)):
        """(smoothed share right, distinct prompts read) over other campaigns' prompts."""
        by = {}
        for camp, arms in self.c[ds, row].items():
            if camp != skip:
                by.update(arms)
        n = len(by)
        m, w = prior
        return (sum(by.values()) + m * w) / (n + w), n


def load_rounds(complete_only=False, min_full=2):
    """Rounds as (meta, Y candidates x rows, a adopted): the candidates asked every row, adopted asked every row."""
    out = []
    for e in ALL:
        for r in rounds(e):
            a = r.score[-1]
            keep = ~np.isnan(a)
            full = ~np.isnan(r.score[:-1][:, keep]).any(1)
            if keep.sum() < 0.9 * len(a) or full.sum() < min_full:
                continue
            if complete_only and not full.all():
                continue
            out.append(dict(exp=e, group=group(e), ds=base(r.dataset), camp=e + r.campaign, round=r.round,
                            rows=[q for q, k in zip(r.rows, keep) if k], Y=r.score[:-1][full][:, keep], a=a[keep],
                            n_arms=len(r.arms) - 1, all_full=bool(full.all())))
    return out


def ds_mean(vals, ds, B=2000, seed=0):
    """Mean over datasets of the dataset means, and its error from drawing whole datasets again."""
    by = defaultdict(list)
    for v, d in zip(vals, ds):
        if not np.isnan(v):
            by[d].append(v)
    m = np.array([np.mean(v) for v in by.values()])
    if len(m) < 2:
        return (m.mean() if len(m) else np.nan), np.nan
    rng = np.random.default_rng(seed)
    return m.mean(), m[rng.integers(0, len(m), (B, len(m)))].mean(1).std()
