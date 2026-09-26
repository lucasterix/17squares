"""p2-s12b-types negative control for stage 1: copy cert_bb_<tag>.npz and mark the kept leaf cell that contains the E1
pose of square 13 (a genuine feasible pose) as EXCLUDED with witness core square 3.  Both checkers must reject.
Writes data/cert_bb_<tag>_TAMPERBB.npz (and a copy of the slot certificate under the same tag)."""
import numpy as np, sys, shutil, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "inputs"))
from e1arb import SQ, fl
DATA = os.path.join(HERE, "..", "data")
tag = sys.argv[1]
d = dict(np.load(os.path.join(DATA, "cert_bb_%s.npz" % tag)))
S = 65536
p = (fl(SQ[13]["x"]) * S, fl(SQ[13]["y"]) * S, (fl(SQ[13]["th"]) - np.pi / 2) * S)
done = False
for lev in range(int(d["maxlev"]) + 1):
    cells, st = d["cells%d" % lev], d["st%d" % lev].copy()
    m = np.nonzero((cells[:, 0] <= p[0]) & (p[0] <= cells[:, 1]) & (cells[:, 2] <= p[1]) & (p[1] <= cells[:, 3])
                   & (cells[:, 4] <= p[2]) & (p[2] <= cells[:, 5]) & ((st == 1) | (st == 3)))[0]
    if len(m):
        st[m[0]] = 0; w = d["wit%d" % lev].copy(); w[m[0]] = 3
        d["st%d" % lev] = st; d["wit%d" % lev] = w; done = True
        print("level", lev, "cell", cells[m[0]].tolist(), "marked excluded by core 3")
        break
assert done
np.savez_compressed(os.path.join(DATA, "cert_bb_%s_TAMPERBB.npz" % tag), **d)
shutil.copyfile(os.path.join(DATA, "cert_slot_%s.npz" % tag), os.path.join(DATA, "cert_slot_%s_TAMPERBB.npz" % tag))
