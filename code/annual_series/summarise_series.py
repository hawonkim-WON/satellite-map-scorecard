"""Does a yearly land cover series made with one method show a dated clearcut in its year?

Usage: python summarise_series.py <params.json> <sampled.csv> <out_json>
Per outline: tree share t<year> in each yearly map. A drop in year y: t(y-1) - t(y) >= `drop`.
First drop: the first year with a drop at or after (year of the cut - 1). False alarm: a drop in a year before (year of the cut - 1).
Headline: of all clearcuts read in every year, the share whose first drop is in the year of the cut; also the year after, later, never.
Also by half-year of the cut (H1 = January-June by the middle day of the work) and the mean tree share by years relative to the cut.
Intervals: districts are redrawn `resamples` times with a fixed seed.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def rate(v, col, p, rng):
    r = {'n': int(len(v)), 'share': round(float(v[col].mean()), 4)}
    parts = [g[col].to_numpy() for _, g in v.groupby('TERRITOIRE')]
    if len(parts) > 1:
        vals = [np.concatenate([parts[i] for i in rng.integers(0, len(parts), len(parts))]).mean() for _ in range(p['resamples'])]
        r['ci'] = [round(float(x), 4) for x in np.percentile(vals, [2.5, 97.5])]
    return r


def main(params_path, csv_path, out_json):
    p = json.loads(Path(params_path).read_text())
    y0, y1 = p['map_years']
    d = pd.read_csv(csv_path, dtype={'TERRITOIRE': str})
    cols = [f't{y}' for y in range(y0, y1 + 1)]
    v = d[d[cols].notna().all(axis=1)].copy()
    t = v[cols].to_numpy()
    drops = (t[:, :-1] - t[:, 1:]) >= p['drop']          # column j = drop in year y0 + 1 + j
    yrs = np.arange(y0 + 1, y1 + 1)
    cut = v.year.to_numpy()
    first = np.array([next((int(y) for y, f in zip(yrs, row) if f and y >= c - 1), 0) for row, c in zip(drops, cut)])
    off = np.where(first > 0, first - cut, 99)
    v['same'] = (off == 0).astype(float)
    v['next'] = (off == 1).astype(float)
    v['before'] = (off == -1).astype(float)
    v['later'] = ((off >= 2) & (off < 99)).astype(float)
    v['never'] = (off == 99).astype(float)
    v['same_or_next'] = v.same + v.next
    v['false_alarm'] = np.array([bool(row[yrs < c - 1].any()) for row, c in zip(drops, cut)]).astype(float)
    v['years_before'] = np.array([int((yrs < c - 1).sum()) for c in cut])
    v['half'] = np.where(v.month <= 6, 'H1', 'H2')
    rng = np.random.default_rng(p['seed'])
    out = {'sampled': int(len(d)), 'read_in_every_year': int(len(v)), 'districts': int(v.TERRITOIRE.nunique())}
    keys = ['same', 'next', 'same_or_next', 'later', 'never', 'before']
    out['all'] = {k: rate(v, k, p, rng) for k in keys}
    out['by_half_year'] = {h: {k: rate(g, k, p, rng) for k in ('same', 'next', 'never')} for h, g in v.groupby('half')}
    out['by_cut_year'] = {str(int(c)): {'n': int(len(g)), **{k: round(float(g[k].mean()), 4) for k in keys}} for c, g in v.groupby('year')}
    fa = v[v.years_before > 0]
    out['false_alarm_before_the_cut'] = {'outlines_with_earlier_years': int(len(fa)), 'with_a_drop': rate(fa, 'false_alarm', p, rng),
                                          'drops_per_outline_year': round(float(sum(row[yrs < c - 1].sum() for row, c in zip(drops, cut)) / fa.years_before.sum()), 4)}
    rel = {}
    for k in range(-4, 6):
        vals = [t[i, c + k - y0] for i, c in enumerate(cut) if y0 <= c + k <= y1]
        if vals:
            rel[str(k)] = {'n': len(vals), 'tree_share': round(float(np.mean(vals)), 4), 'mostly_tree': round(float(np.mean(np.array(vals) > 0.5)), 4)}
    out['tree_share_by_years_from_cut'] = rel
    for h in ('H1', 'H2'):
        m = (v.half == h).to_numpy()
        out[f'tree_share_by_years_from_cut_{h}'] = {str(k): round(float(np.mean([t[i, c + k - y0] for i, c in enumerate(cut) if m[i] and y0 <= c + k <= y1])), 4) for k in range(-1, 3)}
    Path(out_json).write_text(json.dumps(out, indent=1))
    for k, x in out.items():
        print(k, x)


if __name__ == '__main__':
    main(*sys.argv[1:4])
