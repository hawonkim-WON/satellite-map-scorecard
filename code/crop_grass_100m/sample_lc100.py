"""Read the Copernicus LC100 2019 class of the 100 m cell at the centre point of each parcel.

Usage: python sample_lc100.py <params.json> <map.tif> <row14_sampled.csv> <out.csv>
Parcels: the same declared parcels as rows 10 and 14 (1 ha or more); the table written in row 14 gives their centre points and
the 10 m map's result, which is kept under `wc_top` so that the two maps can be paired.
Map classes are folded to the row 14 legend: all forest classes (111-126) = 10 tree cover, sea (200) = 80 water;
20 shrubs, 30 herbaceous vegetation, 40 cropland, 50 built-up, 60 bare, 70 snow, 80 water, 90 herbaceous wetland, 100 moss stay.
Output has the columns the row 14 summary script reads: cells (1 = a class was read), c<class> (1 or 0), top.
"""
import json
import sys
from pathlib import Path

import pandas as pd
import rasterio


def main(params_path, map_path, parcels_csv, out):
    p = json.loads(Path(params_path).read_text())
    d = pd.read_csv(parcels_csv)
    keep = ['file', 'cls', 'EC_hcat_n', 'EC_hcat_c', 'ha', 'lon', 'lat']
    o = d[keep].copy()
    o['wc_top'] = d.top
    with rasterio.open(map_path) as s:
        b = s.bounds
        inside = (o.lon > b.left) & (o.lon < b.right) & (o.lat > b.bottom) & (o.lat < b.top)
        o['map_value'] = 0
        o.loc[inside, 'map_value'] = [int(x[0]) for x in s.sample(list(zip(o.lon[inside], o.lat[inside])))]
    top = o.map_value.where(~o.map_value.isin(p['forest_codes']), 10).where(o.map_value != p['sea_code'], 80)
    o['cells'] = (~o.map_value.isin(p['nodata_codes'])).astype(int)
    for c in p['classes']:
        o[f'c{c}'] = ((top == c) & (o.cells == 1)).astype(int)
    o['top'] = top
    o.to_csv(out, index=False)
    print('read', int(o.cells.sum()), 'of', len(o), o.map_value.value_counts().head(12).to_dict())


if __name__ == '__main__':
    main(*sys.argv[1:5])
