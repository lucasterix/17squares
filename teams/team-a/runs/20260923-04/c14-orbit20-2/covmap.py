"""covmap.py -- information only: ASCII map of the certified boxes of a tiling job on a G x G grid of
the tilt domain [MMIN,MMAX]^2 (m0 horizontal, m1 vertical, m1 increasing upwards).
'#' cell fully inside certified boxes (or their swaps if sym01), '.' otherwise."""
import gzip, json, sys
from fractions import Fraction as F
MMIN, MMAX = F(1, 128), F(41422, 100000)
G = int(sys.argv[2]) if len(sys.argv) > 2 else 32
base = sys.argv[1]
hdr = json.load(open(base + ".header.json"))
L = []
with gzip.open(base + ".jsonl.gz", "rt") as fh:
    for line in fh:
        L.append([(F(a), F(b)) for a, b in json.loads(line)["box"]])
if hdr.get("sym01"):
    L += [(b[1], b[0]) for b in L]
st = (MMAX - MMIN) / G
def cov(i, j):
    x0, x1 = MMIN + i * st, MMIN + (i + 1) * st
    y0, y1 = MMIN + j * st, MMIN + (j + 1) * st
    # area covered inside the cell
    a = F(0)
    for b in L:
        w = min(b[0][1], x1) - max(b[0][0], x0)
        h = min(b[1][1], y1) - max(b[1][0], y0)
        if w > 0 and h > 0:
            a += w * h
    return a / (st * st)
for j in reversed(range(G)):
    row = ""
    for i in range(G):
        c = cov(i, j)
        row += "#" if c == 1 else ("+" if c > 0 else ".")
    print(row)
print(base, "boxes", len(L))
