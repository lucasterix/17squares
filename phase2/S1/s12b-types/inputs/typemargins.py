"""p2-s1-scout deliverable (5): margins of the type conditions over genuine packings (FLOAT).

For each target (a smooth 'margin' m(X), >= 0 while the type condition holds) and each delta, minimise m over
GENUINE packings with core chart distance |z|_inf <= delta (identity labelling) and side L <= U + LHI
(default 0.01).  The failure radius of a condition is the smallest delta at which min m < 0.
Targets:
  vf:o:m:q:k   vertex-in-face margin of E1 contact row pair:o:m:q:k: 1/2 - s*t_{o,m}.(P_{q,k} - C_o), s = sign at
               E1 (the contact vertex stays inside the face; = SAT branch validity / (VQ),(VR),(BV) of B3)
  nt:o:m:q     non-tight line value  -G_{o,m}(q) = -min_k [n_{o,m}.(P_{q,k}-C_o) - 1/2]  (>= 0: that line does NOT
               separate; A4 Lemma 6.1 form "only E1-tight lines separate")
  strut4 / strut13 : A4 Lemma 4.1 case-A slack  1/2 - |beta| - tan(|phi|/2)
  shelf        : A4 Lemma 5.1 slack (cos phi2 - |sin phi2|)/2 - |x(M6) - x2|
  x2hi         : 0.75 - x2 (A4 Cor 5.2 sufficient range),  th2 : 0.1 - |phi2|
  bandlo/bandhi: P7a band margins  min_k u3.(P7k - C3) + 1/2  and  min_k u0.(C0 - P7k) + 1/2
  p15 : (P15) y15-1/2 - max{y in S3, x<=1} (S15 above S3 in the column; positive part only matters if S3 in column)
Output JSON lines to ../data/typemargins.jsonl.
Usage: typemargins.py <targets comma> <deltas comma> <nstart> <seed> [LHI]
"""
import sys, os, json, time
import numpy as np
from scipy.optimize import minimize
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from a5_model import E1, U, CORE, NONCORE, verts, rot, N0, EPS, angdiff, check_packing, chart_z
from a5_break import unpack, select_lines, build, core_bounds, NV, v_of

J = np.array([[0.0, -1.0], [1.0, 0.0]])


def face_frame(X, o, m):
    n = rot(X[o, 2]) @ N0[m]
    return n, J @ n


def vf_fun(o, m, q, k):
    n0, t0 = face_frame(E1, o, m)
    s = np.sign(t0 @ (verts(E1, q)[k] - E1[o, :2]))
    s = 1.0 if s == 0 else s

    def f(X):
        n, t = face_frame(X, o, m)
        return 0.5 - s * (t @ (verts(X, q)[k] - X[o, :2]))
    return f


def nt_vertex_vals(X, o, m, q):
    n, _ = face_frame(X, o, m)
    V = verts(X, q)
    return (V - X[o, :2]) @ n - 0.5


def strut(X, S, H, K):
    phi = angdiff(X[S, 2], X[H, 2])
    thS = X[H, 2] + phi
    uS = np.array([np.cos(thS), np.sin(thS)])
    beta = uS @ (verts(X, K)[1] - X[S, :2])
    return 0.5 - abs(beta) - np.tan(abs(phi) / 2)


def shelf(X):
    phi2 = angdiff(X[2, 2], 0.0)
    M6x = X[6, 0] + 0.5 * np.sin(X[6, 2])
    return 0.5 * (np.cos(phi2) - abs(np.sin(phi2))) - abs(M6x - X[2, 0])


def band(X, lo=True):
    V7 = verts(X, 7)
    if lo:
        u3 = np.array([np.cos(X[3, 2]), np.sin(X[3, 2])])
        return np.min((V7 - X[3, :2]) @ u3) + 0.5
    u0 = np.array([np.cos(X[0, 2]), np.sin(X[0, 2])])
    return np.min((X[0, :2] - V7) @ u0) + 0.5


def p15(X):
    # smooth proxy: top of S3's part in the column is attained at the vertex of S3 with smallest x (vertex 1 of 3
    # at E1 is the leftmost); (P15) margin = y15 - 1/2 - y(leftmost vertex of 3) when that vertex has x < 1
    V3 = verts(X, 3)
    kk = int(np.argmin(V3[:, 0]))
    return X[15, 1] - 0.5 - V3[kk, 1]


def target(name):
    f = name.split(":")
    if f[0] == "vf":
        return vf_fun(*map(int, f[1:])), None
    if f[0] == "nt":
        o, m, q = map(int, f[1:])
        return None, (o, m, q)
    return {"strut4": lambda X: strut(X, 4, 8, 16), "strut13": lambda X: strut(X, 13, 3, 12), "shelf": shelf,
            "x2hi": lambda X: 0.75 - X[2, 0], "th2": lambda X: 0.1 - abs(angdiff(X[2, 2], 0.0)),
            "bandlo": lambda X: band(X, True), "bandhi": lambda X: band(X, False), "p15": p15}[name], None


def grad_start(fX, rng, delta):
    """core perturbation that decreases fX to first order (finite differences) + noise"""
    X0 = E1.copy()
    base = fX(X0)
    g = np.zeros((17, 3))
    for i in CORE:
        for c in range(3):
            Xp = X0.copy(); Xp[i, c] += 1e-6
            g[i, c] = (fX(Xp) - base) / 1e-6
    X = E1.copy()
    for i in CORE:
        X[i] -= delta * np.sign(g[i]) * rng.uniform(0.3, 1.0, 3)
    return X


def run(name, delta, nstart, rng, LHI=0.01):
    fX, nt = target(name)
    bnds = core_bounds(delta, L_hi=U + LHI)
    lo = np.array([b[0] for b in bnds]); hi = np.array([b[1] for b in bnds])
    best = None
    for s in range(nstart):
        if nt is None and s % 2 == 0:
            X = grad_start(fX, rng, delta)
        else:
            X = E1.copy()
            for i in CORE:
                X[i] += rng.uniform(-delta, delta, 3)
        for i in NONCORE:
            X[i, :2] += rng.uniform(-0.02, 0.02, 2)
        v = np.clip(v_of(X, U + LHI), lo, hi)
        active = list(range(17))
        if nt is not None:
            o, m, q = nt
            ve = np.append(v, -0.1)
            bx = bnds + [(-1.0, 1.0)]
            for rd in range(3):
                Xc, L = unpack(ve[:NV])
                rows = select_lines(Xc, active)
                cons, jac = build(rows, active)
                c1 = {"type": "ineq", "fun": lambda w, cons=cons: cons(w[:NV]),
                      "jac": lambda w, jac=jac: np.hstack([jac(w[:NV]), np.zeros((jac(w[:NV]).shape[0], 1))])}
                c2 = {"type": "ineq", "fun": lambda w: nt_vertex_vals(unpack(w[:NV])[0], o, m, q) - w[NV]}
                res = minimize(lambda w: -w[NV], ve, jac=lambda w: np.append(np.zeros(NV), -1.0), bounds=bx,
                               constraints=[c1, c2], method="SLSQP", options={"maxiter": 300, "ftol": 1e-13})
                ve = res.x
            v = ve[:NV]
            Xs, L = unpack(v)
            val = -float(np.min(nt_vertex_vals(Xs, o, m, q)))
        else:
            for rd in range(3):
                Xc, L = unpack(v)
                rows = select_lines(Xc, active)
                cons, jac = build(rows, active)
                res = minimize(lambda w: fX(unpack(w)[0]), v, bounds=bnds,
                               constraints=[{"type": "ineq", "fun": cons, "jac": jac}],
                               method="SLSQP", options={"maxiter": 300, "ftol": 1e-13})
                v = res.x
            Xs, L = unpack(v)
            val = float(fX(Xs))
        ok, wp, ww = check_packing(Xs, L, tol=1e-9)
        dz = float(np.abs(chart_z(Xs)).max())
        if ok and dz <= delta + 1e-9 and L <= U + LHI + 1e-12:
            if best is None or val < best["value"]:
                best = dict(target=name, delta=delta, value=val, L_minus_U=float(L - U), dz=dz,
                            X=Xs.tolist(), L=float(L))
    return best


if __name__ == "__main__":
    names = sys.argv[1].split(",")
    deltas = [float(d) for d in sys.argv[2].split(",")]
    nstart, seed = int(sys.argv[3]), int(sys.argv[4])
    LHI = float(sys.argv[5]) if len(sys.argv) > 5 else 0.01
    rng = np.random.default_rng(seed)
    t0 = time.process_time()
    for nm in names:
        fX, nt = target(nm)
        e1val = (-float(np.min(nt_vertex_vals(E1, *nt))) if nt else float(fX(E1)))
        for d in deltas:
            b = run(nm, d, nstart, rng, LHI)
            rec = dict(target=nm, delta=d, E1_value=e1val, LHI=LHI, nstart=nstart,
                       min_value=(b["value"] if b else None), L_minus_U=(b["L_minus_U"] if b else None),
                       dz=(b["dz"] if b else None), X=(b["X"] if b else None), cpu=time.process_time() - t0)
            with open("../data/typemargins.jsonl", "a") as fh:
                fh.write(json.dumps(rec) + "\n")
            print("%-16s delta %.3f  E1 %.4f  min %s  (L-U %s, dz %s)  cpu %.0fs" % (
                nm, d, e1val, "%.5f" % b["value"] if b else "none", "%.2e" % b["L_minus_U"] if b else "-",
                "%.4f" % b["dz"] if b else "-", time.process_time() - t0), flush=True)
