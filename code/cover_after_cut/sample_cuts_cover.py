"""Mean tree cover fraction of the 100 m map inside each sampled clearcut.

Usage: python sample_cuts_cover.py <params.json> <cuts.gpkg> <tree_cover_clip.tif> <out.csv>
Clearcuts: the samples of row 20 (`../row20_loss_year/src/frame_year.py`). Map clip: written by `../row17_tree_cover/src/clip_map.py`.
Cells used: those whose centre is inside the outline; if there is none, the one cell under a point inside the outline.
Per clearcut: number of cells, mean fraction (0-100), lowest and highest cell.
"""
import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds


def main(params_path, cuts, tif, out):
    p = json.loads(Path(params_path).read_text())
    g = gpd.read_file(cuts)
    rows = []
    with rasterio.open(tif) as s:
        g = g.to_crs(s.crs)
        full = rasterio.windows.Window(0, 0, s.width, s.height)
        for geom in g.geometry:
            if not geom.is_valid:
                geom = geom.buffer(0)
            v = np.zeros(0)
            try:
                w = from_bounds(*geom.bounds, s.transform).round_offsets().round_lengths().intersection(full)
                if w.width >= 1 and w.height >= 1:
                    a = s.read(1, window=w)
                    v = a[~geometry_mask([geom], a.shape, s.window_transform(w))]
            except rasterio.errors.WindowError:
                pass
            how = 'inside'
            if len(v) == 0:
                pt = geom.representative_point()
                r, c = s.index(pt.x, pt.y)
                v = s.read(1, window=rasterio.windows.Window(c, r, 1, 1)).ravel() if 0 <= r < s.height and 0 <= c < s.width else v
                how = 'point'
            v = v[v != p['nodata']]
            rows.append({'cells': int(len(v)), 'how': how, 'cover_mean': round(float(v.mean()), 2) if len(v) else None,
                         'cover_min': int(v.min()) if len(v) else None, 'cover_max': int(v.max()) if len(v) else None})
    pd.concat([pd.DataFrame(g.drop(columns='geometry')), pd.DataFrame(rows)], axis=1).to_csv(out, index=False)
    print('read', sum(r['cells'] > 0 for r in rows), 'of', len(g))


if __name__ == '__main__':
    main(*sys.argv[1:5])
