"""xk_margin_note.py -- explains the one min-margin difference between the producer's kernel (H1H1_pp: 3.780e-6)
and the auditor's kernel (3.783e-6): the upper enclosure of sqrt2 used for w_hi on tilt boxes that straddle
m = sqrt2 - 1 (auditor 1414213563/10^9, producer 141421357/10^8).  Re-verifies, with the auditor's kernel, the
H1H1_pp records whose box straddles sqrt2 - 1, once with each enclosure, and prints the min normalised margins.
Both enclosures are valid upper bounds of sqrt2; this is information only.  Usage: python3 xk_margin_note.py"""
import gzip
import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xk_core as XC     # noqa: E402
import xk_verify as XV   # noqa: E402

base = os.path.join(HERE, "..", "c14-orbit20-2", "certs_tile", "H1H1_pp")
h = json.load(open(base + ".header.json"))
recs = [json.loads(line) for line in gzip.open(base + ".jsonl.gz", "rt")]


def straddles(b):
    return any((F(x0) + 1) ** 2 < 2 < (F(x1) + 1) ** 2 for x0, x1 in b)


sel = [r for r in recs if straddles(r["box"])]
out = {}
for label, hi in (("auditor 1414213563/10^9", F(1414213563, 10 ** 9)), ("producer 141421357/10^8", F(141421357, 10 ** 8))):
    XC.R2HI = hi
    st = XV.new_stats()
    for r in sel:
        XV.verify_record(h["holes"], h["cells"], h["signs"], r["box"], h["strong"], r["tree"], st)
    out[label] = float(st["minmarg"])
    print("records straddling sqrt2-1:", len(sel), "| sqrt2 upper enclosure", label, "-> min normalised margin %.4e" % out[label])
print("XK MARGIN NOTE done")
