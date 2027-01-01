"""Read four public maps at each point.

Usage: python sample_maps.py <params.json> <plots.csv> <meta_tiles.geojson> <out.csv>
glad_m  : GLAD land cover 2020 (30 m), height in metres carried by its tree classes (0 = not a tree class, -1 = water / no data)
tc2000, lossyear : Hansen GFC v1.12 (30 m)
wc      : ESA WorldCover 2021 v200 (10 m): most frequent class of the 3 x 3 cells round the point (10 = tree, 20 = shrub)
meta_p95: Meta / WRI canopy height (about 1 m): 95th percentile in a square of plot_m
"""
import json
import math
import sys
from concurrent.futures import ThreadPoolExecutor
from itertools import islice

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from pyproj import Transformer
from rasterio.windows import Window, from_bounds
from shapely.geometry import Point

META = 'https://dataforgood-fb-data.s3.amazonaws.com/forests/v1/alsgedi_global_v6_float/chm/{t}.tif'
GLAD = 'https://storage.googleapis.com/earthenginepartners-hansen/GLCLU2000-2020/v2/2020/{t}.tif'
HAN = 'https://storage.googleapis.com/earthenginepartners-hansen/GFC-2024-v1.12/Hansen_GFC-2024-v1.12_{k}_{t}.tif'
WC = 'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{t}_Map.tif'
ENV = dict(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', AWS_NO_SIGN_REQUEST='YES', GDAL_HTTP_MAX_RETRY='5', GDAL_HTTP_RETRY_DELAY='2',
           CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif')


def t10(lon, lat):
    la, lo = math.ceil(lat / 10) * 10, math.floor(lon / 10) * 10
    return f'{la:02d}N_{abs(lo):03d}W'


def t3(lon, lat):
    la, lo = math.floor(lat / 3) * 3, math.floor(lon / 3) * 3
    return f'N{la:02d}W{abs(lo):03d}'


def glad_height(v):
    if 25 <= v <= 48:
        return float(v - 22)
    if 125 <= v <= 148:
        return float(v - 122)
    return 0.0 if v <= 24 or 100 <= v <= 124 or v in (241, 244, 250) else -1.0


def job(a):
    kind, url, pts, half = a; out = []
    with rasterio.Env(**ENV), rasterio.open(url) as d:
        if kind == 'meta_p95':
            tf = Transformer.from_crs(4326, d.crs, always_xy=True)
        for i, lon, lat in pts:
            if kind == 'meta_p95':
                x, y = tf.transform(lon, lat); h = half / math.cos(math.radians(lat))
                w = from_bounds(x - h, y - h, x + h, y + h, d.transform).round_offsets().round_lengths()
                v = d.read(1, window=w); m = d.read_masks(1, window=w) > 0
                out.append((i, float(np.percentile(v[m], 95)) if m.mean() >= 0.9 else np.nan))
            else:
                r, c = d.index(lon, lat)
                if kind == 'wc':
                    v = d.read(1, window=Window(c - 1, r - 1, 3, 3), boundless=True, fill_value=0).ravel()
                    u, n = np.unique(v[v > 0], return_counts=True)
                    out.append((i, int(u[n.argmax()]) if len(u) else -1))
                else:
                    out.append((i, int(d.read(1, window=Window(c, r, 1, 1))[0, 0])))
    return kind, out


def main(params, plots, tiles, outp):
    p = json.load(open(params)); d = pd.read_csv(plots); jobs = []
    g = gpd.GeoDataFrame(d[['plot_id']], geometry=[Point(a, b) for a, b in zip(d.lon, d.lat)], crs=4326)
    j = gpd.sjoin(g, gpd.read_file(tiles), predicate='within', how='left'); j = j[~j.index.duplicated()]
    d['mt'] = j.tile.astype(str)
    T10 = [t10(a, b) for a, b in zip(d.lon, d.lat)]; T3 = [t3(a, b) for a, b in zip(d.lon, d.lat)]
    order = d.sort_values(['tile', 'lat']).index
    spec = [('glad', [GLAD.format(t=t) for t in T10], 60), ('tc2000', [HAN.format(k='treecover2000', t=t) for t in T10], 60),
            ('lossyear', [HAN.format(k='lossyear', t=t) for t in T10], 60), ('wc', [WC.format(t=t) for t in T3], 60),
            ('meta_p95', [META.format(t=t) if t != 'nan' else None for t in d.mt], 40)]
    for kind, urls, size in spec:
        by = {}
        for i in order:
            if urls[i]:
                by.setdefault(urls[i], []).append((i, d.lon[i], d.lat[i]))
        for u, v in by.items():
            it = iter(v)
            while ch := list(islice(it, size)):
                jobs.append((kind, u, ch, p['plot_m'] / 2))
        d[kind] = np.nan
    fails = []

    def safe(a):
        for k in range(3):
            try:
                return job(a)
            except Exception as e:  # noqa: BLE001
                err = f'{a[0]} {a[1][-45:]} {str(e)[:60]}'
        fails.append((len(a[2]), err)); return a[0], []
    with ThreadPoolExecutor(24) as ex:
        for kind, out in ex.map(safe, jobs):
            for i, v in out:
                d.loc[i, kind] = v
    d['glad_m'] = [glad_height(v) if v == v else np.nan for v in d.glad]
    d.drop(columns='mt').to_csv(outp, index=False)
    print('read', {k: int(d[k].notna().sum()) for k, _, _ in spec}, 'of', len(d), 'failed jobs', len(fails), fails[:4])


if __name__ == '__main__':
    main(*sys.argv[1:])
