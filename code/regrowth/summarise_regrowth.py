"""How many years after a clearcut does the land cover map call the place tree cover again?

Usage: python summarise_regrowth.py <params.json> <sampled.csv> <out_json>
Years since the cut = map year - recorded year of the clearcut.
Headline: for each band of years since the cut, the share of clearcuts whose most frequent map class is tree cover.
Clearcuts recorded the year after the map year serve as a check: the map was made before they were cut.
Intervals: management territories are redrawn `resamples` times with a fixed seed.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

NAMES = {10: 'tree cover', 20: 'shrubland', 30: 'grassland', 40: 'cropland', 50: 'built-up', 60: 'bare', 70: 'snow', 80: 'water', 90: 'wetland', 95: 'mangrove', 100: 'moss'}


def rate(v, col, p, rng):
    r = {'n': int(len(v)), 'yes': int(v[col].sum()), 'share': round(float(v[col].mean()), 4) if len(v) else None}
    if len(v) and v.TERRITOIRE.nunique() > 1:
        parts = [g[col].to_numpy() for _, g in v.groupby('TERRITOIRE')]
        vals = [np.concatenate([parts[i] for i in rng.integers(0, len(parts), len(parts))]).mean() for _ in range(p['resamples'])]
        r['ci'] = [round(float(x), 4) for x in np.percentile(vals, [2.5, 97.5])]
    return r


def main(params_path, csv_path, out_json):
    p = json.loads(Path(params_path).read_text())
    d = pd.read_csv(csv_path, dtype={'TERRITOIRE': str})
    v = d[d.cells > 0].copy()
    v['age'] = p['map_year'] - v.year
    t = f"c{p['tree_class']}"
    v['tree'] = v.top == p['tree_class']
    rng = np.random.default_rng(p['seed'])
    out = {'sampled': int(len(d)), 'read': int(len(v)), 'territories': int(v.TERRITOIRE.nunique()), 'by_band': {}}
    for name, (lo, hi) in p['age_bands'].items():
        g = v[v.age.between(lo, hi)]
        o = rate(g, 'tree', p, rng)
        o['mean_tree_share'] = round(float(g[t].mean()), 4)
        o['map_calls'] = {NAMES[int(k)]: int(n) for k, n in g.top.value_counts().items()}
        o['mean_class_shares'] = {NAMES[k]: round(float(g[f'c{k}'].mean()), 3) for k in (10, 20, 30, 90) if f'c{k}' in g}
        out['by_band'][name] = o
    out['by_year_since_cut'] = {str(int(a)): {'n': int(len(g)), 'tree': round(float(g.tree.mean()), 4), 'mean_tree_share': round(float(g[t].mean()), 4)} for a, g in v.groupby('age')}
    old = v[v.age.between(10, 19)]
    out['age_10_19_by_code'] = {k: {'n': int(len(g)), 'tree': round(float(g.tree.mean()), 4)} for k, g in old.groupby('ORIGINE') if len(g) >= 30}
    Path(out_json).write_text(json.dumps(out, indent=1))
    for k, x in out.items():
        print(k, x)


if __name__ == '__main__':
    main(*sys.argv[1:4])
