"""Read the 30 m forest age map at each point inside a fire perimeter.

Usage: python sample_age_fire.py <points.csv> <natural_dir> <planted_dir> <out.csv>
A point takes the natural-forest age of its cell if present, else the planted-forest age. Adds: age (empty if none), src (nf / pf / none).
"""
import glob
import sys

import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import Window


def read(folder, d):
    out = np.full(len(d), np.nan)
    for f in sorted(glob.glob(folder + '/*.tif')):
        with rasterio.open(f) as r:
            b = r.bounds
            m = ((d.lon >= b.left) & (d.lon < b.right) & (d.lat > b.bottom) & (d.lat <= b.top) & np.isnan(out)).to_numpy()
            for i in np.nonzero(m)[0]:
                row, col = r.index(d.lon.iat[i], d.lat.iat[i])
                if 0 <= row < r.height and 0 <= col < r.width:
                    v = r.read(1, window=Window(col, row, 1, 1))[0, 0]
                    if np.isfinite(v) and 1 <= v <= 40:
                        out[i] = v
    return out


def main(points_csv, nf_dir, pf_dir, out_csv):
    d = pd.read_csv(points_csv, dtype={'block': str})
    a, b = read(nf_dir, d), read(pf_dir, d)
    d['age'] = np.where(np.isfinite(a), a, b)
    d['src'] = np.where(np.isfinite(a), 'nf', np.where(np.isfinite(b), 'pf', 'none'))
    d.to_csv(out_csv, index=False)
    print('read', len(d), d.src.value_counts().to_dict())


if __name__ == '__main__':
    main(*sys.argv[1:5])
