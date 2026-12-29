"""Sample British Columbia clearcut openings with short dated work for each year of cutting, and download their outlines.

Usage: python frame_bc_years.py <params.json> <attribute_dir> <row25_dev_scored.csv> <row25_test_sample.csv> <out_dir>
Attribute pages: written by `../row25_loss_month_bc/src/fetch_openings.py` for the years 2002-2023.
Kept (as in row 25): one disturbance only, logging, clearcut or clearcut with reserves, disturbance start and end in the same
calendar year and no more than `max_span_days` apart, outline of `min_ha` or more; here the year of the work is within `years`.
Split: the development and test districts of row 25 (read from its tables); a district in neither is dropped.
Sample: up to `per_year` openings for each calendar year of the work (fixed seed).
"""
import glob
import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import requests


def outlines(layer, ids):
    url = f'https://openmaps.gov.bc.ca/geo/pub/{layer}/ows'
    parts = []
    for i in range(0, len(ids), 100):
        q = {'service': 'WFS', 'version': '2.0.0', 'request': 'GetFeature', 'typeName': f'pub:{layer}', 'outputFormat': 'json', 'srsName': 'EPSG:4326',
             'propertyName': 'OPENING_ID,GEOMETRY', 'CQL_FILTER': 'OPENING_ID IN (%s)' % ','.join(str(x) for x in ids[i:i + 100])}
        r = requests.get(url, params=q, timeout=300)
        r.raise_for_status()
        parts.append(gpd.GeoDataFrame.from_features(r.json()['features'], crs=4326)[['OPENING_ID', 'geometry']])
    return pd.concat(parts)


def main(params_path, attr_dir, dev_csv, test_csv, out_dir):
    p = json.loads(Path(params_path).read_text())
    out = Path(out_dir)
    split = {'dev': set(pd.read_csv(dev_csv, dtype={'TERRITOIRE': str}).TERRITOIRE), 'test': set(pd.read_csv(test_csv, dtype={'TERRITOIRE': str}).TERRITOIRE)}
    d = pd.concat(pd.read_csv(f, low_memory=False) for f in sorted(glob.glob(f'{attr_dir}/a_*.csv'))).drop_duplicates('OPENING_ID')
    c = {'logged_openings': len(d)}
    d = d[(d.DENUDATION_COUNT == 1) & d.DENUDATION_1_SILV_SYSTEM_CODE.isin(p['silv_systems'])]
    d['d0'], d['d1'] = pd.to_datetime(d.DISTURBANCE_START_DATE, errors='coerce'), pd.to_datetime(d.DISTURBANCE_END_DATE, errors='coerce')
    span = (d.d1 - d.d0).dt.days
    d = d[(span >= 0) & (span <= p['max_span_days']) & (d.d0.dt.year == d.d1.dt.year) & d.d0.dt.year.between(*p['years']) & (d.FEATURE_AREA_SQM >= p['min_ha'] * 1e4)].copy()
    c['kept'] = len(d)
    d['ha'] = d.FEATURE_AREA_SQM / 1e4
    d['year'] = d.d0.dt.year
    d['month'] = (d.d0 + (d.d1 - d.d0) / 2).dt.month
    d['TERRITOIRE'] = d.DISTRICT_CODE.astype(str)
    d['ORIGINE'] = d.DENUDATION_1_SILV_SYSTEM_CODE
    rng = np.random.default_rng(p['sample_seed'])
    cols = ['OPENING_ID', 'TERRITOIRE', 'ORIGINE', 'ha', 'DISTURBANCE_START_DATE', 'DISTURBANCE_END_DATE', 'year', 'month']
    for s in ('dev', 'test'):
        v = d[d.TERRITOIRE.isin(split[s])].sort_values('OPENING_ID')
        c[s] = {'frame': len(v), 'districts': int(v.TERRITOIRE.nunique()), 'frame_by_year': {str(int(y)): int(n) for y, n in v.groupby('year').size().items()}}
        pick = pd.concat(g.iloc[np.sort(rng.choice(len(g), min(len(g), p['per_year'][s]), replace=False))] for _, g in v.groupby('year'))[cols]
        geo = outlines(p['layer'], pick.OPENING_ID.tolist()).dissolve('OPENING_ID').reset_index()
        g = gpd.GeoDataFrame(pick.merge(geo, on='OPENING_ID', how='inner'), geometry='geometry', crs=4326)
        c[s]['sampled'], c[s]['with_outline'] = len(pick), len(g)
        g.to_file(out / f'{s}_cuts.gpkg', driver='GPKG')
    (out / 'frame_counts.json').write_text(json.dumps(c, indent=1))
    print(json.dumps(c))


if __name__ == '__main__':
    main(*sys.argv[1:6])
