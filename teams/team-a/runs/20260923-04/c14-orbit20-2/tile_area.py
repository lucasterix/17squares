"""tile_area.py -- exact area fraction of the tilt domain [1/128, 41422/100000]^2 (in m = tan(t/2))
covered by the certified boxes of a tiling job (and their swapped images if the header has sym01).
Leaves of one job are pairwise interior-disjoint (bisection tree), so
area(L u swap L) = 2 area(L) - area(L n swap L).  Usage: python3 tile_area.py certs_tile/JOB"""
import gzip
import json
import sys
from fractions import Fraction as F

MMIN, MMAX = F(1, 128), F(41422, 100000)
for base in sys.argv[1:]:
    hdr = json.load(open(base + ".header.json"))
    L = []
    with gzip.open(base + ".jsonl.gz", "rt") as fh:
        for line in fh:
            L.append([(F(a), F(b)) for a, b in json.loads(line)["box"]])

    def area(b):
        return (b[0][1] - b[0][0]) * (b[1][1] - b[1][0])

    def inter(b, c):
        w = min(b[0][1], c[0][1]) - max(b[0][0], c[0][0])
        h = min(b[1][1], c[1][1]) - max(b[1][0], c[1][0])
        return w * h if w > 0 and h > 0 else F(0)
    A = sum(area(b) for b in L)
    if hdr.get("sym01"):
        S = [(b[1], b[0]) for b in L]
        A = 2 * A - sum(inter(b, c) for b in L for c in S)
    tot = (MMAX - MMIN) ** 2
    print(base.split("/")[-1], "boxes", len(L), "certified fraction of the tilt domain %.4f (exact %s)" % (float(A / tot), "sym" if hdr.get("sym01") else "no-sym"))
