"""The banked answers as tables: `from cells import load, rounds, held_out`. Standard library and numpy only.

load(exp)      -> {"runs", "cells", "arms", "rounds", "calls"}: lists of dicts, as filed (strings)
rounds(exp)    -> one Round per optimizing round, its candidates' scores on the round's rows as one matrix
held_out(exp)  -> {campaign: [(arm, {row: score}), ...]}: the unseen rows, each graded prompt in the order it stood
"""
from __future__ import annotations

import csv
import gzip
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

DATA = Path(__file__).with_name("data")
PUBLIC = ("p_ship", "p_ds", "p_K", "p_old")
SOLVER = ("s_ship", "s_K")  # ten of the public sets again, answered by DeepSeek V4.1 flash: high levels
HOUSE = ("d_ship", "d_ds", "d_glmf", "d_glmw")
HIDDEN = tuple(f"g_{k}{x}" for k in "lcs" for x in "abcd")


def _read(exp: str, kind: str) -> list[dict[str, str]]:
    with gzip.open(DATA / f"{exp}.{kind}.csv.gz", "rt", encoding="utf8", newline="") as h:
        return list(csv.DictReader(h))


def load(exp: str) -> dict[str, list[dict[str, str]]]:
    return {kind: _read(exp, kind) for kind in ("runs", "cells", "arms", "rounds", "calls")}


def labels() -> dict[tuple[str, str], dict[str, str]]:
    """(exp, campaign) -> which variant of the optimizer an inner run of a self-optimization is, and its grade."""
    with gzip.open(DATA / "labels.csv.gz", "rt", encoding="utf8", newline="") as h:
        return {(r["exp"], r["campaign"]): r for r in csv.DictReader(h)}


@dataclass
class Round:
    exp: str
    campaign: str
    dataset: str
    seed: str
    cycle: str
    round: int
    rows: list[str]  # the round's rows, in the order the adopted prompt (or the first arm) was asked them
    arms: list[str]  # candidates, then the adopted prompt last
    adopted: str
    crowned: str  # the prompt that stands after the round
    ending: str
    score: np.ndarray  # arms x rows; nan where an arm was cut before the row, or its answer failed
    usd: np.ndarray  # the same shape: what each answer cost
    order: np.ndarray = field(repr=False)  # the same shape: the place in the run's log each answer was filed at


def rounds(exp: str) -> list[Round]:
    held = load(exp)
    run = {r["cycle"]: r for r in held["runs"]}
    closed = {(r["cycle"], int(r["round"])): r for r in held["rounds"]}
    cells: dict[tuple[str, int], dict[str, dict[str, tuple[float, float, int]]]] = defaultdict(lambda: defaultdict(dict))
    for c in held["cells"]:
        if c["role"] not in ("panel", "adopted") or c["round"] in ("", "0"):
            continue
        s = np.nan if c["score"] in ("", "err") else float(c["score"])
        cells[c["cycle"], int(c["round"])][c["arm"]][c["row"]] = (s, float(c["usd"] or 0), int(c["seq"]))
    out = []
    for (cyc, rnd), by in sorted(cells.items()):
        end = closed.get((cyc, rnd))
        if end is None or end["adopted_before"] not in by:
            continue  # a round that never closed, or whose adopted prompt was not asked again
        adopted = end["adopted_before"]
        arms = [a for a in by if a != adopted] + [adopted]
        rows = sorted({q for a in arms for q in by[a]}, key=lambda q: min(by[a][q][2] for a in arms if q in by[a]))
        grid = np.full((3, len(arms), len(rows)), np.nan)
        for i, a in enumerate(arms):
            for j, q in enumerate(rows):
                if q in by[a]:
                    grid[:, i, j] = by[a][q]
        r = run[cyc]
        out.append(Round(exp, r["campaign"], r["dataset"], r["seed"], cyc, rnd, rows, arms, adopted, end["leading"], end["ending"], *grid))
    return out


def held_out(exp: str) -> dict[str, list[tuple[str, dict[str, float]]]]:
    """In the order the prompts stood: the start first, the prompt handed over last. The final check files its
    prompts in an order of its own, so the order is read off the rounds, never off the rows."""
    held = load(exp)
    run = {r["cycle"]: (r["campaign"], int(r["forked"])) for r in held["runs"]}
    stood: dict[str, dict[str, int]] = defaultdict(dict)  # campaign -> prompt -> the last place it stood at
    at = 0
    for r in sorted(held["rounds"], key=lambda r: (*run[r["cycle"]], int(r["round"]))):
        for arm in (r["adopted_before"], r["leading"] if r["ending"] != "held" else ""):
            if arm:
                at += 1
                stood[run[r["cycle"]][0]][arm] = at
    out: dict[str, dict[str, dict[str, float]]] = defaultdict(dict)
    for c in held["cells"]:
        if c["role"] == "bench" and c["score"] not in ("", "err"):
            out[run[c["cycle"]][0]].setdefault(c["arm"], {})[c["row"]] = float(c["score"])
    return {k: sorted(v.items(), key=lambda kv: stood[k].get(kv[0], -1)) for k, v in out.items()}


if __name__ == "__main__":
    for group in (PUBLIC, HOUSE, HIDDEN):
        for exp in group:
            rs, ho = rounds(exp), held_out(exp)
            full = [r for r in rs if not np.isnan(r.score).any()]
            gain = [np.mean(list(v[-1][1].values())) - np.mean(list(v[0][1].values())) for v in ho.values()]
            print(f"{exp:7} rounds {len(rs):4}, complete {len(full):4}, candidates a round {np.mean([len(r.arms) - 1 for r in rs]):.1f}, rows {np.median([len(r.rows) for r in rs]):.0f}; "
                  f"held-out gain at the end {100 * np.mean(gain):+.1f} over {len(gain)} runs")
