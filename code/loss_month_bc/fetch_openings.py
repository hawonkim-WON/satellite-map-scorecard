"""Download the attribute table of logged openings from the British Columbia RESULTS layer (no outlines).

Usage: python fetch_openings.py <params.json> <out_dir>
Pages of 10,000 rows, sorted by OBJECTID. Filter on the server: first disturbance is logging and the disturbance end date is inside `years`.
"""
import json
import sys
from pathlib import Path

import requests

FIELDS = ('OPENING_ID,DISTRICT_CODE,OPENING_GROSS_AREA,DISTURBANCE_START_DATE,DISTURBANCE_END_DATE,DENUDATION_1_DISTURBANCE_CODE,'
          'DENUDATION_1_SILV_SYSTEM_CODE,DENUDATION_1_COMPLETION_DATE,DENUDATION_COUNT,CAPTURE_METHOD_CODE,DATA_SOURCE_CODE,FEATURE_AREA_SQM,OBJECTID')


def main(params_path, out_dir):
    p = json.loads(Path(params_path).read_text())
    url = f"https://openmaps.gov.bc.ca/geo/pub/{p['layer']}/ows"
    i = 0
    while True:
        q = {'service': 'WFS', 'version': '2.0.0', 'request': 'GetFeature', 'typeName': f"pub:{p['layer']}", 'outputFormat': 'csv', 'propertyName': FIELDS,
             'count': 10000, 'startIndex': i * 10000, 'sortBy': 'OBJECTID',
             'CQL_FILTER': f"DISTURBANCE_END_DATE >= '{p['years'][0]}-01-01' AND DISTURBANCE_END_DATE <= '{p['years'][1]}-12-31' AND DENUDATION_1_DISTURBANCE_CODE = '{p['disturbance_code']}'"}
        r = requests.get(url, params=q, timeout=300)
        r.raise_for_status()
        (Path(out_dir) / f'a_{i}.csv').write_bytes(r.content)
        if r.content.count(b'\n') < 10001:
            break
        i += 1


if __name__ == '__main__':
    main(*sys.argv[1:3])
