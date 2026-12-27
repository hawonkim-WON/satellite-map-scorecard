"""Does the loss map put a clearcut in the year the government record gives?

Usage: python summarise_year.py <params.json> <scored.csv> <out_json>
Found: at least `min_loss_share` of the cells inside the outline carry a loss year (any year).
Map year of a found clearcut: the loss year carried by most of its loss cells.
Headline 1: of found clearcuts, share whose map year equals the recorded year.
Headline 2: share whose map year is the recorded year or the year after.
Intervals: management territories are redrawn `resamples` times with a fixed seed.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def rate(v, col, p, rng, ci=True):
    r = {'n': int(len(v)), 'yes': int(v[col].sum()), 'share': round(float(v[col].mean()), 4) if len(v) else None}
    if ci and len(v) and v.TERRITOIRE.nunique() > 1:
        parts = [g[col].to_numpy() for _, g in v.groupby('TERRITOIRE')]
        vals = [np.concatenate([parts[i] for i in rng.integers(0, len(parts), len(parts))]).mean() for _ in range(p['resamples'])]
        r['ci'] = [round(float(x), 4) for x in np.percentile(vals, [2.5, 97.5])]
    return r


def main(params_path, csv_path, out_json):
    p = json.loads(Path(params_path).read_text())
    d = pd.read_csv(csv_path)
    cols = [f'n{k:02d}' for k in range(25)]
    v = d[d.n00 >= 0].copy()
    h = v[cols].to_numpy()
    cells, loss = h.sum(1), h[:, 1:].sum(1)
    v['loss_share'] = loss / cells
    v['found'] = v.loss_share >= p['min_loss_share']
    v['map_year'] = 2001 + h[:, 1:].argmax(1)
    v['offset'] = v.map_year - v.year
    idx = np.arange(len(v))
    yi = (v.year - 2000).to_numpy()
    v['share_same_year'] = np.where(loss > 0, h[idx, yi] / np.maximum(loss, 1), np.nan)
    v['share_same_or_next'] = np.where(loss > 0, (h[idx, yi] + h[idx, np.minimum(yi + 1, 24)]) / np.maximum(loss, 1), np.nan)
    rng = np.random.default_rng(p['seed'])
    out = {'sampled': int(len(d)), 'read': int(len(v)), 'territories': int(v.TERRITOIRE.nunique()), 'found': rate(v, 'found', p, rng)}
    f = v[v.found].copy()
    f['same'] = f.offset == 0
    f['same_or_next'] = f.offset.isin([0, 1])
    f['within_one'] = f.offset.abs() <= 1
    f['within_two'] = f.offset.abs() <= 2
    out['same_year'] = rate(f, 'same', p, rng)
    out['same_or_next_year'] = rate(f, 'same_or_next', p, rng)
    out['within_one_year'] = rate(f, 'within_one', p, rng, False)
    out['within_two_years'] = rate(f, 'within_two', p, rng, False)
    out['offset_counts'] = {str(int(k)): int(n) for k, n in f.offset.clip(-4, 4).value_counts().sort_index().items()}
    out['offset_mean'] = round(float(f.offset.mean()), 3)
    out['mean_share_of_loss_cells_in_recorded_year'] = round(float(f.share_same_year.mean()), 4)
    out['mean_share_of_loss_cells_in_recorded_or_next_year'] = round(float(f.share_same_or_next.mean()), 4)
    out['by_recorded_year'] = {str(k): {'n': int(len(g)), 'found': round(float(g.found.mean()), 4), 'same': round(float((g.offset[g.found] == 0).mean()), 4),
                                        'same_or_next': round(float(g.offset[g.found].isin([0, 1]).mean()), 4), 'offset_mean': round(float(g.offset[g.found].mean()), 2)} for k, g in v.groupby('year')}
    out['by_code'] = {k: {'n': int(len(g)), 'same': round(float(g.same.mean()), 4), 'same_or_next': round(float(g.same_or_next.mean()), 4)} for k, g in f.groupby('ORIGINE')}
    out['by_ha'] = {str(k): {'n': int(len(g)), 'same': round(float(g.same.mean()), 4), 'same_or_next': round(float(g.same_or_next.mean()), 4)} for k, g in f.groupby(pd.cut(f.SUPERFICIE, [0, 5, 20, 1e9]))}
    Path(out_json).write_text(json.dumps(out, indent=1))
    for k, x in out.items():
        print(k, x)


if __name__ == '__main__':
    main(*sys.argv[1:4])
