"""Read the ESA WorldCover 2020 v100 (10 m) classes inside each sampled clearcut (same reading as row 22, other map year).

Usage: python sample_cuts_wc2020.py <params.json> <cuts.gpkg> <out.csv>
Clearcuts: the samples of row 20 (`../row20_loss_year/src/frame_year.py`): Quebec government records of stand-replacing harvest,
recorded year 2002-2022, GPS boundary, 1 ha or more; same development and test territories.
Per clearcut: number of valid cells whose centre is inside the outline, share of each class, most frequent class.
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

WC = None  # set from params (url_2020)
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


def read(geom):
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
        w = from_bounds(*part.bounds, s.transform).round_offsets().round_lengths()
        if w.width < 1 or w.height < 1:
            continue
        a = s.read(1, window=w)
        out.append(a[~geometry_mask([part], a.shape, s.window_transform(w))])
    v = np.concatenate(out) if out else np.zeros(0, 'uint8')
    return v[v != 0]


def main(params_path, cuts, out):
    global WC
    p = json.loads(Path(params_path).read_text())
    WC = p['url_2020']
    g = gpd.read_file(cuts)
    c = g.geometry.representative_point()
    order = sorted(range(len(g)), key=lambda i: (math.floor(c.y.iloc[i] / 3), math.floor(c.x.iloc[i] / 3)))
    rows = {}
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', AWS_NO_SIGN_REQUEST='YES', GDAL_HTTP_MAX_RETRY='4', GDAL_HTTP_RETRY_DELAY='2'):
        for n, i in enumerate(order):
            v = read(g.geometry.iloc[i])
            o = {'cells': int(len(v))}
            if len(v):
                for k in p['classes']:
                    o[f'c{k}'] = round(float((v == k).mean()), 4)
                o['top'] = int(max(p['classes'], key=lambda k: o[f'c{k}']))
            rows[i] = o
            if n % 500 == 0:
                print(n, flush=True)
    r = pd.DataFrame.from_dict(rows, orient='index').sort_index()
    pd.concat([pd.DataFrame(g.drop(columns='geometry')), r], axis=1).to_csv(out, index=False)
    print('read', int((r.cells > 0).sum()), 'of', len(g))


if __name__ == '__main__':
    main(*sys.argv[1:4])
