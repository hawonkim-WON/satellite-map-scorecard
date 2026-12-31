"""Quebec permanent sample plots measured twice: change of basal area between the last two measurements.

Usage: python prep_growth.py <params.json> <PEP.gpkg> <out_dir>
Kept: plots whose last two measurements (without an abandonment or relocation status) span at least `min_overlap_years`
years inside the map period `map_years`. Basal area = sum of st_ha (m2/ha) over live trees (`live_states`, DBH over 9 cm, 400 m2 plot);
a measurement without any live tree counts as 0.
g_rate = (basal area 2 - basal area 1) / (year 2 - year 1), m2/ha per year.
Map years: ya = max(year 1, first map year), yb = min(year 2, last map year).
Blocks = first `block_chars` characters of the map-sheet code; `dev_block_share` of the blocks go to development (fixed seed).
"""
import json
import sqlite3
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def main(params_path, gpkg, out_dir):
    p = json.loads(Path(params_path).read_text())
    out = Path(out_dir)
    c = sqlite3.connect(gpkg)
    m = pd.read_sql("select id_pe, id_pe_mes, substr(date_sond,1,4) y, statut_mes from placette_mes", c)
    m['y'] = pd.to_numeric(m.y, errors='coerce')
    cnt = {'measurements': len(m)}
    m = m[m.y.notna() & m.statut_mes.isna()].sort_values(['id_pe', 'y'])
    m['y1'] = m.groupby('id_pe').y.shift(1)
    m['mes1'] = m.groupby('id_pe').id_pe_mes.shift(1)
    d = m.groupby('id_pe').tail(1)
    d = d[d.y1.notna()].rename(columns={'y': 'y2', 'id_pe_mes': 'mes2'})
    cnt['plots_measured_twice'] = len(d)
    y0, y9 = p['map_years']
    d['ya'], d['yb'] = np.maximum(d.y1, y0).astype(int), np.minimum(d.y2, y9).astype(int)
    d = d[(d.yb - d.ya) >= p['min_overlap_years']].copy()
    cnt['overlap_with_map_period'] = len(d)
    states = ','.join(f"'{s}'" for s in p['live_states'])
    t = pd.read_sql(f"select id_pe_mes, sum(st_ha) ba, sum(tige_ha) stems from dendro_arbres where etat in ({states}) group by id_pe_mes", c)
    any_tree = set(pd.read_sql("select distinct id_pe_mes from dendro_arbres", c).id_pe_mes)
    for k in ('1', '2'):
        d = d.merge(t.rename(columns={'id_pe_mes': 'mes' + k, 'ba': 'ba' + k, 'stems': 'stems' + k}), on='mes' + k, how='left')
        d['ba' + k] = d['ba' + k].fillna(0.0)
    d['tree_rows_both'] = d.mes1.isin(any_tree) & d.mes2.isin(any_tree)
    pl = pd.read_sql("select id_pe, feuillet, latitude lat, longitude lon, in_gps from placette", c)
    o = pd.read_sql("select id_pe_mes mes2, origine, an_origine, perturb, an_perturb, type_couv, cl_age from pee_ori_sond", c).drop_duplicates('mes2')
    d = d.merge(pl, on='id_pe').merge(o, on='mes2', how='left')
    d = d[d.lat.notna() & d.lon.notna() & d.feuillet.notna()]
    cnt['with_position'] = len(d)
    d['g_rate'] = ((d.ba2 - d.ba1) / (d.y2 - d.y1)).round(4)
    d['block'] = d.feuillet.str[:p['block_chars']]
    blocks = sorted(d.block.unique())
    dev = set(np.random.default_rng(p['block_seed']).choice(blocks, max(1, round(len(blocks) * p['dev_block_share'])), replace=False))
    d['split'] = np.where(d.block.isin(dev), 'dev', 'test')
    cols = ['id_pe', 'split', 'block', 'lat', 'lon', 'in_gps', 'y1', 'y2', 'ya', 'yb', 'ba1', 'ba2', 'g_rate', 'tree_rows_both',
            'origine', 'an_origine', 'perturb', 'an_perturb', 'type_couv', 'cl_age']
    for s in ('dev', 'test'):
        v = d[d.split == s][cols].sort_values('id_pe')
        cnt[s] = {'plots': len(v), 'blocks': int(v.block.nunique()), 'grew': int((v.g_rate >= p['grew']).sum()), 'lost': int((v.g_rate <= p['lost']).sum())}
        v.to_csv(out / f'{s}_plots.csv', index=False)
    (out / 'frame_counts.json').write_text(json.dumps(cnt, indent=1))
    print(json.dumps(cnt))


if __name__ == '__main__':
    main(*sys.argv[1:4])
