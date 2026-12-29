"""Choose the clearcut openings with short dated work, split by district, sample by month, and download their outlines.

Usage: python frame_bc.py <params.json> <attribute_dir> <out_dir>
Record: British Columbia RESULTS openings (reported by licensees to the ministry). Attribute pages from `fetch_openings.py`.
Kept: one disturbance only, logging, silvicultural system clearcut or clearcut with reserves, start and end of the disturbance
in the same calendar year (within `years`) and no more than `max_span_days` apart, outline of `min_ha` or more.
Each opening gets the calendar year of the work and the month and quarter of its middle day.
Split: districts are sent to development or test at random (fixed seed). Sample: up to `per_month` openings for each month of the middle day (fixed seed).
Outlines are then downloaded by OPENING_ID and written as <split>_cuts.gpkg with the columns `../row21_loss_month/src/summarise_month.py` reads.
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


def main(params_path, attr_dir, out_dir):
    p = json.loads(Path(params_path).read_text())
    out = Path(out_dir)
    d = pd.concat(pd.read_csv(f, low_memory=False) for f in sorted(glob.glob(f'{attr_dir}/a_*.csv'))).drop_duplicates('OPENING_ID')
    c = {'logged_openings_end_date_in_years': len(d)}
    d = d[(d.DENUDATION_COUNT == 1) & d.DENUDATION_1_SILV_SYSTEM_CODE.isin(p['silv_systems'])]
    c['one_disturbance_clearcut'] = len(d)
    d['d0'], d['d1'] = pd.to_datetime(d.DISTURBANCE_START_DATE, errors='coerce'), pd.to_datetime(d.DISTURBANCE_END_DATE, errors='coerce')
    span = (d.d1 - d.d0).dt.days
    d = d[(span >= 0) & (span <= p['max_span_days']) & (d.d0.dt.year == d.d1.dt.year) & d.d0.dt.year.between(*p['years'])]
    c['short_span_one_year'] = len(d)
    d['ha'] = d.FEATURE_AREA_SQM / 1e4
    d = d[d.ha >= p['min_ha']].copy()
    c['at_least_min_ha'] = len(d)
    d['year'] = d.d0.dt.year
    d['month'] = (d.d0 + (d.d1 - d.d0) / 2).dt.month
    d['quarter'] = 'Q' + ((d.month - 1) // 3 + 1).astype(str)
    d['span_days'] = (d.d1 - d.d0).dt.days
    d['TERRITOIRE'] = d.DISTRICT_CODE.astype(str)
    ds = sorted(d.TERRITOIRE.unique())
    dev = set(np.random.default_rng(p['split_seed']).choice(ds, int(round(len(ds) * p['dev_share'])), replace=False))
    d['split'] = np.where(d.TERRITOIRE.isin(dev), 'dev', 'test')
    rng = np.random.default_rng(p['sample_seed'])
    cols = ['OPENING_ID', 'TERRITOIRE', 'DENUDATION_1_SILV_SYSTEM_CODE', 'ha', 'DISTURBANCE_START_DATE', 'DISTURBANCE_END_DATE', 'span_days', 'year', 'month', 'quarter', 'split']
    for s in ('dev', 'test'):
        v = d[d.split == s].sort_values('OPENING_ID')
        c[s] = {'frame': len(v), 'districts': int(v.TERRITOIRE.nunique()), 'frame_by_month': {str(int(m)): int(n) for m, n in v.groupby('month').size().items()}}
        pick = pd.concat(g.iloc[np.sort(rng.choice(len(g), min(len(g), p['per_month'][s]), replace=False))] for _, g in v.groupby('month'))[cols]
        geo = outlines(p['layer'], pick.OPENING_ID.tolist()).dissolve('OPENING_ID').reset_index()
        g = gpd.GeoDataFrame(pick.merge(geo, on='OPENING_ID', how='inner'), geometry='geometry', crs=4326)
        c[s]['sampled'], c[s]['with_outline'] = len(pick), len(g)
        g.to_file(out / f'{s}_cuts.gpkg', driver='GPKG')
    (out / 'frame_counts.json').write_text(json.dumps(c, indent=1))
    print(json.dumps(c))


if __name__ == '__main__':
    main(*sys.argv[1:4])
