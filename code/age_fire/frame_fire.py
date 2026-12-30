"""Choose British Columbia historical fire perimeters, split them by block and draw points inside each.

Usage: python frame_fire.py <params.json> <attributes.csv> <out_dir>
attributes.csv: WFS csv of the layer (FIRE_NUMBER, FIRE_YEAR, FIRE_CAUSE, FIRE_SIZE_HECTARES, SOURCE, FIRE_DATE, OBJECTID).
Kept: fire year within `years`, size >= `min_ha`, source not in `drop_sources` (circles drawn around a point).
Outlines are fetched from the WFS by OBJECTID. Blocks of `block_deg` degrees (fire centre) go to development or test at random.
Inside each outline `points_per_fire` random points are drawn (fixed seed). Writes <split>_points.csv and frame_counts.json.
"""
import io
import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import requests


def main(params_path, attr_csv, out_dir):
    p = json.loads(Path(params_path).read_text())
    out = Path(out_dir)
    a = pd.read_csv(attr_csv)
    c = {'fires_in_file': len(a)}
    a = a[a.FIRE_YEAR.between(*p['years']) & (a.FIRE_SIZE_HECTARES >= p['min_ha'])]
    c['years_and_size'] = len(a)
    a = a[~a.SOURCE.isin(p['drop_sources'])]
    c['source_kept'] = len(a)
    url = f"https://openmaps.gov.bc.ca/geo/pub/{p['layer']}/ows"
    ids, parts = a.OBJECTID.tolist(), []
    for i in range(0, len(ids), 50):
        q = dict(service='WFS', version='2.0.0', request='GetFeature', typeName='pub:' + p['layer'], outputFormat='json', srsName='EPSG:4326',
                 CQL_FILTER='OBJECTID IN (%s)' % ','.join(map(str, ids[i:i + 50])))
        for _ in range(6):
            r = requests.get(url, params=q, timeout=600)
            if r.status_code == 200:
                break
        parts.append(gpd.read_file(io.BytesIO(r.content)))
        print(i, flush=True)
    g = pd.concat(parts).drop_duplicates('OBJECTID').set_crs(4326, allow_override=True)
    g['geometry'] = g.geometry.make_valid()
    g = g[~g.geometry.is_empty]
    c['outlines'] = len(g)
    ctr = g.geometry.representative_point()
    b = p['block_deg']
    g['block'] = (np.floor(ctr.y / b) * b).round(1).astype(str) + '_' + (np.floor(ctr.x / b) * b).round(1).astype(str)
    blocks = sorted(g.block.unique())
    dev = set(np.random.default_rng(p['split_seed']).choice(blocks, int(round(len(blocks) * p['dev_share'])), replace=False))
    g['split'] = np.where(g.block.isin(dev), 'dev', 'test')
    g = g.sort_values('OBJECTID').reset_index(drop=True)
    pts = g.geometry.sample_points(p['points_per_fire'], rng=p['point_seed']).explode(index_parts=False)
    t = g.drop(columns='geometry').loc[pts.index, ['OBJECTID', 'FIRE_NUMBER', 'FIRE_YEAR', 'FIRE_CAUSE', 'FIRE_SIZE_HECTARES', 'SOURCE', 'block', 'split']].copy()
    t['lon'], t['lat'] = pts.x.round(6).to_numpy(), pts.y.round(6).to_numpy()
    for s in ('dev', 'test'):
        v = t[t.split == s]
        c[s] = {'fires': int(v.OBJECTID.nunique()), 'blocks': int(v.block.nunique()), 'points': len(v)}
        v.to_csv(out / f'{s}_points.csv', index=False)
    (out / 'frame_counts.json').write_text(json.dumps(c, indent=1))
    print(json.dumps(c))


if __name__ == '__main__':
    main(*sys.argv[1:4])
