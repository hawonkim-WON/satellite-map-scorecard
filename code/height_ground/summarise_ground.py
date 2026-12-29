"""Two public tree height maps against heights measured on the ground.

Usage: python summarise_ground.py <params.json> <sampled.csv> <out_json>
Input: the ground plots with the columns added by `../row5_height/src/sample_height.py` (maps mode):
meta_p95 / meta_mean / meta_valid / meta_date (Meta / WRI map in a square of `plot_m` metres) and glclu_m (GLAD 2020 class height at the centre).
Ground height: the measured height of the leading species at the plot's last measurement.
Scored for Meta: square at least `min_valid_share` valid, image year within `max_year_gap` years of the measurement year.
Scored for GLAD: class with a height (or no trees = 0), measurement year within `max_year_gap` years of `glclu_year`.
Headline: mean absolute error in metres. Intervals: blocks are redrawn `resamples` times with a fixed seed.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def score(v, col, p, rng):
    e = (v[col] - v.height_m).to_numpy()
    r = {'n': int(len(v)), 'blocks': int(v.block.nunique()), 'mae': round(float(np.abs(e).mean()), 2), 'bias': round(float(e.mean()), 2),
         'within_5m': round(float((np.abs(e) <= 5).mean()), 4), 'r': round(float(np.corrcoef(v[col], v.height_m)[0, 1]), 3)}
    parts = [np.abs(g[col] - g.height_m).to_numpy() for _, g in v.groupby('block')]
    vals = [np.concatenate([parts[i] for i in rng.integers(0, len(parts), len(parts))]).mean() for _ in range(p['resamples'])]
    r['mae_ci'] = [round(float(x), 2) for x in np.percentile(vals, [2.5, 97.5])]
    return r


def bands(v, col, p):
    out = {}
    for lo, hi in zip(p['height_edges_m'][:-1], p['height_edges_m'][1:]):
        g = v[(v.height_m >= lo) & (v.height_m < hi)]
        if len(g):
            out[f'{lo}-{hi}'] = {'n': int(len(g)), 'mae': round(float(np.abs(g[col] - g.height_m).mean()), 2), 'bias': round(float((g[col] - g.height_m).mean()), 2),
                                 'map_under_3m': round(float((g[col] < 3).mean()), 4)}
    return out


def main(params_path, csv_path, out_json):
    p = json.loads(Path(params_path).read_text())
    d = pd.read_csv(csv_path, dtype={'block': str})
    rng = np.random.default_rng(p['seed'])
    out = {'plots': int(len(d))}
    d['meta_year'] = pd.to_numeric(d.meta_date.astype(str).str[:4], errors='coerce')
    m = d[d.meta_valid >= p['min_valid_share']]
    out['meta_read'] = int(len(m))
    near = m[(m.meta_year - m.year).abs() <= p['max_year_gap']]
    out['meta_p95'] = score(near, 'meta_p95', p, rng)
    out['meta_mean'] = score(near, 'meta_mean', p, rng)
    out['meta_p95_by_ground_height'] = bands(near, 'meta_p95', p)
    out['meta_p95_by_position'] = {k: {'n': int(len(g)), 'mae': round(float(np.abs(g.meta_p95 - g.height_m).mean()), 2)} for k, g in near.groupby('COORDINATE_SOURCE_CODE')}
    far = m[(m.meta_year - m.year).abs() > p['max_year_gap']]
    out['meta_p95_year_gap_over'] = {'n': int(len(far)), 'mae': round(float(np.abs(far.meta_p95 - far.height_m).mean()), 2)} if len(far) else None
    g = d[(d.glclu_m >= 0) & ((d.year - p['glclu_year']).abs() <= p['max_year_gap'])]
    out['glclu'] = score(g, 'glclu_m', p, rng)
    out['glclu_by_ground_height'] = bands(g, 'glclu_m', p)
    Path(out_json).write_text(json.dumps(out, indent=1))
    for k, x in out.items():
        print(k, x)


if __name__ == '__main__':
    main(*sys.argv[1:4])
