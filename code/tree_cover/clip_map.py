"""Cut the study window out of the global Copernicus LC100 2019 tree cover fraction layer on Zenodo.

Usage: python clip_map.py <west> <south> <east> <north> <out.tif>
The file is a 5.7 GB BigTIFF that the usual remote reader does not open. This script reads the tile index of the file
itself and fetches only the tiles of the window by HTTP byte range, one request per row of tiles.
Layout read from the file header: 256 x 256 tiles, deflate, one 8-bit band, origin 180 W 80 N, 1/1008 degree cells.
"""
import struct
import sys
import time
import zlib

import numpy as np
import rasterio
import requests
from rasterio.transform import from_origin

URL = 'https://zenodo.org/api/records/3939050/files/PROBAV_LC100_global_v3.0.1_2019-nrt_Tree-CoverFraction-layer_EPSG-4326.tif/content'
S = requests.Session()


def get(a, n):
    for _ in range(40):
        try:
            r = S.get(URL, headers={'Range': f'bytes={a}-{a + n - 1}'}, timeout=300)
            if r.status_code == 206 and len(r.content) == n:
                return r.content
            print('wait', r.status_code, flush=True)
        except requests.RequestException as e:
            print('wait', type(e).__name__, flush=True)
        time.sleep(20)
    raise IOError(f'range {a}+{n} failed')


def header():
    h = get(0, 16)
    assert h[:4] == b'II+\x00', 'not a little-endian BigTIFF'
    off = struct.unpack('<Q', h[8:16])[0]
    n = struct.unpack('<Q', get(off, 8))[0]
    raw = get(off + 8, n * 20)
    tags = {}
    for i in range(n):
        tag, typ, cnt = struct.unpack('<HHQ', raw[i * 20:i * 20 + 12])
        tags[tag] = (typ, cnt, raw[i * 20 + 12:i * 20 + 20])
    return tags


def values(tags, tag):
    typ, cnt, val = tags[tag]
    size = {1: 1, 2: 1, 3: 2, 4: 4, 12: 8, 16: 8}[typ]
    fmt = {1: 'B', 2: 'c', 3: 'H', 4: 'I', 12: 'd', 16: 'Q'}[typ]
    raw = val if cnt * size <= 8 else get(struct.unpack('<Q', val)[0], cnt * size)
    return struct.unpack('<' + fmt * cnt, raw[:cnt * size])


def main(w, s, e, n, out):
    w, s, e, n = map(float, (w, s, e, n))
    t = header()
    width, height = values(t, 256)[0], values(t, 257)[0]
    tw, th = values(t, 322)[0], values(t, 323)[0]
    assert values(t, 259)[0] in (8, 32946) and values(t, 258)[0] == 8 and values(t, 277)[0] == 1
    pred = values(t, 317)[0] if 317 in t else 1
    scale, tie = values(t, 33550), values(t, 33922)
    res, x0, y0 = scale[0], tie[3], tie[4]
    print('size', width, height, 'tile', tw, th, 'res', res, 'origin', x0, y0, 'predictor', pred, flush=True)
    offs, cnts = values(t, 324), values(t, 325)
    across = -(-width // tw)
    c0, c1 = int((w - x0) / res) // tw, int((e - x0) / res) // tw
    r0, r1 = int((y0 - n) / res) // th, int((y0 - s) / res) // th
    a = np.full(((r1 - r0 + 1) * th, (c1 - c0 + 1) * tw), 255, np.uint8)
    for r in range(r0, r1 + 1):
        idx = [r * across + c for c in range(c0, c1 + 1)]
        live = [i for i in idx if cnts[i]]
        if live:
            lo = min(offs[i] for i in live)
            hi = max(offs[i] + cnts[i] for i in live)
            blob = get(lo, hi - lo) if hi - lo < 64 << 20 else None
            for k, i in enumerate(idx):
                if not cnts[i]:
                    continue
                raw = blob[offs[i] - lo:offs[i] - lo + cnts[i]] if blob else get(offs[i], cnts[i])
                tile = np.frombuffer(zlib.decompress(raw), np.uint8).reshape(th, tw)
                if pred == 2:
                    tile = np.cumsum(tile, axis=1, dtype=np.uint8)
                a[(r - r0) * th:(r - r0 + 1) * th, k * tw:(k + 1) * tw] = tile
        print('tile row', r - r0 + 1, 'of', r1 - r0 + 1, flush=True)
        time.sleep(1)
    prof = dict(driver='GTiff', width=a.shape[1], height=a.shape[0], count=1, dtype='uint8', nodata=255, crs='EPSG:4326',
                transform=from_origin(x0 + c0 * tw * res, y0 - r0 * th * res, res, res), compress='deflate', tiled=True)
    with rasterio.open(out, 'w', **prof) as dst:
        dst.write(a, 1)
    print(a.shape)


if __name__ == '__main__':
    main(*sys.argv[1:6])
