"""A forest age map against tree ages measured on the ground.

Usage: python summarise_age_ground.py <params.json> <sampled.csv> <out_json>
Ground: age_2024 = age of the leading species at the last measurement, carried to `map_year`.
Old on the ground: age_2024 >= `old_ground`. The map's series starts in 1985, so such a stand should have the map's top ages (>= `old_age`).
Map age of a plot: most frequent age in the window (`mode`); the centre cell is reported beside it.
Headline: among plots old on the ground, the share the map gives an age >= `old_age`; the rest is "younger" (the map saw a change) or "no age".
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
    rng = np.random.default_rng(p['seed'])
    d['m_old'] = d['mode'] >= p['old_age']
    d['m_none'] = d.aged == 0
    d['m_young'] = ~d.m_old & ~d.m_none
    d['c_old'] = d.centre >= p['old_age']
    d['c_none'] = d.centre.isna()

    def block(v, ci=True):
        r = {'n': int(len(v)), 'blocks': int(v.block.nunique()), 'map_old': round(float(v.m_old.mean()), 4), 'map_younger': round(float(v.m_young.mean()), 4),
             'map_no_age': round(float(v.m_none.mean()), 4), 'centre_old': round(float(v.c_old.mean()), 4), 'centre_no_age': round(float(v.c_none.mean()), 4),
             'all_cells_aged': round(float((v.aged == p['window_cells'] ** 2).mean()), 4)}
        if ci and len(v):
            parts = [g.m_old.to_numpy() for _, g in v.groupby('block')]
            b = [np.concatenate([parts[i] for i in rng.integers(0, len(parts), len(parts))]).mean() for _ in range(p['resamples'])]
            r['map_old_ci'] = [round(float(x), 4) for x in np.percentile(b, [2.5, 97.5])]
        return r

    old = d[d.age_2024 >= p['old_ground']]
    out = {'plots': int(len(d)), 'old_on_ground': block(old)}
    e = p['ground_bands']
    out['by_ground_age'] = {f'{a}-{b}': block(old[(old.age_2024 >= a) & (old.age_2024 < b)]) for a, b in zip(e[:-1], e[1:])}
    out['by_last_measured'] = {str(y): block(g, ci=False) for y, g in old.groupby('year')}
    y = old[old.m_young]
    out['younger_map_ages'] = {'n': int(len(y)), 'median': float(y['mode'].median()) if len(y) else None,
                               'change_after_last_measurement': int(((p['map_year'] - y['mode']) >= y.year).sum())}
    yg = d[d.age_2024 < p['old_ground']]
    out['young_on_ground'] = {'n': int(len(yg)), 'map_old': round(float(yg.m_old.mean()), 4) if len(yg) else None,
                              'within_5_years': round(float(((yg['mode'] - yg.age_2024).abs() <= 5).mean()), 4) if len(yg) else None}
    Path(out_json).write_text(json.dumps(out, indent=1))
    for k, v in out.items():
        print(k, v)


if __name__ == '__main__':
    main(*sys.argv[1:4])
