"""p2-s1-scout (slot confinement, FLOAT): can TWO unit squares be placed in the a4b 4-region (centres x > 5/2,
y > 27/20), mutually disjoint, disjoint from the core and inside [0, U+0.01]^2 -- in the UNION model (core squares
shrunk by m = 2.1213 delta, i.e. for SOME core configuration within delta, possibly different for the two squares)?
If not, a two-square exclusion test (instead of a4b's diameter < 1 test) would certify capacity 1 at that delta
without splitting the core box.  Grid: centres spacing H, angles every ASTEP degrees.
Usage: capacity2.py <deltas comma> [H] [ASTEP]"""
import sys, json, time
import numpy as np
sys.dont_write_bytecode = True
import capacity as CP
from a5_model import E1, CORE

deltas = [float(d) for d in sys.argv[1].split(",")]
H = float(sys.argv[2]) if len(sys.argv) > 2 else 0.01
ASTEP = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
CP.H = H
CP.ANG = np.deg2rad(np.arange(0.0, 90.0, ASTEP))
t0 = time.process_time()
out = []
for d in deltas:
    m = (np.sqrt(2) + np.sqrt(2) / 2) * d
    import os
    sub = os.environ.get("SHRINK")          # optional: shrink only these core squares (comma list)
    half = np.full(len(CORE), 0.5 - m)
    if sub:
        keep = [int(i) for i in sub.split(",")]
        half = np.array([0.5 - m if i in keep else 0.5 for i in CORE])
    C, idx, feas = CP.placements(E1[CORE], half)
    Cc = C[idx]
    sel = (Cc[:, 0] > 2.5) & (Cc[:, 1] > 1.35) & feas.any(1)
    cen = Cc[sel]; F = feas[sel]
    D = np.sqrt(((cen[:, None, :] - cen[None, :, :]) ** 2).sum(-1)) if len(cen) else np.zeros((0, 0))
    ii, jj = np.nonzero(np.triu(D >= 1.0))
    two = False; npairs = 0; example = None
    for a, b in zip(ii, jj):
        A = np.array([[cen[a, 0], cen[a, 1], t] for t in CP.ANG[F[a]]])
        B = np.array([[cen[b, 0], cen[b, 1], t] for t in CP.ANG[F[b]]])
        npairs += len(A) * len(B)
        dj = CP.disjoint_pairs(A, B)
        if dj.any():
            two = True
            k, l = np.argwhere(dj)[0]
            example = [A[k].tolist(), B[l].tolist()]
            break
    diam = float(D.max()) if len(cen) > 1 else 0.0
    print("union delta %.3f: 4-region centres %d, diameter %.3f, far centre pairs %d, placement pairs tested %d -> two squares fit: %s %s  cpu %.0fs" % (
        d, len(cen), diam, len(ii), npairs, two, example if example else "", time.process_time() - t0), flush=True)
    out.append(dict(delta=d, shrink=m, n_centres=int(len(cen)), diam=diam, far_pairs=int(len(ii)), two_fit=two, example=example))
import os
json.dump(dict(status="FLOAT", H=H, ASTEP=ASTEP, shrink_subset=os.environ.get("SHRINK", "all"), results=out),
          open("../data/capacity2_union4%s.json" % ("_" + os.environ["SHRINK"].replace(",", "-") if os.environ.get("SHRINK") else ""), "w"), indent=1)
