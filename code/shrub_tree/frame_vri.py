"""Random 20 km tiles over British Columbia; VRI polygons of shrub and tree classes in them; one random point per polygon.

Usage: python frame_vri.py <params.json> <raw_dir> <out_dir>   (raw_dir caches one json per tile, kept out of git)
"""
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import requests
from shapely.geometry import Point, shape

L = 'WHSE_FOREST_VEGETATION.VEG_COMP_LYR_R1_POLY'
URL = f'https://openmaps.gov.bc.ca/geo/pub/{L}/ows'
COLS = ['FEATURE_ID', 'BCLCS_LEVEL_4', 'BCLCS_LEVEL_5', 'REFERENCE_YEAR', 'POLYGON_AREA', 'INVENTORY_STANDARD_CD', 'LAND_COVER_CLASS_CD_1',
        'EST_COVERAGE_PCT_1', 'SHRUB_HEIGHT', 'SHRUB_CROWN_CLOSURE', 'CROWN_CLOSURE', 'PROJ_HEIGHT_1', 'BEC_ZONE_CODE',
        'EARLIEST_NONLOGGING_DIST_TYPE', 'LINE_7B_DISTURBANCE_HISTORY']


def fetch(a):
    p, raw, tid, x, y = a
    f = raw / f'{tid}.json'
    if f.exists():
        return tid, 'cached'
    s = p['tile_m']; cl = ','.join(f"'{c}'" for c in p['classes'])
    q = (f"BBOX(GEOMETRY,{x},{y},{x + s},{y + s}) AND BCLCS_LEVEL_4 IN ({cl}) AND BCLCS_LEVEL_3='U' AND POLYGON_AREA>={p['min_area_ha']} "
         f"AND REFERENCE_YEAR>={p['ref_years'][0]} AND REFERENCE_YEAR<={p['ref_years'][1]} AND HARVEST_DATE IS NULL AND OPENING_IND='N' "
         f"AND INVENTORY_STANDARD_CD='V' AND EST_COVERAGE_PCT_1>={p['min_cover_pct']}")
    d = dict(service='WFS', version='2.0.0', request='GetFeature', typeName='pub:' + L, outputFormat='json',
             propertyName=','.join(COLS + ['GEOMETRY']), CQL_FILTER=q)
    for k in range(4):
        try:
            r = requests.get(URL, params=d, timeout=120); j = r.json()
            assert j['numberReturned'] == j['numberMatched']
            f.write_text(json.dumps(j)); return tid, j['numberReturned']
        except Exception as e:
            err = repr(e)[:120]; time.sleep(3 * (k + 1))
    return tid, 'FAIL ' + err


def main(params, raw, out):
    p = json.load(open(params)); raw = Path(raw); out = Path(out); raw.mkdir(exist_ok=True); s = p['tile_m']
    grid = [(x, y) for x in range(p['x_range'][0], p['x_range'][1], s) for y in range(p['y_range'][0], p['y_range'][1], s)]
    idx = np.random.default_rng(p['tile_seed']).choice(len(grid), p['n_tiles'], replace=False)
    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(fetch, [(p, raw, int(i), *grid[i]) for i in idx]))
    bad = [r for r in res if str(r[1]).startswith('FAIL')]
    print('tiles', len(res), 'failed', len(bad), bad[:3], flush=True)
    assert not bad
    u = np.sort(idx); dev = set(np.random.default_rng(p['split_seed']).permutation(u)[:int(round(len(u) * p['dev_share']))].tolist())
    rng = np.random.default_rng(p['point_seed']); rows = []; cnt = {}
    for i in u:
        x0, y0 = grid[i]; fs = json.load(open(raw / f'{i}.json'))['features']
        by = {c: [] for c in p['classes']}
        for f in sorted(fs, key=lambda f: f['properties']['FEATURE_ID']):
            q = f['properties']
            if q['LAND_COVER_CLASS_CD_1'] != q['BCLCS_LEVEL_4'] or q['EARLIEST_NONLOGGING_DIST_TYPE'] or q['LINE_7B_DISTURBANCE_HISTORY']:
                continue
            g = shape(f['geometry'])
            c = g.representative_point()
            if x0 <= c.x < x0 + s and y0 <= c.y < y0 + s:
                by[q['BCLCS_LEVEL_4']].append((q, g))
        for c, v in by.items():
            cnt[c] = cnt.get(c, 0) + len(v)
            for j in sorted(rng.permutation(len(v))[:p['max_per_class_per_tile']]):
                q, g = v[j]; h = g.buffer(0).buffer(-p['inner_m'])
                if h.is_empty:
                    continue
                a, b, cc, d = h.bounds; pt = None
                for _ in range(2000):
                    t = Point(rng.uniform(a, cc), rng.uniform(b, d))
                    if h.contains(t):
                        pt = t; break
                if pt is not None:
                    rows.append({'tile': int(i), 'split': 'dev' if i in dev else 'test', **{k.lower(): q.get(k) for k in COLS}, 'geometry': pt})
    g = gpd.GeoDataFrame(rows, crs=3005).to_crs(4326)
    g['lon'] = g.geometry.x.round(6); g['lat'] = g.geometry.y.round(6)
    t = pd.DataFrame(g.drop(columns='geometry')).rename(columns={'bclcs_level_4': 'cls'}); t.insert(0, 'plot_id', t.feature_id.astype(str))
    for k in ('dev', 'test'):
        t[t.split == k].to_csv(out / f'{k}_plots.csv', index=False)
    info = {'tiles_drawn': len(u), 'tiles_dev': len(dev), 'eligible_polygons': cnt,
            'points': {k: t[t.split == k].cls.value_counts().to_dict() for k in ('dev', 'test')},
            'tiles_with_points': t.groupby('split').tile.nunique().to_dict()}
    json.dump(info, open(out / 'frame_counts.json', 'w'), indent=1); print(json.dumps(info))


if __name__ == '__main__':
    main(*sys.argv[1:])
