"""For clearcuts made shortly before the map year: what the map calls them, by half-year of the cut.

Usage: python summarise_halfyear.py <params.json> <sampled.csv> <out_json>
Input: the table of `../row22_regrowth/src/sample_cuts_wc.py` for openings that carry a `year` and the `month` of the middle day of the work.
Half-year: H1 = January-June, H2 = July-December. The map is of 2021; cuts of 2021H2 mostly fall after the summer images.
Per half-year: share whose most frequent class is tree cover, mean share of tree cells. Intervals: districts redrawn, fixed seed.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def main(params_path, csv_path, out_json):
    p = json.loads(Path(params_path).read_text())
    d = pd.read_csv(csv_path, dtype={'TERRITOIRE': str})
    v = d[d.cells > 0].copy()
    v['half'] = v.year.astype(str) + np.where(v.month <= 6, 'H1', 'H2')
    v['tree'] = (v.top == p['tree_class']).astype(float)
    rng = np.random.default_rng(p['seed'])
    out = {}
    for h in p['half_years']:
        g = v[v.half == h]
        parts = [x.tree.to_numpy() for _, x in g.groupby('TERRITOIRE')]
        vals = [np.concatenate([parts[i] for i in rng.integers(0, len(parts), len(parts))]).mean() for _ in range(p['resamples'])]
        out[h] = {'n': int(len(g)), 'tree': round(float(g.tree.mean()), 4), 'ci': [round(float(x), 4) for x in np.percentile(vals, [2.5, 97.5])],
                  'mean_tree_share': round(float(g[f"c{p['tree_class']}"].mean()), 4)}
    Path(out_json).write_text(json.dumps(out, indent=1))
    print(out)


if __name__ == '__main__':
    main(*sys.argv[1:4])
