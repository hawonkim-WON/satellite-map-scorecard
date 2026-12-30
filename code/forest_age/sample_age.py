"""Read a 30 m forest age map inside each cut outline.

Usage: python sample_age.py <cuts.gpkg> <natural_dir> <planted_dir> <out.csv>
Map: The Global 30m Forest Age Map (Natural vs. Planted Forest), Zenodo record 17636330. Tiles in EPSG:4326, values 1-40 (years), empty = no forest age.
The natural-forest tiles and the planted-forest tiles are read separately. A cell takes the natural value if present, else the planted one.
Per outline: cells, nf (cells with a natural-forest age), pf (cells with a planted-forest age only), h1..h40 (cells per age).
"""
import glob
import sys

import geopandas as gpd
import numpy as np
import rasterio
import rasterio.errors
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds
from shapely.geometry import box


def index(folder):
    out = []
    for f in sorted(glob.glob(folder + '/*.tif')):
        with rasterio.open(f) as d:
            out.append((f, box(*d.bounds)))
    return out


def read(tiles, geom):
    """Ages inside the outline from one set of tiles, as a dict {(row, col) on the global grid: age}."""
    cells = {}
    for f, b in tiles:
        if not b.intersects(geom):
            continue
        with rasterio.open(f) as d:
            w = from_bounds(*geom.bounds, d.transform).round_offsets().round_lengths()
            try:
                w = w.intersection(rasterio.windows.Window(0, 0, d.width, d.height))
            except rasterio.errors.WindowError:   # the outline's box touches the tile's edge but has no cell in it
                continue
            if w.width < 1 or w.height < 1:
                continue
            a = d.read(1, window=w)
            t = d.window_transform(w)
            inside = geometry_mask([geom], a.shape, t, invert=True, all_touched=False)
            res = d.res[0]
            for r, c in zip(*np.nonzero(inside)):
                x, y = t * (c + 0.5, r + 0.5)
                cells[(int(round(y / res)), int(round(x / res)))] = a[r, c]
    return cells


def main(cuts, nf_dir, pf_dir, out_csv):
    g = gpd.read_file(cuts).to_crs(4326)
    nf, pf = index(nf_dir), index(pf_dir)
    rows = []
    for k, geom in enumerate(g.geometry):
        a, b = read(nf, geom), read(pf, geom)
        h = np.zeros(41, int)
        n_nf = n_pf = 0
        for key in set(a) | set(b):
            v = a.get(key, np.nan)
            if np.isfinite(v) and 1 <= v <= 40:
                n_nf += 1
            else:
                v = b.get(key, np.nan)
                if not (np.isfinite(v) and 1 <= v <= 40):
                    continue
                n_pf += 1
            h[int(v)] += 1
        rows.append([len(set(a) | set(b)), n_nf, n_pf] + h[1:].tolist())
        if k % 500 == 0:
            print(k, flush=True)
    d = g.drop(columns='geometry')
    for i, c in enumerate(['cells', 'nf', 'pf'] + [f'h{j}' for j in range(1, 41)]):
        d[c] = [r[i] for r in rows]
    d.to_csv(out_csv, index=False)
    print('read', len(d), 'no cell', int((d.cells == 0).sum()))


if __name__ == '__main__':
    main(*sys.argv[1:5])
