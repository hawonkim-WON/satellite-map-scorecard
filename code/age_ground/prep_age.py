"""Choose the British Columbia forest inventory ground plots with a measured tree age and a GPS position, and split them by block.

Usage: python prep_age.py <params.json> <site_page.csv> [...] <out_dir>
Kept: age of the leading species present and above zero, coordinate taken with a GPS unit, last measured within `years`.
age_2024 = recorded age + (map_year - year of the last measurement).
Split: the same blocks of `block_deg` degrees and the same seed as row 28 (blocks are drawn from the plots kept here).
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
    d = d[d.SPECIES_1_AGE.notna() & (d.SPECIES_1_AGE > 0)]
    c['with_age'] = len(d)
    d = d[d.COORDINATE_SOURCE_CODE.isin(p['gps_codes'])]
    c['gps_position'] = len(d)
    d = d[d.LAST_MEASUREMENT_YEAR.between(*p['years'])].copy()
    c['measured_in_years'] = len(d)
    b = p['block_deg']
    d['block'] = (np.floor(d.LATITUDE / b) * b).round(2).astype(str) + '_' + (np.floor(d.LONGITUDE / b) * b).round(2).astype(str)
    blocks = sorted(d.block.unique())
    dev = set(np.random.default_rng(p['split_seed']).choice(blocks, int(round(len(blocks) * p['dev_share'])), replace=False))
    d['split'] = np.where(d.block.isin(dev), 'dev', 'test')
    d['age_2024'] = d.SPECIES_1_AGE + (p['map_year'] - d.LAST_MEASUREMENT_YEAR)
    t = d.rename(columns={'SITE_IDENTIFIER': 'plot', 'LONGITUDE': 'lon', 'LATITUDE': 'lat', 'LAST_MEASUREMENT_YEAR': 'year', 'SPECIES_1_AGE': 'age_m'})
    cols = ['plot', 'lon', 'lat', 'year', 'age_m', 'age_2024', 'SPECIES_1', 'SPECIES_1_HEIGHT', 'LAST_MEASURE_SAMPLE_TYPE_CODE', 'COORDINATE_SOURCE_CODE', 'BEC_ZONE', 'block', 'split']
    for s in ('dev', 'test'):
        v = t[t.split == s][cols].sort_values('plot')
        c[s] = {'plots': len(v), 'blocks': int(v.block.nunique()), 'ground_old': int((v.age_2024 >= p['old_ground']).sum())}
        v.to_csv(out / f'{s}_plots.csv', index=False)
    (out / 'frame_counts.json').write_text(json.dumps(c, indent=1))
    print(json.dumps(c))


if __name__ == '__main__':
    main(*sys.argv[1:])
