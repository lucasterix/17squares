"""a4b-slot-exact: joint Monte Carlo falsification test of stages 1-4 (float; can only refute).
For NC random core perturbations (every core square moved by an independent uniform sup-perturbation <= rho,
container side U+1e-4): sample poses of the four non-core squares in generous boxes, keep those feasible against
the perturbed core and the container, then random 4-tuples (2, 9, 13, 4) that are pairwise feasible.  Every
square of every feasible tuple must lie in the final bins of its label.  Tampered control: with every second
final bin deleted, violations must be found.
Usage: python negctl_joint.py <tag> <rho> [ncore] [nsample]"""
import numpy as np, sys, json, time
from e1arb import SQ, CORE, U, fl
from combin import S, TH0

tag, rho = sys.argv[1], float(sys.argv[2])
NC = int(sys.argv[3]) if len(sys.argv) > 3 else 20
NS = int(sys.argv[4]) if len(sys.argv) > 4 else 400_000
rng = np.random.default_rng(7)
Uf = fl(U); Lc = Uf + 1e-4
E = np.array([[fl(SQ[i]["x"]), fl(SQ[i]["y"]), fl(SQ[i]["th"])] for i in range(17)])
RES = {"2": (512, 512), "13": (512, 512), "4": (512, 512), "9": (1024, 1024)}
BOX = {"2": ((0.5, 1.25), (0.5, 0.56), (-0.1, 0.1)), "9": ((1.4, 2.25), (0.5, 1.0), (-1.0, 0.625)),
       "13": ((2.15, 2.47), (1.15, 1.52), (-0.87, -0.52)), "4": ((2.5, 3.22), (1.45, 2.16), (-1.0, -0.3))}


def w(ph):
    return (np.abs(np.cos(ph)) + np.abs(np.sin(ph))) / 2


def sep(pa, pb):
    dx = pb[..., 0] - pa[..., 0]; dy = pb[..., 1] - pa[..., 1]
    ca, sa, cb, sb = np.cos(pa[..., 2]), np.sin(pa[..., 2]), np.cos(pb[..., 2]), np.sin(pb[..., 2])
    A = np.maximum(np.abs(ca * dx + sa * dy), np.abs(-sa * dx + ca * dy))
    B = np.maximum(np.abs(cb * dx + sb * dy), np.abs(-sb * dx + cb * dy))
    return np.maximum(A, B) - 0.5 - w(pb[..., 2] - pa[..., 2])


def wallm(p):
    ww = w(p[..., 2])
    return np.minimum.reduce([p[..., 0] - ww, p[..., 1] - ww, Lc - p[..., 0] - ww, Lc - p[..., 1] - ww])


fb = np.load("final_bins_%s.npz" % tag)
enc = lambda i, j, k: (i << 42) | (j << 21) | k
bins = {}; binsT = {}
for s in RES:
    B = fb["b" + s]
    e = np.sort(enc(B[:, 0], B[:, 1], B[:, 2]))
    bins[s] = e; binsT[s] = e[::2]


def inb(P, s, table):
    bxy, bt = RES[s]
    i = np.floor(P[:, 0] * S / bxy).astype(np.int64); j = np.floor(P[:, 1] * S / bxy).astype(np.int64)
    k = np.floor((P[:, 2] * S - TH0) / bt).astype(np.int64)
    e = enc(i, j, k); p = np.searchsorted(table, e)
    return (p < len(table)) & (table[np.minimum(p, len(table) - 1)] == e)


t0 = time.time()
ntup = 0; nbad = 0; nbadT = 0; nfe = {s: 0 for s in RES}
for c in range(NC):
    # core perturbation: uniform in the rho-box, except that the squares bounding the slots (6, 3, 8, 12, 16, 5)
    # are moved AWAY from the non-core squares (random length <= rho per coordinate), which creates room
    core = E[CORE] + rng.uniform(-rho, rho, (len(CORE), 3))
    TBf = E[0, 2]; vBf = np.array([-np.sin(TBf), np.cos(TBf)]); uBf = np.array([np.cos(TBf), np.sin(TBf)])
    away = {6: np.array([0.0, 1.0]), 3: vBf, 8: vBf, 12: np.array([1.0, 0.0]), 16: -vBf, 5: uBf}
    for i, dvec in away.items():
        k = CORE.index(i); t = rng.uniform(0, 1)
        core[k, :2] = E[i, :2] + t * rho * dvec / np.abs(dvec).max()
    feas = {}
    for s in BOX:
        if s in ("13", "4"):
            H = 3 if s == "13" else 8
            u = rng.uniform(-0.2, -0.02, NS); nu = rng.uniform(-0.02, 0.06, NS); ph = rng.uniform(-0.2, 0.2, NS)
            xy = E[H, :2][None] - (1 + nu)[:, None] * vBf[None] + u[:, None] * uBf[None]
            P = np.concatenate([xy, (TBf - np.pi / 2 + ph)[:, None]], 1)
        elif s == "2":
            P = np.stack([rng.uniform(0.5, 0.8, NS), rng.uniform(0.5, 0.53, NS), rng.uniform(-0.05, 0.05, NS)], 1)
        else:
            P = np.stack([rng.uniform(1.49, 1.72, NS), rng.uniform(0.5, 0.62, NS), rng.uniform(-0.25, 0.25, NS)], 1)
        ok = wallm(P) >= 0
        for q in core:
            ok &= sep(P, np.broadcast_to(q, P.shape)) >= 0
        feas[s] = P[ok]; nfe[s] += int(ok.sum())
    if min(len(v) for v in feas.values()) == 0:
        continue
    T = 2_000_000
    # sequential conditioning along the path 13 - 4, 13 - 9, 9 - 2 (all six pairs are tested)
    Q = {"13": feas["13"][rng.integers(0, len(feas["13"]), T)], "4": feas["4"][rng.integers(0, len(feas["4"]), T)]}
    m = sep(Q["13"], Q["4"]) >= 0
    Q = {k: v[m] for k, v in Q.items()}
    Q["9"] = feas["9"][rng.integers(0, len(feas["9"]), len(Q["13"]))]
    m = (sep(Q["9"], Q["13"]) >= 0) & (sep(Q["9"], Q["4"]) >= 0)
    Q = {k: v[m] for k, v in Q.items()}
    Q["2"] = feas["2"][rng.integers(0, len(feas["2"]), len(Q["13"]))]
    ok = np.ones(len(Q["2"]), bool)
    for a, b in (("2", "9"), ("9", "13"), ("13", "4"), ("2", "13"), ("2", "4"), ("9", "4")):
        ok &= sep(Q[a], Q[b]) >= 0
    n = int(ok.sum()); ntup += n
    for s in Q:
        nbad += int((~inb(Q[s][ok], s, bins[s])).sum())
        nbadT += int((~inb(Q[s][ok], s, binsT[s])).sum())
print("core perturbations %d; single-square feasible samples %s; feasible 4-tuples %d; poses outside final bins %d; "
      "TAMPERED (every 2nd final bin deleted): %d outside" % (NC, nfe, ntup, nbad, nbadT))
ok = ntup > 0 and nbad == 0 and nbadT > 0
json.dump(dict(tag=tag, rho=rho, core_perturbations=NC, single_feasible=nfe, tuples=ntup, outside=nbad, tampered_outside=nbadT,
               PASS=bool(ok), seconds=round(time.time() - t0, 1)), open("negctl_joint_%s.json" % tag, "w"), indent=1)
print("RESULT", "PASS" if ok else "FAIL", "(%.1fs)" % (time.time() - t0))
sys.exit(0 if ok else 1)
