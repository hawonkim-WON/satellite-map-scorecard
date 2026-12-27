"""Pair the 100 m map (this row) with the 10 m map (row 14) parcel by parcel.

Usage: python pair_maps.py <params.json> <sampled.csv> <out_json>
For annual crop parcels (right = cropland) and grassland parcels (right = grassland): both right, only 10 m right, only 100 m right, neither.
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'row14_crop_grass' / 'src'))
from summarise_cg import declared  # noqa: E402


def main(params_path, csv_path, out_json):
    p = json.loads(Path(params_path).read_text())
    d = pd.read_csv(csv_path)
    d = d[d.cells > 0].copy()
    d['decl'] = [declared(c, p) for c in d.EC_hcat_c]
    out = {}
    for key, cls in (('annual_crop', p['map_cropland']), ('grassland', p['map_grassland'])):
        s = d[d.decl == key]
        a, b = s.wc_top == cls, s.top == cls
        out[key] = {'n': int(len(s)), 'both': int((a & b).sum()), 'only_10m': int((a & ~b).sum()), 'only_100m': int((~a & b).sum()), 'neither': int((~a & ~b).sum()),
                    'right_10m': round(float(a.mean()), 4), 'right_100m': round(float(b.mean()), 4)}
    Path(out_json).write_text(json.dumps(out, indent=1))
    print(out)


if __name__ == '__main__':
    main(*sys.argv[1:4])
