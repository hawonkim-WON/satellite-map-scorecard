import io, requests, time
class RangeFile(io.RawIOBase):
    def __init__(self, url, block=4 << 20):
        self.url, self.s, self.pos, self.block, self.cache = url, requests.Session(), 0, block, {}
        self.size = int(self.s.get(url, headers={'Range': 'bytes=0-0'}, timeout=120).headers['Content-Range'].split('/')[1]); self.n = 0
    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos
    def seek(self, o, w=0):
        self.pos = o if w == 0 else self.pos + o if w == 1 else self.size + o; return self.pos
    def _blk(self, i):
        if i not in self.cache:
            a = i * self.block; b = min(a + self.block, self.size) - 1
            for _ in range(30):
                try:
                    r = self.s.get(self.url, headers={'Range': f'bytes={a}-{b}'}, timeout=300)
                    if r.status_code == 206 and len(r.content) == b - a + 1: break
                except requests.RequestException: pass
                time.sleep(10)
            else: raise IOError('range failed')
            if len(self.cache) > 8: self.cache.pop(next(iter(self.cache)))
            self.cache[i] = r.content; self.n += 1
        return self.cache[i]
    def read(self, n=-1):
        if n < 0: n = self.size - self.pos
        out = bytearray()
        while n > 0 and self.pos < self.size:
            i, o = divmod(self.pos, self.block); c = self._blk(i)[o:o + n]
            out += c; self.pos += len(c); n -= len(c)
        return bytes(out)
