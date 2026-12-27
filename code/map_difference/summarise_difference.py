"""Does subtracting two yearly land cover maps show a clearcut made between them?

Usage: python summarise_difference.py <params.json> <sampled_2020.csv> <sampled_2021.csv> <out_json>
Inputs: the same clearcuts read in WorldCover 2020 (this row) and WorldCover 2021 (row 22), row for row.
Per clearcut: tree share in each map and the drop = share 2020 - share 2021.
"Shown as a cut": drop >= `drop`. "Shown as regrowth": drop <= -`drop`.
Headline: share shown as a cut, for each group of recorded cut years. Clearcuts recorded in 2022 were made after both maps: false alarms.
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


def main(params_path, csv20, csv21, out_json):
    p = json.loads(Path(params_path).read_text())
    a = pd.read_csv(csv20, dtype={'TERRITOIRE': str})
    b = pd.read_csv(csv21, dtype={'TERRITOIRE': str})
    assert len(a) == len(b) and (a.GEOC_IFM.astype(str) == b.GEOC_IFM.astype(str)).all() and (a.year == b.year).all()
    t = f"c{p['tree_class']}"
    v = a[['GEOC_IFM', 'year', 'TERRITOIRE', 'cells']].copy()
    v['tree20'], v['tree21'] = a[t], b[t]
    v['top20'], v['top21'] = a.top, b.top
    v = v[(a.cells > 0) & (b.cells > 0)]
    v['drop'] = v.tree20 - v.tree21
    v['cut'] = (v['drop'] >= p['drop']).astype(float)
    v['regrowth'] = (v['drop'] <= -p['drop']).astype(float)
    v['class_changed'] = (v.top20 != v.top21).astype(float)
    rng = np.random.default_rng(p['seed'])
    out = {'sampled': int(len(a)), 'read_in_both': int(len(v)), 'by_group': {}}
    for name, (lo, hi) in p['groups'].items():
        g = v[v.year.between(lo, hi)]
        out['by_group'][name] = {'shown_as_cut': boot(g, 'cut', p, rng), 'shown_as_regrowth': boot(g, 'regrowth', p, rng),
                                 'tree_share_2020': round(float(g.tree20.mean()), 4), 'tree_share_2021': round(float(g.tree21.mean()), 4),
                                 'most_frequent_class_changed': round(float(g.class_changed.mean()), 4),
                                 'tree_to_other': int(((g.top20 == 10) & (g.top21 != 10)).sum()), 'other_to_tree': int(((g.top20 != 10) & (g.top21 == 10)).sum())}
    out['by_year'] = {str(int(y)): {'n': int(len(g)), 'tree20': round(float(g.tree20.mean()), 3), 'tree21': round(float(g.tree21.mean()), 3),
                                    'cut': round(float(g.cut.mean()), 3), 'regrowth': round(float(g.regrowth.mean()), 3)} for y, g in v.groupby('year')}
    Path(out_json).write_text(json.dumps(out, indent=1))
    for k, x in out.items():
        print(k, x)


if __name__ == '__main__':
    main(*sys.argv[1:5])
