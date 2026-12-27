"""Build the list of clearcut sectors whose work dates fall inside one calendar year and a short span.

Usage: python frame_month.py <params.json> <out_dir> <RATF.gdb> [<RATF.gdb> ...]
Record: Quebec RATF yearly files (work done on public forest). A unit is one intervention sector (NO_SEC_INT), all its polygons joined.
Kept: treatment code in the clearcut family (by prefix), every polygon surveyed by GPS, start and end dates present,
outlines readable (a sector with an unreadable polygon is dropped),
start and end in the same calendar year (within `years`), no more than `max_span_days` between them, area >= min_ha.
A sector found in two yearly files is kept once (first file).
Each unit gets the calendar year of the work and the quarter of the middle day of the work.
Split: management units (NO_UA) are sent to development or test at random with a fixed seed. All units are used (no sampling).
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyogrio


def main(params_path, out_dir, *gdbs):
    p = json.loads(Path(params_path).read_text())
    out = Path(out_dir)
    parts, counts = [], {}
    for gdb in gdbs:
        name = Path(gdb).name
        si = pyogrio.read_dataframe(gdb, layer='si', read_geometry=False)[['NO_SEC_INT', 'NO_UA', 'TY_TRAIT', 'DT_DEBUT', 'DT_FIN']].drop_duplicates('NO_SEC_INT')
        si = si[si.TY_TRAIT.astype(str).str.startswith(tuple(p['clearcut_prefixes']))]
        pol = pyogrio.read_dataframe(gdb, layer='pol_int', on_invalid='ignore')  # an unreadable outline comes back empty
        pol = pol[pol.NO_SEC_INT.isin(set(si.NO_SEC_INT))]
        bad = set(pol.NO_SEC_INT[pol.geometry.isna() | pol.geometry.is_empty])
        pol = pol[~pol.NO_SEC_INT.isin(bad)]
        pol['geometry'] = pol.geometry.make_valid()
        pol['gps'] = pol.MET_PROD == 'GPS'
        u = pol.dissolve('NO_SEC_INT', aggfunc={'gps': 'min'}).reset_index().merge(si, on='NO_SEC_INT')
        c = {'sectors_dropped_for_unreadable_outline': len(bad), 'clearcut_sectors_with_polygons': len(u), 'all_gps': int(u.gps.sum())}
        u = u[u.gps]
        u['d0'], u['d1'] = pd.to_datetime(u.DT_DEBUT, errors='coerce'), pd.to_datetime(u.DT_FIN, errors='coerce')
        u = u[u.d0.notna() & u.d1.notna()]
        c['with_dates'] = len(u)
        span = (u.d1 - u.d0).dt.days
        u = u[(span >= 0) & (span <= p['max_span_days']) & (u.d0.dt.year == u.d1.dt.year) & u.d0.dt.year.between(*p['years'])]
        c['short_span_one_year'] = len(u)
        u['ha'] = u.geometry.area / 1e4
        u = u[u.ha >= p['min_ha']]
        c['at_least_min_ha'] = len(u)
        u['file'] = name
        counts[name] = c
        parts.append(u.to_crs(4326))
    d = pd.concat(parts)
    n = len(d)
    d = d.drop_duplicates('NO_SEC_INT')
    counts['dropped_as_repeat'] = n - len(d)
    d['year'] = d.d0.dt.year
    mid = d.d0 + (d.d1 - d.d0) / 2
    d['month'] = mid.dt.month
    d['quarter'] = 'Q' + ((d.month - 1) // 3 + 1).astype(str)
    d['span_days'] = (d.d1 - d.d0).dt.days
    d['TERRITOIRE'] = d.NO_UA.astype(str)
    uas = sorted(d.TERRITOIRE.unique())
    rng = np.random.default_rng(p['split_seed'])
    dev = set(rng.choice(uas, int(round(len(uas) * p['dev_share'])), replace=False))
    d['split'] = np.where(d.TERRITOIRE.isin(dev), 'dev', 'test')
    d['DT_DEBUT'], d['DT_FIN'] = d.d0.dt.strftime('%Y-%m-%d'), d.d1.dt.strftime('%Y-%m-%d')
    d = d[['NO_SEC_INT', 'TERRITOIRE', 'TY_TRAIT', 'ha', 'DT_DEBUT', 'DT_FIN', 'span_days', 'year', 'month', 'quarter', 'file', 'split', 'geometry']].reset_index(drop=True)
    for s in ('dev', 'test'):
        v = d[d.split == s]
        counts[s] = {'units': len(v), 'management_units': int(v.TERRITOIRE.nunique()), 'by_year_quarter': {f'{y} {q}': int(k) for (y, q), k in v.groupby(['year', 'quarter']).size().items()}}
        v.reset_index(drop=True).to_file(out / f'{s}_cuts.gpkg', driver='GPKG')
    (out / 'frame_counts.json').write_text(json.dumps(counts, indent=1))
    print(json.dumps(counts))


if __name__ == '__main__':
    main(*sys.argv[1:])
