"""p2-s12b-types: FLOAT exploration of SLOT-CONFINEMENT at rho (default 0.03), Lmax = U + dL (default 1e-3).
Stage 1 over the whole domain (all core squares in their rho boxes), 4-region hull diameter, pocket clusters
(a4b combin), then 4-region capacity per sub-box of square 12's pose (n^3 sub-boxes).
Nothing here is a certificate.  Usage: explore_slot.py rho maxlev n12 [dL] [sublev]"""
import sys, time, json
import numpy as np
sys.path.insert(0, "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12b-types/inputs")
sys.path.insert(0, "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12b-types/code")
from e1arb import SQ, CORE, U, fl
import combin
import fsearch as F

rho = float(sys.argv[1]); maxlev = int(sys.argv[2]); n12 = int(sys.argv[3])
dL = float(sys.argv[4]) if len(sys.argv) > 4 else 1e-3
sublev = int(sys.argv[5]) if len(sys.argv) > 5 else maxlev
Lmax = fl(U) + dL
t0 = time.time()
E = {i: (fl(SQ[i]["x"]), fl(SQ[i]["y"]), fl(SQ[i]["th"])) for i in range(17)}
CB = [(i, E[i][0], E[i][1], E[i][2], rho, rho, rho) for i in CORE]
levels = F.run_tree(F.root_cells(), CB, Lmax, maxlev, verbose=True, t0=t0)
K = F.kept_of(levels)
K4, KP = combin.split_regions(K)
d4 = F.hull_diam(K4)
print("kept %d ; 4-region cells %d hull diam %.4f (%s -> %s) ; pocket cells %d" % (len(K), len(K4), d4[0], d4[1], d4[2], len(KP)), flush=True)
np.save("../data/explore_K_r%g_L%d.npy" % (rho, maxlev), K)
occ = combin.grid_cover(KP)
okc, comps, info = combin.clusters(occ)
print("pocket clusters ok=%s info=%s (%.1fs)" % (okc, info, time.time() - t0), flush=True)
if okc:
    for lab, c in zip(("2", "9", "13"), comps):
        a = np.array(c)
        print("  comp %s: %d grid squares, i[%d,%d] j[%d,%d]" % (lab, len(c), a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max()))
if n12 == 0:
    sys.exit(0)
# per sub-box of square 12
res = []
x12, y12, t12 = E[12]
edges = np.linspace(-rho, rho, n12 + 1)
worst = 0
for a in range(n12):
    for b in range(n12):
        for c in range(n12):
            ox = (edges[a] + edges[a + 1]) / 2; oy = (edges[b] + edges[b + 1]) / 2; ot = (edges[c] + edges[c + 1]) / 2
            h = rho / n12
            CBk = [cb if cb[0] != 12 else (12, x12 + ox, y12 + oy, t12 + ot, h, h, h) for cb in CB]
            # re-classify the 4-region cells: start from K4 and refine to sublev relative to their own level
            cells = K4.copy(); kept = []
            extra = max(sublev - maxlev, 0)
            for s_ in range(extra + 1):
                ex, fr, wit = F.classify(cells, CBk, Lmax)
                und = ~ex & ~fr
                kept.append(cells[fr])
                if s_ == extra:
                    kept.append(cells[und]); break
                cells = F.split(cells[und])
            Kk = np.concatenate(kept)
            dk = F.hull_diam(Kk) if len(Kk) > 2 else (0.0, None, None)
            worst = max(worst, dk[0])
            res.append(dict(sub=(a, b, c), off=(ox, oy, ot), n=int(len(Kk)), diam=dk[0]))
            print("  12-sub (%d,%d,%d) off (%+.4f,%+.4f,%+.4f): 4-region cells %d diam %.4f" % (a, b, c, ox, oy, ot, len(Kk), dk[0]), flush=True)
print("WORST sub-box 4-region diameter %.4f (%.1fs)" % (worst, time.time() - t0))
