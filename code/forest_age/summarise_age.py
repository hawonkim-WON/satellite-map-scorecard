"""Does a forest age map give the years since a recorded clearcut?

Usage: python summarise_age.py <params.json> <sampled.csv> <out_json>
Input: one row per cut outline with year (of the cut), TERRITOIRE, cells, nf, pf, h1..h40 (from sample_age.py).
Map age of an outline = the most frequent age among its cells that have an age. Outlines without any such cell count as "no age".
exact : map age + cut year is one of `exact_sums`.   near: it lies within `near_sums`.
old   : map age >= `old_age` (the map saw no change since the start of its series).
before: map age + cut year < near_sums[0] and not old (the map dates the stand to before the recorded cut).
after : map age + cut year > near_sums[1] and not old (the map dates it to after the recorded cut).
All shares are over all outlines. Intervals: districts (TERRITOIRE) are redrawn `resamples` times with a fixed seed.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def main(params_path, csv_path, out_json):
    p = json.loads(Path(params_path).read_text())
    d = pd.read_csv(csv_path)
    H = [f'h{j}' for j in range(1, 41)]
    h = d[H].to_numpy()
    d['aged'] = h.sum(1)
    d['has'] = d.aged > 0
    d['mode'] = np.where(d.has, h.argmax(1) + 1, np.nan)
    s = d['mode'] + d.year
    old = d['mode'] >= p['old_age']
    d['exact'] = s.isin(p['exact_sums'])
    d['near'] = s.between(*p['near_sums'])
    d['old'] = old
    d['before'] = d.has & ~old & (s < p['near_sums'][0])
    d['after'] = d.has & ~old & (s > p['near_sums'][1])
    d['none'] = ~d.has
    d['share_aged'] = d.aged / d.cells.clip(lower=1)
    d['share_planted'] = d.pf / d.aged.clip(lower=1)
    d['abs_err'] = (d['mode'] - (p['exact_sums'][0] - d.year)).abs()
    rng = np.random.default_rng(p['seed'])
    cols = ['exact', 'near', 'old', 'before', 'after', 'none']

    def block(v, ci=True):
        r = {'n': int(len(v)), 'districts': int(v.TERRITOIRE.nunique())}
        for c in cols:
            r[c] = round(float(v[c].mean()), 4)
        r['mean_share_of_cells_with_age'] = round(float(v.share_aged.mean()), 4)
        r['mean_planted_share_of_aged_cells'] = round(float(v[v.has].share_planted.mean()), 4)
        r['outlines_under_half_aged'] = round(float((v.share_aged < 0.5).mean()), 4)
        if ci:
            parts = [g[['exact', 'near']].to_numpy() for _, g in v.groupby('TERRITOIRE')]
            b = np.array([np.concatenate([parts[i] for i in rng.integers(0, len(parts), len(parts))]).mean(0) for _ in range(p['resamples'])])
            r['exact_ci'] = [round(float(x), 4) for x in np.percentile(b[:, 0], [2.5, 97.5])]
            r['near_ci'] = [round(float(x), 4) for x in np.percentile(b[:, 1], [2.5, 97.5])]
        return r

    out = {'outlines': int(len(d)), 'no_cell': int((d.cells == 0).sum()), 'all': block(d)}
    out['by_group'] = {k: block(d[d.year.between(a, b)]) for k, (a, b) in p['groups'].items()}
    out['by_year'] = {int(y): block(g, ci=False) for y, g in d.groupby('year')}
    out['sum_counts'] = {int(k): int(v) for k, v in s.dropna().astype(int).value_counts().sort_index().items()}
    m = d[d.has & ~old]
    out['not_old'] = {'n': int(len(m)), 'mean_abs_error_years': round(float(m.abs_err.mean()), 2), 'median_abs_error_years': float(m.abs_err.median())}
    Path(out_json).write_text(json.dumps(out, indent=1))
    print({k: out['all'][k] for k in cols + ['exact_ci', 'near_ci', 'mean_share_of_cells_with_age']})
    for k, v in out['by_group'].items():
        print(k, {c: v[c] for c in cols + ['mean_share_of_cells_with_age', 'mean_planted_share_of_aged_cells']})


if __name__ == '__main__':
    main(*sys.argv[1:4])
