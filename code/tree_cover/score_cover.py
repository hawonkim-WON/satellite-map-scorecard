"""Tree cover fraction on the map against the crown density class of the government inventory.

Usage: python score_cover.py <params.json> <plots.csv> <map.tif> <dev|test> <out.csv> <out_json>
Plots: Quebec fifth inventory sample plots as prepared in row 8, same development/test blocks.
Record: crown density class of the stand the plot lies in (cl_dens): A = over 80%, B = 60-80%, C = 40-60%, D = 25-40%.
Map: tree cover fraction (0-100%) of the 100 m cell that holds the plot; also the mean of the 3 x 3 cells around it.
Headline: share of plots whose map value falls in the range of the record class.
Intervals: map-sheet blocks are redrawn `resamples` times with a fixed seed.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import Window


def rate(v, col, p, rng, ci=True):
    r = {'n': int(len(v)), 'yes': int(v[col].sum()), 'share': round(float(v[col].mean()), 4) if len(v) else None}
    if ci and len(v) and v.block.nunique() > 1:
        parts = [g[col].to_numpy() for _, g in v.groupby('block')]
        vals = [np.concatenate([parts[i] for i in rng.integers(0, len(parts), len(parts))]).mean() for _ in range(p['resamples'])]
        r['ci'] = [round(float(x), 4) for x in np.percentile(vals, [2.5, 97.5])]
    return r


def map_class(x, p):
    for k, (lo, hi) in p['density_ranges'].items():
        if lo <= x < hi:
            return k
    return 'below'


def main(params_path, plots_csv, map_path, split, out_csv, out_json):
    p = json.loads(Path(params_path).read_text())
    d = pd.read_csv(plots_csv, dtype={'id_pe': str})
    d = d[d.split == split].copy()
    cell, mean9 = [], []
    with rasterio.open(map_path) as s:
        for lon, lat in zip(d.lon, d.lat):
            r, c = s.index(lon, lat)
            if not (1 <= r < s.height - 1 and 1 <= c < s.width - 1):
                cell.append(np.nan), mean9.append(np.nan)
                continue
            a = s.read(1, window=Window(c - 1, r - 1, 3, 3)).astype(float)
            a[a == p['nodata']] = np.nan
            cell.append(a[1, 1]), mean9.append(np.nanmean(a) if np.isfinite(a).any() else np.nan)
    d['map_cover'], d['map_cover_3x3'] = cell, np.round(mean9, 1)
    d.to_csv(out_csv, index=False)
    rng = np.random.default_rng(p['seed'])
    v = d[d.map_cover.notna() & d.cl_dens.isin(list(p['density_ranges']))].copy()
    out = {'plots': int(len(d)), 'scored': int(len(v)), 'blocks': int(v.block.nunique())}
    v['map_class'] = [map_class(x, p) for x in v.map_cover]
    v['agree'] = v.map_class == v.cl_dens
    order = list(p['density_ranges'])
    idx = {k: i for i, k in enumerate(order + ['below'])}
    v['within_one'] = [abs(idx[a] - idx[b]) <= 1 for a, b in zip(v.map_class, v.cl_dens)]
    out['headline'] = rate(v, 'agree', p, rng)
    out['within_one_class'] = rate(v, 'within_one', p, rng)
    out['guess_most_common_class'] = round(float(v.cl_dens.value_counts(normalize=True).max()), 4)
    out['confusion_record_rows_map_cols'] = {r: {c: int(((v.cl_dens == r) & (v.map_class == c)).sum()) for c in order + ['below']} for r in order}
    out['by_record_class'] = {k: {'n': int(len(g)), 'agree': round(float(g.agree.mean()), 4), 'map_mean': round(float(g.map_cover.mean()), 1),
                                  'map_median': float(g.map_cover.median()), 'map_p10': float(g.map_cover.quantile(.1)), 'map_p90': float(g.map_cover.quantile(.9)),
                                  'map_mean_3x3': round(float(g.map_cover_3x3.mean()), 1)} for k, g in v.groupby('cl_dens')}
    out['record_mix'] = v.cl_dens.value_counts(normalize=True).round(4).to_dict()
    out['map_mix'] = v.map_class.value_counts(normalize=True).round(4).to_dict()
    out['spearman_class_vs_map'] = round(float(v.cl_dens.map({'A': 4, 'B': 3, 'C': 2, 'D': 1}).corr(v.map_cover, method='spearman')), 3)
    for t in p['forest_thresholds']:
        v[f'ge{t}'] = v.map_cover >= t
        out[f'map_cover_at_least_{t}'] = rate(v, f'ge{t}', p, rng)
    out['map_mean_by_cover_type'] = {k: round(float(g.map_cover.mean()), 1) for k, g in v.groupby('type_couv')}
    out['map_mean_by_height_class'] = {str(k): round(float(g.map_cover.mean()), 1) for k, g in v.groupby('cl_haut')}
    Path(out_json).write_text(json.dumps(out, indent=1))
    for k, x in out.items():
        print(k, x)


if __name__ == '__main__':
    main(*sys.argv[1:7])
