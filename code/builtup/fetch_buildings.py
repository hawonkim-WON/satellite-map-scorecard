"""Download the building outlines of the British Columbia government base map (TRIM Enhanced Base Map, buildings).

Usage: python fetch_buildings.py <out_dir>
Writes one CSV page of 10,000 buildings at a time (attributes and outline as text, longitude/latitude).
"""
import sys
import time
from pathlib import Path

import requests

URL = 'https://openmaps.gov.bc.ca/geo/pub/WHSE_BASEMAPPING.TRIM_EBM_BUILDINGS/ows'


def main(out_dir):
    out = Path(out_dir)
    s = requests.Session()
    start = 0
    while True:
        f = out / f'b_{start:07d}.csv'
        if not f.exists():
            for _ in range(6):
                try:
                    r = s.get(URL, params=dict(service='WFS', version='2.0.0', request='GetFeature', typeName='pub:WHSE_BASEMAPPING.TRIM_EBM_BUILDINGS',
                                               outputFormat='csv', srsName='EPSG:4326', sortBy='OBJECTID', count=10000, startIndex=start), timeout=600)
                    if r.status_code == 200 and r.text.startswith('FID'):
                        break
                except requests.RequestException:
                    pass
                time.sleep(15)
            else:
                raise IOError(f'page {start} failed')
            f.write_text(r.text)
        n = sum(1 for _ in f.open()) - 1
        print(start, n, flush=True)
        if n < 10000:
            break
        start += 10000


if __name__ == '__main__':
    main(sys.argv[1])
