"""Choose the British Columbia forest inventory ground plots with a measured height and a GPS position, and split them by block.

Usage: python prep_ground.py <params.json> <site_page.csv> [<site_page.csv> ...] <out_dir>
Record: Forest Inventory Ground Plots - Public Access (one row per site, last measurement). Pages are WFS csv pages sorted by OBJECTID.
Kept: height of the leading species present and above zero, coordinate taken with a GPS unit (`gps_codes`), last measured within `years`.
Split: blocks of `block_deg` degrees are sent to development or test at random (fixed seed).
Writes <split>_plots.csv with columns plot, lon, lat, year, height_m and site attributes.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def main(params_path, *rest):
    p = json.loads(Path(params_path).read_text())
    out = Path(rest[-1])
    d = pd.concat(pd.read_csv(f, low_memory=False) for f in rest[:-1]).drop_duplicates('SITE_IDENTIFIER')
    c = {'sites': len(d)}
    d = d[d.SPECIES_1_HEIGHT.notna() & (d.SPECIES_1_HEIGHT > 0)]
    c['with_height'] = len(d)
    d = d[d.COORDINATE_SOURCE_CODE.isin(p['gps_codes'])]
    c['gps_position'] = len(d)
    d = d[d.LAST_MEASUREMENT_YEAR.between(*p['years'])].copy()
    c['measured_in_years'] = len(d)
    b = p['block_deg']
    d['block'] = (np.floor(d.LATITUDE / b) * b).round(2).astype(str) + '_' + (np.floor(d.LONGITUDE / b) * b).round(2).astype(str)
    blocks = sorted(d.block.unique())
    dev = set(np.random.default_rng(p['split_seed']).choice(blocks, int(round(len(blocks) * p['dev_share'])), replace=False))
    d['split'] = np.where(d.block.isin(dev), 'dev', 'test')
    t = d.rename(columns={'SITE_IDENTIFIER': 'plot', 'LONGITUDE': 'lon', 'LATITUDE': 'lat', 'LAST_MEASUREMENT_YEAR': 'year', 'SPECIES_1_HEIGHT': 'height_m'})
    cols = ['plot', 'lon', 'lat', 'year', 'height_m', 'SPECIES_1', 'SPECIES_1_AGE', 'TOTAL_BASAL_AREA', 'LAST_MEASURE_SAMPLE_TYPE_CODE', 'COORDINATE_SOURCE_CODE', 'BEC_ZONE', 'block', 'split']
    for s in ('dev', 'test'):
        v = t[t.split == s][cols].sort_values('plot')
        c[s] = {'plots': len(v), 'blocks': int(v.block.nunique())}
        v.to_csv(out / f'{s}_plots.csv', index=False)
    (out / 'frame_counts.json').write_text(json.dumps(c, indent=1))
    print(json.dumps(c))


if __name__ == '__main__':
    main(*sys.argv[1:])
