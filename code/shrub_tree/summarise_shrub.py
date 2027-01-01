"""Share of points each map calls tree, by class of the air-photo inventory. Usage: python summarise_shrub.py <params.json> <sampled.csv> <out.json>"""
import json
import sys

import numpy as np
import pandas as pd

p = json.load(open(sys.argv[1])); d = pd.read_csv(sys.argv[2]); H = p['tree_height_m']
d['grp'] = d.cls.map({'ST': 'tall_shrub', 'SL': 'low_shrub', 'TC': 'tree', 'TB': 'tree', 'TM': 'tree'})
d['grp5'] = np.where((d.grp == 'tree') & (d.proj_height_1 >= H), 'tree_ge5m', '')
M = {'glad_ge5m': (d.glad_m >= H).where(d.glad_m >= 0), 'hansen_tc2000_ge30': (d.tc2000 >= p['treecover_pct']).where(d.tc2000.notna()),
     'worldcover_tree': (d.wc == 10).where(d.wc > 0), 'worldcover_shrub': (d.wc == 20).where(d.wc > 0), 'meta_p95_ge5m': (d.meta_p95 >= H).where(d.meta_p95.notna())}
M['glad_and_hansen'] = (M['glad_ge5m'].astype(float) * M['hansen_tc2000_ge30'].astype(float))
for k, v in M.items():
    d[k] = v.astype(float)
rng = np.random.default_rng(p['seed'])


def stat(s, k):
    s = s[s[k].notna()]
    if not len(s):
        return None
    a = s.groupby('tile')[k].agg(['sum', 'count']).to_numpy(float); i = rng.integers(0, len(a), (p['resamples'], len(a)))
    b = a[i].sum(1); b = b[:, 0] / b[:, 1]
    return {'n': len(s), 'tiles': len(a), 'share': round(float(s[k].mean()), 4), 'ci95': [round(float(x), 4) for x in np.percentile(b, [2.5, 97.5])]}


G = {'tall_shrub': d[d.grp == 'tall_shrub'], 'low_shrub': d[d.grp == 'low_shrub'], 'tree': d[d.grp == 'tree'], 'tree_ge5m': d[d.grp5 == 'tree_ge5m']}
ts = G['tall_shrub']
for z, v in ts.groupby('bclcs_level_5'):
    G[f'tall_shrub_density_{z}'] = v
for n, a, b in (('2010_14', 2010, 2014), ('2015_20', 2015, 2020)):
    G[f'tall_shrub_ref_{n}'] = ts[ts.reference_year.between(a, b)]
G['tall_shrub_no_recorded_tree_cover'] = ts[ts.crown_closure.isna() | (ts.crown_closure == 0)]
G['tall_shrub_no_loss_in_map'] = ts[ts.lossyear == 0]
G['tall_shrub_height_le4m'] = ts[ts.shrub_height <= 4]
for z, v in ts.groupby('bec_zone_code'):
    if len(v) >= 50:
        G[f'tall_shrub_zone_{z}'] = v
out = {'points': {k: len(v) for k, v in G.items()}, 'shares': {k: {m: stat(v, m) for m in M} for k, v in G.items()},
       'balanced_accuracy_tree_ge5m_vs_tall_shrub': {m: round(float((G['tree_ge5m'][m].mean() + 1 - ts[m].mean()) / 2), 3) for m in M if m != 'worldcover_shrub'},
       'median_height_m': {k: {m: round(float(G[k][m][G[k][m] >= 0].median()), 2) for m in ('glad_m', 'meta_p95')} for k in ('tall_shrub', 'low_shrub', 'tree', 'tree_ge5m')},
       'worldcover_classes_tall_shrub': ts.wc.value_counts(normalize=True).round(3).to_dict()}
json.dump(out, open(sys.argv[3], 'w'), indent=1)
print(out['points'])
for k, v in out['shares'].items():
    print(k.ljust(36), {m: (x['share'], x['ci95']) if k in ('tall_shrub', 'tree_ge5m') else x['share'] for m, x in v.items() if x})
print(out['balanced_accuracy_tree_ge5m_vs_tall_shrub']); print(out['median_height_m'], out['worldcover_classes_tall_shrub'])
