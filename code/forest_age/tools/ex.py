import sys; sys.path.insert(0, sys.argv[1])
from rf import RangeFile; import py7zr
f = RangeFile(sys.argv[2], block=32 << 20)
z = py7zr.SevenZipFile(f)
t = [n for n in z.getnames() if n.startswith(sys.argv[4])]
print(len(t), flush=True)
z.extract(path=sys.argv[3], targets=t)
print('done', f.n, flush=True)
