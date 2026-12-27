"""Read the ESA WorldCover 2021 (10 m) classes on each sampled building and in a ring around it.

Usage: python score_bld.py <params.json> <buildings.gpkg> <out.csv>
On the building: every 10 m cell the outline touches. Per building: number of cells, share of each class, most frequent class.
Ring: cells whose centre lies between `ring_m` metres from the outline; share of built-up there (context, not a false-alarm rate:
other buildings and roads stand in the ring).
The map is read from the public bucket in 3-degree tiles; a building or ring that spans several tiles is read from each.
"""
import json
import math
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds
from shapely.geometry import box

WC = 'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{t}_Map.tif'
OPEN = {}


def tiles(b):
    for la in range(3 * math.floor(b[1] / 3), 3 * math.floor(b[3] / 3) + 1, 3):
        for lo in range(3 * math.floor(b[0] / 3), 3 * math.floor(b[2] / 3) + 1, 3):
            yield f"{'N' if la >= 0 else 'S'}{abs(la):02d}{'E' if lo >= 0 else 'W'}{abs(lo):03d}", box(lo, la, lo + 3, la + 3)


def src(t):
    if t not in OPEN:
        if len(OPEN) > 12:
            OPEN.pop(next(iter(OPEN))).close()
        try:
            OPEN[t] = rasterio.open(WC.format(t=t))
        except rasterio.errors.RasterioIOError:
            return None
    return OPEN[t]


def read(geom, touched):
    out = []
    if not geom.is_valid:
        geom = geom.buffer(0)
    for t, tb in tiles(geom.bounds):
        part = geom.intersection(tb)
        if part.is_empty or part.area == 0:
            continue
        s = src(t)
        if s is None:
            continue
        w = from_bounds(*part.bounds, s.transform)
        w = rasterio.windows.Window(math.floor(w.col_off), math.floor(w.row_off), math.ceil(w.col_off + w.width) - math.floor(w.col_off), math.ceil(w.row_off + w.height) - math.floor(w.row_off))
        a = s.read(1, window=w)
        out.append(a[~geometry_mask([part], a.shape, s.window_transform(w), all_touched=touched)])
    v = np.concatenate(out) if out else np.zeros(0, 'uint8')
    return v[v != 0]


def main(params_path, gpkg, out):
    p = json.loads(Path(params_path).read_text())
    g = gpd.read_file(gpkg)
    m = g.to_crs('EPSG:3005')
    ring = gpd.GeoSeries(m.buffer(p['ring_m'][1]).difference(m.buffer(p['ring_m'][0])), crs='EPSG:3005').to_crs('EPSG:4326')
    order = sorted(range(len(g)), key=lambda i: (math.floor(g.lat.iloc[i] / 3), math.floor(g.lon.iloc[i] / 3)))
    rows = {}
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', AWS_NO_SIGN_REQUEST='YES', GDAL_HTTP_MAX_RETRY='4', GDAL_HTTP_RETRY_DELAY='2'):
        for n, i in enumerate(order):
            v = read(g.geometry.iloc[i], True)
            r = read(ring.iloc[i], False)
            o = {'cells': int(len(v)), 'ring_cells': int(len(r)), 'ring_built': round(float((r == p['built_class']).mean()), 4) if len(r) else None}
            if len(v):
                for c in p['classes']:
                    o[f'c{c}'] = round(float((v == c).mean()), 4)
                o['top'] = int(max(p['classes'], key=lambda c: o[f'c{c}']))
            rows[i] = o
            if n % 500 == 0:
                print(n, flush=True)
    r = pd.DataFrame.from_dict(rows, orient='index').sort_index()
    pd.concat([pd.DataFrame(g.drop(columns='geometry')), r], axis=1).to_csv(out, index=False)
    print('read', int((r.cells > 0).sum()), 'of', len(g))


if __name__ == '__main__':
    main(*sys.argv[1:4])
