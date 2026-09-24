"""progress12.py (c14r3-si12, NEW; information only, floats): certified fraction of the tilt domain per job
(boxes of certs_tile/<job>.jsonl.gz; for sym01 jobs the swapped images are counted as well)."""
import glob, gzip, json, os, sys
from fractions import Fraction as Q
LO, HI = Q(1, 128), Q(41422, 100000)
for p in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "certs_tile", "P12_*.jsonl.gz"))):
    base = p[:-9]
    hdr = json.load(open(base + ".header.json"))
    n = 0; area = Q(0)
    with gzip.open(p, "rt") as fh:
        for line in fh:
            b = json.loads(line)["box"]
            n += 1
            a = Q(1)
            for lo, hi in b:
                a *= Q(hi) - Q(lo)
            if hdr.get("sym01"):
                on_diag = Q(b[0][0]) == Q(b[1][0]) and Q(b[0][1]) == Q(b[1][1])
                a = a if on_diag else 2 * a
            area += a
    print(os.path.basename(base), "records", n, "certified fraction %.4f" % float(area / (HI - LO) ** len(hdr["cells"])))
