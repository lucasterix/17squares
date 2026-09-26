"""a4b-slot-exact negative controls (float falsification tests; they can only refute, never prove):
 (1) genuine configurations must never be excluded: E1 and random members of the equality family F
     (core exactly E1; 4 and 13 flush against 8 and 3 at slide coordinates u4, u13; 2 axis-parallel at
     (1/2+s2, 1/2); 9 anywhere feasible), each (a) as is (side U), (b) spread by lambda = (U+1e-4)/U about the
     origin (a genuine packing in [0,U+1e-4]^2 with core displacement <= 1e-4 <= rho), (c) contracted to side
     U - 1e-9 (near-genuine).  The poses of 2, 4, 9, 13 must lie in the kept cells of stage 1 and in the final
     bins (stage 4) of their own label.
 (2) single-square Monte Carlo: random core perturbations (sup <= rho) and random poses of one extra square;
     every feasible pose must lie in a kept stage-1 cell.  Tampered certificate (every second kept cell
     deleted) must be detected (feasible samples outside).
Usage: python negctl_family.py <tag e.g. rho0.005_L4> <rho> [nfam] [nmc]"""
import numpy as np, sys, json, time
from e1arb import SQ, CORE, U, fl
from combin import S, TH0

tag, rho = sys.argv[1], float(sys.argv[2])
NF = int(sys.argv[3]) if len(sys.argv) > 3 else 400
NMC = int(sys.argv[4]) if len(sys.argv) > 4 else 2_000_000
rng = np.random.default_rng(20260926)
Uf = fl(U)
E = np.array([[fl(SQ[i]["x"]), fl(SQ[i]["y"]), fl(SQ[i]["th"])] for i in range(17)])
TB = E[0, 2]
uB = np.array([np.cos(TB), np.sin(TB)]); vB = np.array([-np.sin(TB), np.cos(TB)])
RES = {"2": (512, 512), "13": (512, 512), "4": (512, 512), "9": (1024, 1024)}


def w(ph):
    return (np.abs(np.cos(ph)) + np.abs(np.sin(ph))) / 2


def sep(pa, pb):
    """exact SAT margin (support form) for poses pa, pb (arrays (...,3)); >= 0 iff interiors disjoint"""
    dx = pb[..., 0] - pa[..., 0]; dy = pb[..., 1] - pa[..., 1]
    ca, sa, cb, sb = np.cos(pa[..., 2]), np.sin(pa[..., 2]), np.cos(pb[..., 2]), np.sin(pb[..., 2])
    A = np.maximum(np.abs(ca * dx + sa * dy), np.abs(-sa * dx + ca * dy))
    B = np.maximum(np.abs(cb * dx + sb * dy), np.abs(-sb * dx + cb * dy))
    return np.maximum(A, B) - 0.5 - w(pb[..., 2] - pa[..., 2])


def wallm(p, L):
    ww = w(p[..., 2])
    return np.minimum.reduce([p[..., 0] - ww, p[..., 1] - ww, L - p[..., 0] - ww, L - p[..., 1] - ww])


def rep(th):
    """representative of an angle mod pi/2 in [-1, 5/8)"""
    return (th + 1.0) % (np.pi / 2) - 1.0


# ---------- stage-1 kept cells and final bins
d = np.load("cert_bb_%s.npz" % tag); L = int(d["maxlev"])
kept_sets = []
for k in range(L + 1):
    c = d["cells%d" % k][(d["st%d" % k] == 1) | (d["st%d" % k] == 3)]
    h = 8192 >> k
    kept_sets.append((h, {(int(a), int(b), int(e)) for a, b, e in zip((c[:, 0] - 32768) // h, (c[:, 2] - 32768) // h, (c[:, 4] + 65536) // h)}))
fb = np.load("final_bins_%s.npz" % tag)
bins = {s: {tuple(r) for r in fb["b" + s].tolist()} for s in ("2", "4", "9", "13")}


def in_kept(p, sets=None):
    sets = sets or kept_sets
    X, Y, T = p[0] * S, p[1] * S, rep(p[2]) * S
    for h, st in sets:
        if (int((X - 32768) // h), int((Y - 32768) // h), int((T + 65536) // h)) in st:
            return True
    return False


def in_bins(p, s):
    bxy, bt = RES[s]
    X, Y, T = p[0] * S, p[1] * S, rep(p[2]) * S
    return (int(X // bxy), int(Y // bxy), int((T - TH0) // bt)) in bins[s]


# ---------- (1) family members
def member(u4, u13, s2, p9):
    P = E.copy()
    P[4, :2] = E[8, :2] - vB + u4 * uB
    P[13, :2] = E[3, :2] - vB + u13 * uB
    P[2] = [0.5 + s2, 0.5, 0.0]
    P[9] = p9
    return P


def feasible(P, Lc, tol=1e-12):
    for i in (2, 4, 9, 13):
        if wallm(P[i], Lc) < -tol:
            return False
        for j in range(17):
            if j != i and sep(P[i], P[j]) < -tol:
                return False
    return True


t0 = time.time()
fam = [member(-0.08, -0.104, 0.0, E[9])]
assert feasible(fam[0], Uf), "E1 itself infeasible?"
tries = 0
while len(fam) < NF and tries < 200 * NF:
    tries += 1
    u13 = rng.uniform(-0.1281, -0.0569); u4 = rng.uniform(u13, -0.0568387)
    s2 = rng.uniform(0, 0.115)
    p9 = np.array([rng.uniform(1.5 + s2 - 0.01, 1.62), rng.uniform(0.5, 0.56), rng.uniform(-0.14, 0.11)])
    P = member(u4, u13, s2, p9)
    if feasible(P, Uf):
        fam.append(P)
# targeted extreme members: 13 and 4 slid up to the (4,5) limit, 2 slid far right, 9 flush on the floor
tries2 = 0; next_ = 0
while next_ < NF // 4 and tries2 < 400 * NF:
    tries2 += 1
    u13 = rng.uniform(-0.0600, -0.0569); u4 = rng.uniform(max(u13, -0.0590), -0.0568387)
    s2 = rng.uniform(0.085, 0.1113)
    p9 = np.array([rng.uniform(1.5 + s2, 1.5 + s2 + 0.004), rng.uniform(0.5, 0.503), rng.uniform(-0.01, 0.01)])
    P = member(u4, u13, s2, p9)
    if feasible(P, Uf):
        fam.append(P); next_ += 1
lam = (Uf + 1e-4) / Uf; lam2 = (Uf - 1e-9) / Uf
bad = {"kept": 0, "bins": 0}; nconf = 0; maxdisp = 0.0; worst = []
for P in fam:
    Qc = P * [lam2, lam2, 1]                       # contracted to side U - 1e-9, then pushed back inside the walls
    wq = w(Qc[:, 2])
    Qc[:, 0] = np.clip(Qc[:, 0], wq, Uf - 1e-9 - wq); Qc[:, 1] = np.clip(Qc[:, 1], wq, Uf - 1e-9 - wq)
    for (Q, Lc, genuine) in ((P, Uf, True), (P * [lam, lam, 1], Uf + 1e-4, True), (Qc, Uf - 1e-9, False)):
        if not genuine:
            assert wallm(Q, Lc).min() >= -1e-15 and min(sep(Q[i], Q[j]) for i in range(17) for j in range(i + 1, 17)) > -1e-8
        if genuine:
            assert feasible(Q, Lc, 1e-11) and all(sep(Q[i], Q[j]) >= -1e-11 for i in CORE for j in CORE if i < j)
        disp = np.abs(Q[CORE, :2] - E[CORE, :2]).max(); maxdisp = max(maxdisp, disp)
        assert disp <= rho
        nconf += 1
        for s in ("2", "4", "9", "13"):
            p = Q[int(s)]
            if not in_kept(p):
                bad["kept"] += 1; worst.append(("kept", s, p.tolist()))
            if not in_bins(p, s):
                bad["bins"] += 1; worst.append(("bins", s, p.tolist()))
fam_s2max = max(P[2, 0] - 0.5 for P in fam)
print("    targeted extreme members %d (tries %d)" % (next_, tries2))
print("(1) family members %d (tries %d), configurations %d (as is / spread to U+1e-4 / contracted to U-1e-9), max core displacement %.2e"
      % (len(fam), tries, nconf, maxdisp))
print("    s2 max sampled %.4f ; poses outside kept cells: %d ; outside final bins of own label: %d" % (fam_s2max, bad["kept"], bad["bins"]))
ok1 = bad["kept"] == 0 and bad["bins"] == 0

# ---------- (2) single-square Monte Carlo against perturbed cores
Lc = Uf + 1e-4
boxes = [((0.5, 2.5), (0.5, 1.55)), ((2.45, 3.25), (1.4, 2.2))]
nfeas = 0; nout = 0; nout_t = 0
half_sets = [(h, {c for n, c in enumerate(sorted(st)) if n % 2 == 0}) for h, st in kept_sets]
B = 200_000
for rep_ in range(NMC // B):
    bx = boxes[rep_ % 2]
    p = np.stack([rng.uniform(*bx[0], B), rng.uniform(*bx[1], B), rng.uniform(-1, 0.625, B)], 1)
    ok = wallm(p, Lc) >= 0
    for i in CORE:
        pc = E[i] + rng.uniform(-rho, rho, (B, 3))
        ok &= sep(p, pc) >= 0
    idx = np.nonzero(ok)[0]
    nfeas += len(idx)
    for n in idx:
        if not in_kept(p[n]):
            nout += 1
        if not in_kept(p[n], half_sets):
            nout_t += 1
print("(2) MC samples %d, feasible %d, feasible outside kept cells %d ; TAMPERED certificate (every 2nd kept cell deleted): %d outside"
      % (NMC, nfeas, nout, nout_t))
ok2 = nout == 0 and nout_t > 0 and nfeas > 0
res = dict(tag=tag, rho=rho, family_members=len(fam), configurations=nconf, outside_kept=bad["kept"], outside_bins=bad["bins"],
           mc_samples=NMC, mc_feasible=nfeas, mc_outside=nout, mc_tampered_outside=nout_t, worst=worst[:10],
           PASS=bool(ok1 and ok2), seconds=round(time.time() - t0, 1))
json.dump(res, open("negctl_family_%s.json" % tag, "w"), indent=1)
print("RESULT", "PASS" if ok1 and ok2 else "FAIL", "(%.1fs)" % (time.time() - t0))
sys.exit(0 if ok1 and ok2 else 1)
