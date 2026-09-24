"""xa_centre.py -- composition of the centre-box record (the 'hardest box' witness): locates the record whose
p-box is [93179/40000, 23451/10000]^2, checks it contains (V/2, V/2), its rho, and the union of its T1 / T2 tilt
strips per sign (exact).  Tree validity of its jobs is checked by xa_verify.py trees (all records)."""
import gzip, json, sys, os
from fractions import Fraction as Fr
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xa_geom as G
target = ["93179/40000", "23451/10000", "93179/40000", "23451/10000"]
P = "../c14-si20-freedisk/run/r3/certs_%d.jsonl.gz"
for f in (P % 0, P % 1):
    for idx, line in enumerate(gzip.open(f, "rt")):
        if '"pbox": ["93179/40000", "23451/10000", "93179/40000", "23451/10000"]' not in line[:200]:
            continue
        r = json.loads(line)
        assert r["pbox"] == target
        x0, x1 = Fr(target[0]), Fr(target[1])
        assert x0 <= G.V / 2 <= x1
        strips = {}
        other = 0
        for c in r["certs"]:
            h = c["job"]
            if h["tilts"] and len(h["ts"]) == 1:
                i = h["ts"][0]; m0, m1, sg = h["tilts"][str(i)]
                strips.setdefault((i, int(sg)), []).append((Fr(m0), Fr(m1)))
            else:
                other += 1
        print("record %s idx %d: jobs %d, rho %s, all-tilt jobs %d" % (f, idx, len(r["certs"]), r["rho"], other))
        for key in sorted(strips):
            iv = sorted(strips[key]); cur = iv[0][0]; gaps = []
            for a, b in iv:
                if a > cur: gaps.append((cur, a))
                cur = max(cur, b)
            print("  T%d sign %+d: %d strips, union from %s (R? %s) to %s (MMAX? %s), gaps %d" % (
                key[0], key[1], len(iv), iv[0][0], iv[0][0] == G.RR, cur, cur == G.MMAX, len(gaps)))
