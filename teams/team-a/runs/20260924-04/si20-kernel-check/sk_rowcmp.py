"""sk_rowcmp.py -- INFORMATIONAL comparison of my strengthening rows (sk_strong.py) with the kernel lineage's
kc_strong.py (kernel/kc_strong.py, byte-identical copy of ece1cd5; other author, same derivation).
Not evidence for any certificate: my verdicts come from sk_strong.py alone.

Checks: (1) W+ core boxes for holes {(1,1),(2,2)} identical; (2) for sampled instances of the SI20 records
(root instance of records and instances along random tree paths), every aa row (91 pairs x 8 options) and
every ta row (N x 14 cores x 12 options) has the same coefficient intervals and the same right-hand side.
Usage: python3 sk_rowcmp.py [NREC_PER_JOB]   -> prints ROWCMP IDENTICAL or the differences.
"""
import gzip
import json
import os
import random
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sk_strong as SK      # noqa: E402
import kc_strong as KS      # noqa: E402  (kernel/ is on sys.path via sk_strong)

PROD = os.path.normpath(os.path.join(HERE, "..", "..", "20260923-04", "c14-orbit20-2"))
JOBS = ["certs_tile/S_0102_p", "certs_tile/S_010B_m", "certs_tile/H1H1_pp_ta", "certs_tile/H1H1_pm_ta",
        "certs_tile/H1H1_pm_tb", "certs_derived/H1H1_pm_ta__H", "certs_derived/S_010B_p__DH"]


def norm(row):
    coef, rhs = row
    return ({k: (Fr(v[0]), Fr(v[1])) for k, v in coef.items() if not (v[0] == 0 and v[1] == 0)}, Fr(rhs))


def main():
    nrec = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    rnd = random.Random(20260924)
    holes = [[1, 1], [2, 2]]
    a, b = SK.struct_for(holes, True), KS.struct_for(holes, True)
    assert a.cores == b.cores, "W+ boxes differ"
    print("W+ boxes identical for 14 cores")
    ncmp, ndiff, ninst = 0, 0, 0
    for jb in JOBS:
        hdr = json.load(open(os.path.join(PROD, jb + ".header.json")))
        with gzip.open(os.path.join(PROD, jb + ".jsonl.gz"), "rt") as fh:
            recs = [json.loads(l) for l in fh]
        for r in rnd.sample(recs, min(nrec, len(recs))):
            box = [(Fr(x), Fr(y)) for x, y in r["box"]]
            regions = [SK.parse_cell(c) for c in hdr["cells"]]
            # random path of spatial splits down the tree
            paths = [()]
            for _ in range(4):
                t, sp = r["tree"], []
                while True:
                    if "z" in t:
                        j, c = int(t["z"][0]), Fr(t["z"][1])
                        side = rnd.choice(["lo", "hi"])
                        sp.append((j, c, side))
                        t = t[side]
                    elif "b" in t:
                        t = t["c"][rnd.choice(sorted(t["c"]))]
                    else:
                        break
                paths.append(tuple(sp))
            for sp in paths:
                mi = SK.SKInst(SK.struct_for(holes, "wl" in hdr["strong"]), regions, box, hdr["signs"],
                               hdr["strong"], splits=sp)
                ki = KS.SInst(KS.struct_for(holes, "wl" in hdr["strong"]), regions, box, hdr["signs"],
                              hdr["strong"], splits=sp)
                if mi.empty:
                    continue
                ninst += 1
                names = []
                keys = sorted(mi.st.cores)
                if "aa" in hdr["strong"]:
                    for x in keys:
                        for y in keys:
                            if x < y:
                                names += [f"aa:{x}:{y}:{o}" for o in SK.AXIS_OPTS]
                if "ta" in hdr["strong"]:
                    for i in range(mi.N):
                        for k in keys:
                            names += [f"ta:{i}:{k}:{o}" for o in SK.TNORM_OPTS + SK.AXIS_OPTS]
                for nm in names:
                    ra, rb = norm(mi.row(nm)), norm(ki.row(nm))
                    ncmp += 1
                    if ra != rb:
                        ndiff += 1
                        if ndiff <= 5:
                            print("DIFF", jb, nm, "mine rhs", float(ra[1]), "kc_strong rhs", float(rb[1]))
    print("instances", ninst, "rows compared", ncmp, "differences", ndiff)
    print("ROWCMP IDENTICAL" if ndiff == 0 else "ROWCMP DIFFERENCES")


if __name__ == "__main__":
    main()
