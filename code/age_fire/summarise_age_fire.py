"""Does a forest age map give the years since a recorded fire?

Usage: python summarise_age_fire.py <params.json> <sampled.csv> <out_json>
Input: one row per point inside a fire perimeter (OBJECTID, FIRE_YEAR, block, age, src).
Per point: exact (age + fire year in `exact_sums`), near (within `near_sums`), old (age >= `old_age`), before / after (other ages, sum below / above `near_sums`), none (no age).
Per fire: the share of its points in each case. Reported: the mean over fires (every fire counts the same).
Intervals: blocks are redrawn `resamples` times with a fixed seed.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def main(params_path, csv_path, out_json):
    p = json.loads(Path(params_path).read_text())
    d = pd.read_csv(csv_path, dtype={'block': str})
    s = d.age + d.FIRE_YEAR
    has = d.age.notna()
    old = d.age >= p['old_age']
    d['exact'] = s.isin(p['exact_sums'])
    d['near'] = s.between(*p['near_sums'])
    d['old'] = old
    d['before'] = has & ~old & (s < p['near_sums'][0])
    d['after'] = has & ~old & (s > p['near_sums'][1])
    d['none'] = ~has
    cols = ['exact', 'near', 'old', 'before', 'after', 'none']
    f = d.groupby('OBJECTID').agg(FIRE_YEAR=('FIRE_YEAR', 'first'), block=('block', 'first'), SOURCE=('SOURCE', 'first'), ha=('FIRE_SIZE_HECTARES', 'first'),
                                  **{c: (c, 'mean') for c in cols}).reset_index()
    rng = np.random.default_rng(p['seed'])

    def block(v, ci=True):
        r = {'fires': int(len(v)), 'blocks': int(v.block.nunique())}
        for c in cols:
            r[c] = round(float(v[c].mean()), 4)
        r['fires_mostly_exact'] = round(float((v.exact >= 0.5).mean()), 4)
        if ci and len(v):
            parts = [g[['exact', 'near']].to_numpy() for _, g in v.groupby('block')]
            b = np.array([np.concatenate([parts[i] for i in rng.integers(0, len(parts), len(parts))]).mean(0) for _ in range(p['resamples'])])
            r['exact_ci'] = [round(float(x), 4) for x in np.percentile(b[:, 0], [2.5, 97.5])]
        return r

    out = {'points': int(len(d)), 'all': block(f)}
    out['by_group'] = {k: block(f[f.FIRE_YEAR.between(a, b)]) for k, (a, b) in p['groups'].items()}
    out['by_source'] = {str(k): block(g, ci=False) for k, g in f.groupby('SOURCE') if len(g) >= 20}
    out['by_size'] = {k: block(f[(f.ha >= a) & (f.ha < b)], ci=False) for k, (a, b) in {'50-200 ha': (50, 200), '200-1000 ha': (200, 1000), '1000+ ha': (1000, 1e9)}.items()}
    out['by_year'] = {int(y): block(g, ci=False) for y, g in f.groupby('FIRE_YEAR')}
    Path(out_json).write_text(json.dumps(out, indent=1))
    print({k: v for k, v in out['all'].items()})
    for k, v in out['by_group'].items():
        print(k, v)
    for k in ('by_source', 'by_size'):
        print({a: (b['fires'], b['exact'], b['old'], b['none']) for a, b in out[k].items()})


if __name__ == '__main__':
    main(*sys.argv[1:4])
