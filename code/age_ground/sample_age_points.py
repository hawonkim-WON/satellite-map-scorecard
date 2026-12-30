"""Read the 30 m forest age map around each ground plot.

Usage: python sample_age_points.py <params.json> <plots.csv> <natural_dir> <planted_dir> <out.csv>
Window: `window_cells` x `window_cells` cells centred on the plot. A cell takes the natural-forest age if present, else the planted-forest age.
Adds: centre (age of the centre cell, empty if none), aged (cells of the window with an age), mode (most frequent age among them), nf (cells whose age is from the natural file).
"""
import glob
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import Window


def index(folder):
    out = []
    for f in sorted(glob.glob(folder + '/*.tif')):
        with rasterio.open(f) as d:
            out.append((f, d.bounds))
    return out


def window(tiles, lon, lat, n):
    for f, b in tiles:
        if b.left <= lon < b.right and b.bottom < lat <= b.top:
            with rasterio.open(f) as d:
                r, c = d.index(lon, lat)
                return d.read(1, window=Window(c - n // 2, r - n // 2, n, n), boundless=True, fill_value=np.nan)
    return np.full((n, n), np.nan)


def main(params_path, plots_csv, nf_dir, pf_dir, out_csv):
    p = json.loads(Path(params_path).read_text())
    n = p['window_cells']
    d = pd.read_csv(plots_csv, dtype={'block': str})
    nf, pf = index(nf_dir), index(pf_dir)
    rows = []
    for lon, lat in zip(d.lon, d.lat):
        a, b = window(nf, lon, lat, n), window(pf, lon, lat, n)
        ok_a = np.isfinite(a) & (a >= 1) & (a <= 40)
        v = np.where(ok_a, a, b)
        ok = np.isfinite(v) & (v >= 1) & (v <= 40)
        vals = v[ok].astype(int)
        mode = int(np.bincount(vals).argmax()) if len(vals) else np.nan
        rows.append((v[n // 2, n // 2] if ok[n // 2, n // 2] else np.nan, int(ok.sum()), mode, int((ok_a & ok).sum())))
    for i, c in enumerate(['centre', 'aged', 'mode', 'nf']):
        d[c] = [r[i] for r in rows]
    d.to_csv(out_csv, index=False)
    print('read', len(d), 'without any age', int((d.aged == 0).sum()))


if __name__ == '__main__':
    main(*sys.argv[1:6])
