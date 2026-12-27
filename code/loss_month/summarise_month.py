"""Does the year on the loss map depend on the season of the cut?

Usage: python summarise_month.py <params.json> <scored.csv> <out_json>
Input: the table written by `../row20_loss_year/src/score_year.py` (cells per loss year inside each outline) for units whose work
dates fall inside one calendar year (`year`) and whose middle day falls in `quarter` (Q1 = January-March ... Q4 = October-December).
Found: at least `min_loss_share` of the cells carry a loss year. Map year: the loss year carried by most loss cells.
Headline: of found units, share whose map year equals the calendar year of the work, for each quarter.
Intervals: management units are redrawn `resamples` times with a fixed seed.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def rate(v, col, p, rng):
    r = {'n': int(len(v)), 'yes': int(v[col].sum()), 'share': round(float(v[col].mean()), 4) if len(v) else None}
    if len(v) and v.TERRITOIRE.nunique() > 1:
        parts = [g[col].to_numpy() for _, g in v.groupby('TERRITOIRE')]
        vals = [np.concatenate([parts[i] for i in rng.integers(0, len(parts), len(parts))]).mean() for _ in range(p['resamples'])]
        r['ci'] = [round(float(x), 4) for x in np.percentile(vals, [2.5, 97.5])]
    r['management_units'] = int(v.TERRITOIRE.nunique())
    return r


def main(params_path, csv_path, out_json):
    p = json.loads(Path(params_path).read_text())
    d = pd.read_csv(csv_path, dtype={'TERRITOIRE': str})
    v = d[d.n00 >= 0].copy()
    h = v[[f'n{k:02d}' for k in range(25)]].to_numpy()
    cells, loss = h.sum(1), h[:, 1:].sum(1)
    v['found'] = loss / cells >= p['min_loss_share']
    v['map_year'] = 2001 + h[:, 1:].argmax(1)
    v['offset'] = v.map_year - v.year
    rng = np.random.default_rng(p['seed'])
    out = {'units': int(len(d)), 'read': int(len(v)), 'found': rate(v, 'found', p, rng)}
    f = v[v.found].copy()
    f['same'] = f.offset == 0
    f['next'] = f.offset == 1
    f['same_or_next'] = f.offset.isin([0, 1])
    out['all_quarters'] = {'same_year': rate(f, 'same', p, rng), 'same_or_next_year': rate(f, 'same_or_next', p, rng)}
    out['by_quarter'] = {q: {'same_year': rate(g, 'same', p, rng), 'next_year': rate(g, 'next', p, rng),
                             'offset_counts': {str(int(k)): int(n) for k, n in g.offset.clip(-3, 3).value_counts().sort_index().items()}} for q, g in f.groupby('quarter')}
    out['by_month'] = {str(m): {'n': int(len(g)), 'same_year': round(float(g.same.mean()), 4), 'next_year': round(float(g.next.mean()), 4)} for m, g in f.groupby('month')}
    out['by_year'] = {str(y): {'n': int(len(g)), 'same_year': round(float(g.same.mean()), 4)} for y, g in f.groupby('year')}
    out['by_quarter_and_period'] = {f'{q} {k}': {'n': int(len(g)), 'same_year': round(float(g.same.mean()), 4)}
                                    for (q, k), g in f.groupby(['quarter', np.where(f.year <= 2018, '2014-2018', '2019-2023')])}
    Path(out_json).write_text(json.dumps(out, indent=1))
    for k, x in out.items():
        print(k, x)


if __name__ == '__main__':
    main(*sys.argv[1:4])
