"""Does the change of a biomass map follow the change measured on the ground?

Usage: python summarise_growth.py <params.json> <sampled.csv> <out_json>
Ground: g_rate, change of live basal area per year (m2/ha/yr). grew: g_rate >= `grew`; lost: g_rate <= `lost`; else steady.
Map: m_rate = (agb_b - agb_a) / (yb - ya), Mg/ha per year, from the cell of the plot centre (m3_rate: 3 x 3 cells).
Headline: Spearman rank correlation between g_rate and m_rate over all plots read in both years.
Also: per ground class the mean map rate and the share of plots where the map rises; the same for the 3 x 3 mean.
Intervals: blocks are redrawn `resamples` times with a fixed seed.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def main(params_path, csv_path, out_json):
    p = json.loads(Path(params_path).read_text())
    d = pd.read_csv(csv_path, dtype={'id_pe': str, 'block': str})
    out = {'plots': int(len(d))}
    d = d[d.agb_a.notna() & d.agb_b.notna()].copy()
    out['read_in_both_years'] = int(len(d))
    span = d.yb - d.ya
    d['m_rate'] = (d.agb_b - d.agb_a) / span
    d['m3_rate'] = (d.agb3_b - d.agb3_a) / span
    d['cls'] = np.where(d.g_rate >= p['grew'], 'grew', np.where(d.g_rate <= p['lost'], 'lost', 'steady'))
    rng = np.random.default_rng(p['seed'])
    groups = [g for _, g in d.groupby('block')]

    def boot(fn):
        vals = []
        for _ in range(p['resamples']):
            s = pd.concat([groups[i] for i in rng.integers(0, len(groups), len(groups))])
            vals.append(fn(s))
        return [round(float(x), 3) for x in np.nanpercentile(vals, [2.5, 97.5])]

    def rho(s, col='m_rate'):
        return s.g_rate.rank().corr(s[col].rank())

    out['spearman'] = round(float(rho(d)), 3)
    out['spearman_ci'] = boot(rho)
    out['spearman_3x3'] = round(float(rho(d, 'm3_rate')), 3)
    out['pearson'] = round(float(d.g_rate.corr(d.m_rate)), 3)
    out['map_rate_all'] = {'mean': round(float(d.m_rate.mean()), 2), 'rises': round(float((d.m_rate > 0).mean()), 4)}
    out['ground_rate_all'] = {'mean': round(float(d.g_rate.mean()), 3), 'rises': round(float((d.g_rate > 0).mean()), 4)}
    out['by_ground_class'] = {}
    for k in ('grew', 'steady', 'lost'):
        v = d[d.cls == k]
        out['by_ground_class'][k] = {'n': int(len(v)), 'ground_rate': round(float(v.g_rate.mean()), 3), 'ba1': round(float(v.ba1.mean()), 1),
                                     'map_start': round(float(v.agb_a.mean()), 1), 'map_rate': round(float(v.m_rate.mean()), 2),
                                     'map_rises': round(float((v.m_rate > 0).mean()), 4), 'map3_rate': round(float(v.m3_rate.mean()), 2),
                                     'map3_rises': round(float((v.m3_rate > 0).mean()), 4)}
    a, b = d[d.cls == 'grew'], d[d.cls == 'lost']
    out['grew_minus_lost_map_rate'] = round(float(a.m_rate.mean() - b.m_rate.mean()), 2)
    out['grew_minus_lost_ci'] = boot(lambda s: s[s.g_rate >= p['grew']].m_rate.mean() - s[s.g_rate <= p['lost']].m_rate.mean())
    big = d[d.g_rate <= -1.0]
    out['lost_over_1_per_year'] = {'n': int(len(big)), 'map_rate': round(float(big.m_rate.mean()), 2), 'map_falls': round(float((big.m_rate < 0).mean()), 4)} if len(big) else None
    Path(out_json).write_text(json.dumps(out, indent=1))
    for k, v in out.items():
        print(k, v)


if __name__ == '__main__':
    main(*sys.argv[1:4])
