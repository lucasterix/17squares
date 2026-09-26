"""FLOAT: alternative 4-region / pocket split  in4 = (uB.c > us) & (y > 27/20)  (c = cell centre).
Reports 4-region hull diameter and a4b pocket-cluster test.  Usage: explore_split.py rho lev us1,us2,..."""
import sys, time
import numpy as np
sys.path.insert(0, "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12b-types/inputs")
sys.path.insert(0, "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12b-types/code")
import combin, fsearch as F
from e1arb import SQ, fl
rho = float(sys.argv[1]); lev = int(sys.argv[2])
K = np.load("/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12b-types/data/explore_K_r%g_L%d.npy" % (rho, lev))
tb = fl(SQ[0]["th"]); ub = np.array([np.cos(tb), np.sin(tb)])
cx = (K[:, 0] + K[:, 1]) / (2 * 65536.0); cy = (K[:, 2] + K[:, 3]) / (2 * 65536.0)
u = ub[0] * cx + ub[1] * cy
for us in [float(v) for v in sys.argv[3].split(",")]:
    in4 = (u > us) & (cy > 1.35)
    K4, KP = K[in4], K[~in4]
    d4 = F.hull_diam(K4)
    occ = combin.grid_cover(KP)
    okc, comps, info = combin.clusters(occ)
    print("us %.3f: 4-region %d cells hull diam %.4f (%s -> %s) ; pocket clusters %s %s" % (us, len(K4), d4[0], np.round(d4[1], 3), np.round(d4[2], 3), okc, info), flush=True)
