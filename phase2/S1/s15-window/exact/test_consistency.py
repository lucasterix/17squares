"""Unit test: generator overlap tests (arb, relative coordinates) versus the independent FLOAT model
(float/model_float.py) on random tiny boxes in the window.  For every obstacle:
  FLOAT gap > +1e-7  and generator certifies overlap  -> RIGOR ERROR (count must be 0)
  FLOAT gap < -1e-6  and generator does not certify   -> completeness miss (should be ~0 for tiny boxes)
Also compares the container test and the W test (W certificate true => FLOAT margin < 0 must hold).
Exit code 0 iff no rigor error."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'float'))
import model_float as mf
import gen_window as g
from flint import arb

rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
NS = int(sys.argv[2]) if len(sys.argv) > 2 else 4000
eps = 1e-10
err = 0; miss = {}; tested = {}; wcert = 0; werr = 0
for it in range(NS):
    th = rng.uniform(0.45, 0.65)
    Sig = mf.Sigma(th)
    a, b, d = np.sort(rng.uniform(0, Sig, 3))
    if rng.random() < 0.3:
        # concentrate near the pocket
        phi = rng.normal(0.55, 0.15); cx = rng.normal(1.4, 0.2); cy = rng.normal(3.42, 0.2)
    else:
        phi = rng.uniform(0, np.pi/2); cx = rng.uniform(0.5, 4.2); cy = rng.uniform(0.5, 4.2)
    phi = float(np.clip(phi, 0.0, 1.5)); cx = float(np.clip(cx, 0.5, 4.19)); cy = float(np.clip(cy, 0.5, 4.19))
    m, parts, p = mf.margin(th, np.array([phi]), np.array([cx]), np.array([cy]), a, b, d, detail=True)
    box = ((th, th + eps), (phi, phi + eps), (cx, cx + eps), (cy, cy + eps))
    dd = g.theta_data(th, th + eps)
    P = g.pose_data(box, dd)
    sa, sb, sd = g.I(a, a + eps), g.I(b, b + eps), g.I(d, d + eps)
    gen = {
        'C': g.container_out(P, dd),
        'O1': g.ov_O1(P, dd),
        'O15': g.ov_O15(P, dd, g.yq_gen(dd, sa)),
        'O10': g.ov_O10(P, dd, g.xr_cl(dd, sd)),
        'H3': g.ov_H(P, sa, P.Rv3),
        'H8': g.ov_H(P, 1 + sb, P.Rv8),
        'H0': g.ov_H(P, 2 + sd, P.Rv0),
        'BL': g.ov_uv(P, sa - g.HALF - P.Ru - g.BIGT, sa - g.HALF - P.Ru, arb(-2), arb(2)),
        'BH': g.ov_uv(P, 2 + sd + g.HALF - P.Ru, 2 + sd + g.HALF - P.Ru + g.BIGT, arb(-2), arb(2)),
    }
    for k, v in gen.items():
        fg = float(np.asarray(parts[k]).ravel()[0])
        tested[k] = tested.get(k, 0) + 1
        if v and fg > 1e-7:
            err += 1
            print("RIGOR ERROR", k, th, phi, cx, cy, a, b, d, "float gap", fg)
        if (not v) and fg < -1e-6:
            miss[k] = miss.get(k, 0) + 1
    if g.w_cell(P, dd, sa, sb, sd):
        wcert += 1
        if float(m[0]) > 1e-7:
            werr += 1
            print("W RIGOR ERROR", th, phi, cx, cy, a, b, d, "float margin", float(m[0]))
print("tested", tested)
print("misses (float gap < -1e-6 but not certified):", miss)
print("W certified:", wcert, " W rigor errors:", werr, " rigor errors:", err)
sys.exit(0 if (err == 0 and werr == 0) else 1)
