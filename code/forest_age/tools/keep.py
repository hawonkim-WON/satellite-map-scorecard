import sys, glob, os, rasterio
from shapely.geometry import box
w = box(-133.5, 48.2, -114.0, 59.0); k = 0
for f in glob.glob(sys.argv[1] + '/*.tif'):
    with rasterio.open(f) as d: b = box(*d.bounds)
    if b.intersects(w): k += 1
    else: os.remove(f)
print('kept', k)
