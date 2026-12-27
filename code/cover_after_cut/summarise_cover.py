"""Tree cover fraction on the 100 m map by years since the clearcut.

Usage: python summarise_cover.py <params.json> <sampled.csv> <out_json>
Years since the cut = map year - recorded year. Clearcuts recorded after the map year are the reference (not yet cut when mapped).
Headline: mean tree cover fraction of the outlines in each band of years. Also the share of outlines at or above `threshold` percent.
Intervals: management territories are redrawn `resamples` times with a fixed seed.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def boot(v, col, p, rng):
    r = {'n': int(len(v)), 'mean': round(float(v[col].mean()), 4)}
    if v.TERRITOIRE.nunique() > 1:
        parts = [g[col].to_numpy() for _, g in v.groupby('TERRITOIRE')]
        vals = [np.concatenate([parts[i] for i in rng.integers(0, len(parts), len(parts))]).mean() for _ in range(p['resamples'])]
        r['ci'] = [round(float(x), 4) for x in np.percentile(vals, [2.5, 97.5])]
    return r


def main(params_path, csv_path, out_json):
    p = json.loads(Path(params_path).read_text())
    d = pd.read_csv(csv_path, dtype={'TERRITOIRE': str})
    v = d[d.cells > 0].copy()
    v['age'] = p['map_year'] - v.year
    v['above'] = (v.cover_mean >= p['threshold']).astype(float)
    rng = np.random.default_rng(p['seed'])
    out = {'sampled': int(len(d)), 'read': int(len(v)), 'by_point_only': int((v.how == 'point').sum()), 'territories': int(v.TERRITOIRE.nunique()), 'by_band': {}}
    for name, (lo, hi) in p['age_bands'].items():
        g = v[v.age.between(lo, hi)]
        out['by_band'][name] = {'cover': boot(g, 'cover_mean', p, rng), f"at_or_above_{p['threshold']}": boot(g, 'above', p, rng),
                                'quartiles': [round(float(x), 1) for x in g.cover_mean.quantile([.25, .5, .75])]}
    out['by_year_since_cut'] = {str(int(a)): {'n': int(len(g)), 'cover': round(float(g.cover_mean.mean()), 1), 'above': round(float(g.above.mean()), 3)} for a, g in v.groupby('age')}
    Path(out_json).write_text(json.dumps(out, indent=1))
    for k, x in out.items():
        print(k, x)


if __name__ == '__main__':
    main(*sys.argv[1:4])
