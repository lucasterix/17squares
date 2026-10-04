"""FLOAT DISCOVERY ONLY (not a certificate).  Row packings of 17 unit squares with a
common tilt beta in [0,L]^2: in the frame of the squares (X along e1=(c,s), Y along
e2=(-s,c)) rows are strips Y in [y, y+1]; a row holds floor(hi(y)-lo(y)) squares with
lo(y) = max((y+1) s/c, -y c/s),  hi(y) = min((L + y s)/c, (L-(y+1)c)/s).
Rows stacked with gap g >= 0.  Finds the least L giving >= 17 squares."""
import math, sys

def row_cap(y, L, c, s):
    lo = max((y + 1) * s / c, -y * c / s)
    hi = min((L + y * s) / c, (L - (y + 1) * c) / s)
    return max(0, math.floor(hi - lo + 1e-12)), lo

def best(L, c, s, nrows=5, gap=0.0):
    ymin = -L * s * c / (1) - 2   # generous range
    bestn = -1
    for i in range(4001):
        y1 = -L * s + i * (L * (c + s)) / 4000 - 0.5
        n = 0
        for r in range(nrows):
            k, _ = row_cap(y1 + r * (1 + gap), L, c, s)
            n += k
        if n > bestn:
            bestn, by = n, y1
    return bestn, by

for deg in [float(a) for a in sys.argv[1:]] or [7.495, 7.9, 10.0]:
    b = math.radians(deg); c, s = math.cos(b), math.sin(b)
    for nrows in (5, 6):
        lo, hi = 4.0, 7.0
        for _ in range(40):
            mid = (lo + hi) / 2
            if best(mid, c, s, nrows)[0] >= 17: hi = mid
            else: lo = mid
        n, y1 = best(hi, c, s, nrows)
        caps = [row_cap(y1 + r, hi, c, s)[0] for r in range(nrows)]
        ldtl = (5 + math.sin(2 * b)) / (c + s)
        print(f"beta={deg} deg rows={nrows}: least L ~ {hi:.5f}, y1 ~ {y1:.5f}, caps {caps};"
              f" DTL bound (5+sin2b)/w = {ldtl:.5f}")
