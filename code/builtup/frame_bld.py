"""List all buildings, split them into development and test blocks, and draw the samples.

Usage: python frame_bld.py <params.json> <raw_dir> <out_dir>
Record: building outlines of the British Columbia TRIM Enhanced Base Map. Two kinds:
  symbol  (IS_SYMBOL = Y): a small building drawn as a standard square of about 145 m2 at its position.
  outline (IS_SYMBOL = N): the building's own outline; put in size classes by area.
Blocks of `grid_deg` degrees are sent to development or test at random with a fixed seed.
From each stratum and split, `per_stratum` buildings are drawn at random (all, where fewer exist).
"""
import glob
import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely import wkt


def main(params_path, raw_dir, out_dir):
    p = json.loads(Path(params_path).read_text())
    out = Path(out_dir)
    d = pd.concat([pd.read_csv(f, usecols=['FEATURE_TYPE', 'IS_SYMBOL', 'OBJECTID', 'FEATURE_AREA_SQM', 'GEOMETRY']) for f in sorted(glob.glob(f'{raw_dir}/b_*.csv'))], ignore_index=True)
    d = d.drop_duplicates('OBJECTID').sort_values('OBJECTID').reset_index(drop=True)
    xy = d.GEOMETRY.str.extract(r'\(\(\(?(-?[\d.]+) (-?[\d.]+)').astype(float)
    d['lon'], d['lat'] = xy[0], xy[1]
    d['block'] = np.floor(d.lon / p['grid_deg']).astype(int).astype(str) + '_' + np.floor(d.lat / p['grid_deg']).astype(int).astype(str)
    blocks = sorted(d.block.unique())
    rng = np.random.default_rng(p['split_seed'])
    dev = set(rng.choice(blocks, int(round(len(blocks) * p['dev_share'])), replace=False))
    d['split'] = np.where(d.block.isin(dev), 'dev', 'test')
    d['stratum'] = 'symbol'
    for k, (lo, hi) in p['strata_m2'].items():
        d.loc[(d.IS_SYMBOL == 'N') & (d.FEATURE_AREA_SQM >= lo) & (d.FEATURE_AREA_SQM < hi), 'stratum'] = k
    counts = {s: d[d.split == s].stratum.value_counts().to_dict() for s in ('dev', 'test')}
    counts['blocks'] = {'dev': len(dev), 'test': len(blocks) - len(dev)}
    (out / 'frame_counts.json').write_text(json.dumps(counts, indent=1))
    print(counts)
    rng = np.random.default_rng(p['sample_seed'])
    for s in ('dev', 'test'):
        parts = []
        for k, g in d[d.split == s].groupby('stratum'):
            n = min(len(g), p['per_stratum'][s])
            parts.append(g.loc[np.sort(rng.choice(g.index.to_numpy(), n, replace=False))])
        v = pd.concat(parts)
        g = gpd.GeoDataFrame(v.drop(columns='GEOMETRY'), geometry=[wkt.loads(x) for x in v.GEOMETRY], crs='EPSG:4326')
        g.to_file(out / f'{s}_buildings.gpkg', driver='GPKG')
        print(s, len(g), g.stratum.value_counts().to_dict())


if __name__ == '__main__':
    main(*sys.argv[1:4])
