"""Read the ESA CCI Biomass map (100 m, Mg/ha) at each plot in two years.

Usage: python sample_two_years.py <params.json> <plots.csv> <map_dir> <out.csv>
For each plot the map of year `ya` and of year `yb` is read: the cell of the plot centre (agb_a, agb_b) and the mean of the 3 x 3 cells (agb3_a, agb3_b).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio


def tile(lat, lon):
    top, left = math.floor(lat / 10) * 10 + 10, math.floor(lon / 10) * 10
    return f"{'N' if top >= 0 else 'S'}{abs(top):02d}{'E' if left >= 0 else 'W'}{abs(left):03d}"


def main(params_path, plots, map_dir, out):
    p = json.loads(Path(params_path).read_text())
    d = pd.read_csv(plots, dtype={'id_pe': str, 'block': str})
    d['tile'] = [tile(a, b) for a, b in zip(d.lat, d.lon)]
    for s in ('a', 'b'):
        d['agb_' + s], d['agb3_' + s] = np.nan, np.nan
        for (t, y), g in d.groupby(['tile', 'y' + s]):
            f = Path(map_dir) / f"{t}_ESACCI-BIOMASS-L4-AGB-MERGED-100m-{y}-f{p['map_version']}.tif"
            if not f.exists():
                print('no map file', f.name, len(g), flush=True)
                continue
            with rasterio.open(f) as src:
                rows, cols = rasterio.transform.rowcol(src.transform, g.lon.to_numpy(), g.lat.to_numpy())
                for i, r, c in zip(g.index, np.asarray(rows), np.asarray(cols)):
                    if 1 <= r < src.height - 1 and 1 <= c < src.width - 1:
                        a = src.read(1, window=rasterio.windows.Window(c - 1, r - 1, 3, 3)).astype('float64')
                        d.loc[i, 'agb_' + s], d.loc[i, 'agb3_' + s] = a[1, 1], round(float(a.mean()), 2)
    d.to_csv(out, index=False)
    print('plots', len(d), 'read in both years', int((d.agb_a.notna() & d.agb_b.notna()).sum()))


if __name__ == '__main__':
    main(*sys.argv[1:5])
