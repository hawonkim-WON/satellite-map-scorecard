"""Does the map show built-up where the government base map has a building?

Usage: python summarise_bld.py <params.json> <scored.csv> <frame_counts.json> <dev|test> <out_json>
Captured: more than `captured_share` of the cells the building touches are built-up on the map.
Headline 1: outlined buildings, all sizes, each size class weighted by its number of buildings in the frame.
Headline 2: symbol buildings (small buildings drawn as a standard square).
Intervals: blocks are redrawn `resamples` times with a fixed seed.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

NAMES = {10: 'tree cover', 20: 'shrubland', 30: 'grassland', 40: 'cropland', 50: 'built-up', 60: 'bare', 70: 'snow', 80: 'water', 90: 'wetland', 95: 'mangrove', 100: 'moss'}


def weighted(v, col, w):
    num = sum(w[k] * g[col].mean() for k, g in v.groupby('stratum'))
    return num / sum(w[k] for k in v.stratum.unique())


def boot(v, col, w, p, rng):
    blocks = [g for _, g in v.groupby('block')]
    vals = []
    for _ in range(p['resamples']):
        s = pd.concat([blocks[i] for i in rng.integers(0, len(blocks), len(blocks))])
        vals.append(weighted(s, col, w))
    return [round(float(x), 4) for x in np.percentile(vals, [2.5, 97.5])]


def main(params_path, csv_path, counts_path, split, out_json):
    p = json.loads(Path(params_path).read_text())
    w = json.loads(Path(counts_path).read_text())[split]
    d = pd.read_csv(csv_path)
    v = d[d.cells > 0].copy()
    b = f"c{p['built_class']}"
    v['captured'] = v[b] > p['captured_share']
    v['majority'] = v[b] > 0.5
    rng = np.random.default_rng(p['seed'])
    out = {'sampled': int(len(d)), 'read': int(len(v)), 'blocks': int(v.block.nunique()), 'frame': w}
    o = v[v.stratum != 'symbol']
    out['outlined_buildings'] = {'captured': round(float(weighted(o, 'captured', w)), 4), 'ci': boot(o, 'captured', w, p, rng),
                                 'majority_built': round(float(weighted(o, 'majority', w)), 4), 'mean_built_share': round(float(weighted(o, b, w)), 4)}
    s = v[v.stratum == 'symbol']
    out['symbol_buildings'] = {'captured': round(float(s.captured.mean()), 4), 'ci': boot(s, 'captured', w, p, rng), 'n': int(len(s)),
                               'majority_built': round(float(s.majority.mean()), 4), 'mean_built_share': round(float(s[b].mean()), 4)}
    out['by_stratum'] = {k: {'n': int(len(g)), 'captured': round(float(g.captured.mean()), 4), 'majority_built': round(float(g.majority.mean()), 4),
                             'mean_built_share': round(float(g[b].mean()), 4), 'mean_cells': round(float(g.cells.mean()), 1),
                             'ring_built': round(float(g.ring_built.mean()), 4),
                             'top_class_when_missed': {NAMES[int(c)]: int(n) for c, n in g[~g.captured].top.value_counts().items()}} for k, g in v.groupby('stratum')}
    out['by_type'] = {k: {'n': int(len(g)), 'captured': round(float(g.captured.mean()), 4)} for k, g in v.groupby('FEATURE_TYPE') if len(g) >= 40}
    v['ring_class'] = pd.cut(v.ring_built.fillna(0), [-1, 0.01, 0.1, 0.3, 1.0], labels=['ring under 1% built', '1-10%', '10-30%', 'over 30%'])
    out['by_surroundings'] = {f'{sym} / {k}': {'n': int(len(g)), 'captured': round(float(g.captured.mean()), 4)}
                              for (sym, k), g in v.groupby([np.where(v.stratum == 'symbol', 'symbol', 'outline'), 'ring_class'], observed=True)}
    Path(out_json).write_text(json.dumps(out, indent=1))
    for k, x in out.items():
        print(k, x)


if __name__ == '__main__':
    main(*sys.argv[1:6])
