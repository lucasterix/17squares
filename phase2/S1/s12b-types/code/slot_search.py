"""p2-s12b-types LAYER 1: SLOT-CONFINEMENT search at radius rho (float; proposes decisions only).

Stage 1  single-square exclusion tree (fsearch.classify, a4b enclosures) over x,y in [1/2,17/4], theta in [-1,5/8),
         core squares in their rho boxes about E1, container [0, Lmax], Lmax = U + dL.
Stage 2  4-region (combin2: 16 cx + 19 cy > 71 and cy > 27/20) exact hull diameter < 1.
Stage 3  pocket clusters (a4b far-graph triangles, exactly 3 components, no inner edge).
Stage 4  arc consistency on the path 4-13-9-2 with octree witnesses (fslot.step, a4b logic).
Outputs (in the data dir): cert_bb_<tag>.npz, cert_slot_<tag>.npz (same layout as a4b).
Usage: slot_search.py <rho e.g. 3/100> <maxlev> <dL e.g. 1/1000> <tag> [--drop i] [--no-arc]
Env TAMPER_CONST=1: drop the rotation and Lipschitz terms (INVALID enclosure; negative control only)."""
import sys, os, time
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "inputs"))
from e1arb import SQ, CORE, U, fl
import combin2
import fsearch as F

rho = float(Fraction(sys.argv[1])); maxlev = int(sys.argv[2]); dL = float(Fraction(sys.argv[3])); tag = sys.argv[4]
drop = int(sys.argv[sys.argv.index("--drop") + 1]) if "--drop" in sys.argv else -1
NOARC = "--no-arc" in sys.argv
TC = os.environ.get("TAMPER_CONST")
if TC:
    F.LIP = 0.0; F.ROT = 0.0   # INVALID enclosure (negative control): Lipschitz and rotation terms dropped
DATA = os.path.join(HERE, "..", "data")
Lmax = fl(U) + dL
t00 = time.time()
CB = []
for i in CORE:
    if i == drop:
        continue
    CB.append((i, fl(SQ[i]["x"]), fl(SQ[i]["y"]), fl(SQ[i]["th"]), rho, rho, rho))
levels = F.run_tree(F.root_cells(), CB, Lmax, maxlev, verbose=True, t0=t00)
np.savez_compressed(os.path.join(DATA, "cert_bb_%s.npz" % tag), rho=sys.argv[1], maxlev=maxlev, dL=sys.argv[3], drop=drop,
                    **{"cells%d" % k: l[0] for k, l in enumerate(levels)},
                    **{"st%d" % k: l[1] for k, l in enumerate(levels)},
                    **{"wit%d" % k: l[2] for k, l in enumerate(levels)})
K = F.kept_of(levels)
K4, KP = combin2.split_regions(K)
ok4, d4, nh = combin2.hull_diam_ok(K4)
occ = combin2.grid_cover(KP)
okc, comps, info = combin2.clusters(occ)
print("kept %d ; 4-region %d cells, exact hull diameter %.5f (%d hull vertices) ok=%s ; pocket %d cells, clusters ok=%s %s (%.1fs)" % (
    len(K), len(K4), d4, nh, ok4, len(KP), okc, info, time.time() - t00), flush=True)
if not (ok4 and okc):
    print("CAPACITY/CLUSTER FAIL"); sys.exit(1)
if NOARC:
    sys.exit(0)
import fslot
cand = {"2": combin2.candidates(KP, occ, comps[0]), "9": combin2.candidates(KP, occ, comps[1]),
        "13": combin2.candidates(KP, occ, comps[2]), "4": K4}
RES = {"2": (512, 512), "13": (512, 512), "4": (512, 512), "9": (1024, 1024)}
BINS = {s: combin2.to_bins(cand[s], *RES[s]) for s in cand}
fslot.BINS = BINS; fslot.RES = RES
print("bins:", {s: len(b) for s, b in BINS.items()}, "(%.1fs)" % (time.time() - t00), flush=True)
chain = [("4", "13"), ("13", "4"), ("13", "9"), ("9", "13"), ("9", "2"), ("2", "9")]
steps = []
for it in range(1, 9):
    changed = False
    for a, b in chain:
        removed, wa, wl, wk = fslot.step(a, b)
        if removed.any():
            changed = True
            newidx = -np.ones(len(BINS[a]), np.int64); newidx[np.nonzero(removed)[0]] = np.arange(removed.sum())
            steps.append(dict(a=a, b=b, rem=BINS[a][removed], wa=newidx[wa], wl=wl, wk=wk))
            BINS[a] = BINS[a][~removed]
            fslot.BINS = BINS
        print("iter %d step %s<-%s: removed %d, witnesses %d; sizes %s (%.1fs)" % (it, a, b, removed.sum(), len(wa),
              {s: len(v) for s, v in BINS.items()}, time.time() - t00), flush=True)
    if not changed:
        break
out = {"nsteps": len(steps), "rho": sys.argv[1]}
for k, s_ in enumerate(steps):
    out["a%d" % k] = s_["a"]; out["b%d" % k] = s_["b"]; out["rem%d" % k] = s_["rem"]
    out["wa%d" % k] = s_["wa"]; out["wl%d" % k] = s_["wl"]; out["wk%d" % k] = s_["wk"]
for s_ in BINS:
    out["final_" + s_] = BINS[s_]
np.savez_compressed(os.path.join(DATA, "cert_slot_%s.npz" % tag), **out)
for s_ in ("2", "9", "13", "4"):
    Bx = combin2.bin_boxes(BINS[s_], 0, *RES[s_]) / combin2.S
    print(s_, len(Bx), "x [%.4f,%.4f] y [%.4f,%.4f] th [%.4f,%.4f] deg" % (Bx[:, 0].min(), Bx[:, 1].max(), Bx[:, 2].min(), Bx[:, 3].max(),
          np.degrees(Bx[:, 4].min()), np.degrees(Bx[:, 5].max())))
print("done (%.1fs) -> cert_slot_%s.npz" % (time.time() - t00, tag))
