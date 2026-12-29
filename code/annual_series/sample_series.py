"""Share of the tree class inside each clearcut outline in every yearly map of one land cover series.

Usage: python sample_series.py <params.json> <cuts.gpkg> <out.csv>
Maps: Impact Observatory / Esri annual land cover, one file per UTM zone and latitude band and year (AWS open data).
Clearcuts: the sample of row 26 (`../row26_regrowth_bc/src/frame_bc_years.py`), kept if the year of the work is within `cut_years`.
For each outline and year: valid cells whose centre is inside (no data and the cloud class are not valid) and the share of them in the tree class.
The zone file is the one of the outline's centre; if it gives no valid cell the two neighbouring zones are tried.
Columns added: v<year> (valid cells), t<year> (tree share; empty when there is no valid cell).
"""
import json
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.features import geometry_mask
from rasterio.windows import Window, from_bounds

BANDS = 'CDEFGHJKLMNPQRSTUVWX'


def zones(lon, lat):
    z = int((lon + 180) // 6) + 1
    b = BANDS[min(int((lat + 80) // 8), 19)]
    return [f'{((zz - 1) % 60) + 1:02d}{b}' for zz in (z, z - 1, z + 1)]


def read_file(url, items, p):
    """items: list of (index, geometry in EPSG:4326). Returns {index: (valid cells, tree share)}."""
    out = {}
    try:
        with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', AWS_NO_SIGN_REQUEST='YES', GDAL_HTTP_MAX_RETRY='4', GDAL_HTTP_RETRY_DELAY='2'):
            with rasterio.open(url) as d:
                geoms = gpd.GeoSeries([g for _, g in items], crs=4326).to_crs(d.crs)
                full = Window(0, 0, d.width, d.height)
                for (i, _), g in zip(items, geoms):
                    if not g.is_valid:
                        g = g.buffer(0)
                    try:
                        w = from_bounds(*g.bounds, d.transform).round_offsets().round_lengths().intersection(full)
                    except rasterio.errors.WindowError:
                        continue
                    if w.width < 1 or w.height < 1:
                        continue
                    a = d.read(1, window=w)
                    v = a[~geometry_mask([g], a.shape, d.window_transform(w))]
                    v = v[~np.isin(v, p['not_valid'])]
                    if len(v):
                        out[i] = (int(len(v)), round(float((v == p['tree_class']).mean()), 4))
    except Exception as e:  # noqa: BLE001
        print('could not read', url.rsplit('/', 1)[1], str(e)[:80], flush=True)
    return out


def main(params_path, cuts, out_csv):
    p = json.loads(Path(params_path).read_text())
    g = gpd.read_file(cuts)
    g = g[g.year.between(*p['cut_years'])].reset_index(drop=True)
    c = g.geometry.representative_point()
    res = {}
    for y in range(p['map_years'][0], p['map_years'][1] + 1):
        got = {}
        for k in range(3):
            todo = defaultdict(list)
            for i in range(len(g)):
                if i not in got:
                    todo[zones(c.x.iloc[i], c.y.iloc[i])[k]].append((i, g.geometry.iloc[i]))
            with ThreadPoolExecutor(6) as ex:
                for r in ex.map(lambda zi: read_file(p['url'].format(z=zi[0], y=y), zi[1], p), todo.items()):
                    got.update(r)
        res[y] = got
        print(y, len(got), 'of', len(g), flush=True)
    t = pd.DataFrame(g.drop(columns='geometry'))
    for y, got in res.items():
        t[f'v{y}'] = [got.get(i, (0, None))[0] for i in range(len(g))]
        t[f't{y}'] = [got.get(i, (0, None))[1] for i in range(len(g))]
    t.to_csv(out_csv, index=False)


if __name__ == '__main__':
    main(*sys.argv[1:4])
