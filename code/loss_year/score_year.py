"""Lay the Hansen Global Forest Change loss-year map (30 m) on each sampled clearcut.

Usage: python score_year.py <cuts.gpkg> <out.csv>
For each clearcut: cells whose centre is inside the outline, and how many of them carry each loss year (n00 = no loss, n01 = 2001 ... n24 = 2024).
"""
import math
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds

URL = 'https://storage.googleapis.com/earthenginepartners-hansen/GFC-2024-v1.12/Hansen_GFC-2024-v1.12_lossyear_{t}.tif'
ENV = dict(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_MAX_RETRY='5', GDAL_HTTP_RETRY_DELAY='3', CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif')


def tile(lon, lat):
    la, lo = math.ceil(lat / 10) * 10, math.floor(lon / 10) * 10
    return f'{abs(la):02d}{"N" if la >= 0 else "S"}_{abs(lo):03d}{"E" if lo >= 0 else "W"}'


def read(t, rows):
    out = {}
    try:
        with rasterio.Env(**ENV), rasterio.open(URL.format(t=t)) as d:
            for i, geom in rows:
                if not geom.is_valid:
                    geom = geom.buffer(0)
                w = from_bounds(*geom.bounds, d.transform).round_offsets().round_lengths()
                if w.width < 1 or w.height < 1:
                    continue
                a = d.read(1, window=w)
                m = ~geometry_mask([geom], a.shape, d.window_transform(w))
                if m.sum():
                    out[i] = np.bincount(a[m], minlength=25)[:25]
    except Exception as e:  # noqa: BLE001
        print('could not read', t, str(e)[:80], flush=True)
    return out


def main(cuts_path, out_csv):
    g = gpd.read_file(cuts_path)
    groups = defaultdict(list)
    for i, r in g.iterrows():
        c = r.geometry.representative_point()
        groups[tile(c.x, c.y)].append((i, r.geometry))
    chunks = [(t, rows[k:k + 60]) for t, rows in groups.items() for k in range(0, len(rows), 60)]
    h = np.full((len(g), 25), -1)
    with ThreadPoolExecutor(12) as ex:
        for res in ex.map(lambda tr: read(*tr), chunks):
            for i, v in res.items():
                h[i] = v
    o = pd.DataFrame(g.drop(columns='geometry'))
    for k in range(25):
        o[f'n{k:02d}'] = h[:, k]
    o.to_csv(out_csv, index=False)
    print('cuts', len(g), 'read', int((h[:, 0] >= 0).sum()), 'tiles', sorted(groups))


if __name__ == '__main__':
    main(*sys.argv[1:3])
