"""Unit test of the CHECKER's geometry (check_window.py: claim_ok, w_rel, container) against the independent FLOAT
model on random tiny boxes in the window (like test_consistency.py for the generator):
  FLOAT gap > +1e-7 but the checker certifies overlap  -> RIGOR ERROR (must be 0)
  FLOAT gap < -1e-6 but the checker does not certify    -> miss (should be ~0 for tiny boxes)
  W certified but FLOAT margin > 1e-7                   -> RIGOR ERROR (must be 0)
Usage: python test_checker_consistency.py [seed] [n] [perturb]"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'float'))
import model_float as mf
import check_window as cw

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 0
NS = int(sys.argv[2]) if len(sys.argv) > 2 else 4000
pz = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
mf.PZ = pz; cw.PZ[0] = pz
rng = np.random.default_rng(seed)
eps = 1e-10
th = rng.uniform(0.45, 0.65, NS)
Sig = np.array([mf.Sigma(t) for t in th])
abd = np.sort(rng.uniform(0, 1, (NS, 3)), axis=1)*Sig[:, None]
near = rng.random(NS) < 0.4
phi = np.where(near, rng.normal(0.55, 0.15, NS), rng.uniform(0, np.pi/2, NS)).clip(0.0, 1.5)
cx = np.where(near, rng.normal(1.4, 0.2, NS), rng.uniform(0.5, 4.2, NS)).clip(0.5, 4.19)
cy = np.where(near, rng.normal(3.42, 0.2, NS), rng.uniform(0.5, 4.2, NS)).clip(0.5, 4.19)
B = np.stack([np.stack([th, th + eps], 1), np.stack([phi, phi + eps], 1), np.stack([cx, cx + eps], 1),
              np.stack([cy, cy + eps], 1)], 1)
T = cw.theta_data(B[:, 0, 0], B[:, 0, 1])
Pp = cw.pose_rel(B, T)
idx = np.arange(NS)
A = (abd[:, 0], abd[:, 0] + eps); Bb = (abd[:, 1], abd[:, 1] + eps); Dd = (abd[:, 2], abd[:, 2] + eps)
d = cw.ddict(T, idx, a=A, b=Bb, dsl=Dd)
res = {}
res['C'] = cw.v2.container_out(B, d, (Pp['cp'], Pp['sp'], Pp['cx'], Pp['cy']))
for nm, sl in (('O1', None), ('O15', A), ('O10', Dd), ('H3', A), ('H8', Bb), ('H0', Dd), ('BL', A), ('BH', Dd)):
    res[nm] = cw.claim_ok(nm, Pp, d, sl)
W = cw.w_rel(Pp, d, Bb)
err = 0; miss = {}; werr = 0
for q in range(NS):
    m, parts, p = mf.margin(th[q], np.array([phi[q]]), np.array([cx[q]]), np.array([cy[q]]), abd[q, 0], abd[q, 1],
                            abd[q, 2], detail=True)
    for nm in res:
        fg = float(np.asarray(parts[nm]).ravel()[0])
        if res[nm][q] and fg > 1e-7:
            err += 1; print("RIGOR ERROR", nm, th[q], phi[q], cx[q], cy[q], abd[q], fg)
        if (not res[nm][q]) and fg < -1e-6:
            miss[nm] = miss.get(nm, 0) + 1
    if W[q] and float(m[0]) > 1e-7:
        werr += 1; print("W RIGOR ERROR", th[q], phi[q], cx[q], cy[q], abd[q], float(m[0]))
print(f"perturb {pz}: samples {NS}; certified counts", {k: int(v.sum()) for k, v in res.items()}, "W", int(W.sum()))
print("misses:", miss, " rigor errors:", err, " W rigor errors:", werr)
sys.exit(0 if (err == 0 and werr == 0) else 1)
