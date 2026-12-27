"""Build the list of clearcuts with a recorded year, split it, and draw the samples.

Usage: python frame_year.py <params.json> <INTERV_FORES_PROV.gdb> <out_dir>
Record: Quebec government layer of harvest and other forest interventions. Kept: stand-replacing harvest (ORIGINE in `clearcut_codes`),
year of harvest (AN_ORIGINE) within `years`, area >= min_ha, boundary produced by a GPS method (MET_PROD in `gps_methods`),
so that outlines drawn on screen from imagery are left out.
Split: management territories (TERRITOIRE) are sent to development or test at random with a fixed seed.
Sample: `per_year` polygons per recorded year and split, at random (all, where fewer exist).
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyogrio


def main(params_path, gdb, out_dir):
    p = json.loads(Path(params_path).read_text())
    out = Path(out_dir)
    a = pyogrio.read_dataframe(gdb, layer='INTERV_FORES_PROV', read_geometry=False, fid_as_index=True, columns=['GEOC_IFM', 'ORIGINE', 'AN_ORIGINE', 'SUPERFICIE'])
    a['fid'] = a.index
    m = pyogrio.read_dataframe(gdb, layer='META_INTERV_FORES_PROV', read_geometry=False, columns=['GEOC_IFM', 'MET_PROD', 'TERRITOIRE']).drop_duplicates('GEOC_IFM')
    d = a.merge(m, on='GEOC_IFM')
    d['year'] = pd.to_numeric(d.AN_ORIGINE, errors='coerce')
    d = d[d.ORIGINE.isin(p['clearcut_codes']) & d.year.between(*p['years']) & (d.SUPERFICIE >= p['min_ha']) & d.MET_PROD.isin(p['gps_methods']) & d.TERRITOIRE.notna()].copy()
    d['year'] = d.year.astype(int)
    terr = sorted(d.TERRITOIRE.unique())
    rng = np.random.default_rng(p['split_seed'])
    dev = set(rng.choice(terr, int(round(len(terr) * p['dev_share'])), replace=False))
    d['split'] = np.where(d.TERRITOIRE.isin(dev), 'dev', 'test')
    counts = {s: {str(k): int(v) for k, v in d[d.split == s].year.value_counts().sort_index().items()} for s in ('dev', 'test')}
    counts['territories'] = {'dev': len(dev), 'test': len(terr) - len(dev)}
    counts['by_code'] = d.ORIGINE.value_counts().to_dict()
    (out / 'frame_counts.json').write_text(json.dumps(counts, indent=1))
    print(counts)
    rng = np.random.default_rng(p['sample_seed'])
    for s in ('dev', 'test'):
        parts = []
        for _, g in d[d.split == s].sort_values('fid').groupby('year'):
            parts.append(g.iloc[np.sort(rng.choice(len(g), min(len(g), p['per_year'][s]), replace=False))])
        v = pd.concat(parts)
        geo = pyogrio.read_dataframe(gdb, layer='INTERV_FORES_PROV', fids=v.fid.to_numpy(), fid_as_index=True, columns=['GEOC_IFM'])
        geo = geo.loc[v.fid.to_numpy()]
        assert (geo.GEOC_IFM.to_numpy() == v.GEOC_IFM.to_numpy()).all()
        for c in ('fid', 'ORIGINE', 'year', 'SUPERFICIE', 'MET_PROD', 'TERRITOIRE'):
            geo[c] = v[c].to_numpy()
        geo = geo.reset_index(drop=True)
        geo.to_crs('EPSG:4326').to_file(out / f'{s}_cuts.gpkg', driver='GPKG')
        print(s, len(geo))


if __name__ == '__main__':
    main(*sys.argv[1:4])
