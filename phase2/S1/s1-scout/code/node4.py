"""p2-s1-scout (S1.2/S1.3 design test, FLOAT): square 4 carried as chart variables (x4, y4, phi4) instead of the
STRUT row.  Rows: representative branch of each first-order class, with 'strut:8:3:16:1' replaced by the contact rows
pair:8:3:4:0, pair:8:3:4:1 (4 beyond 8's edge 3), pair:4:3:16:1 (16's vertex 1 beyond 4's edge 3) and the near-contact
rows pair:5:2:4:0, pair:5:2:4:3 (gap 0.023 at E1).  Square 4's coordinates get the fixed a-priori range B4 (slot
confinement), i.e. beta = B4/D initially (bootstrapped like fibre coordinates).
Hessian bounds: arb bounds x HINF for the chart rows (embedded 39 -> 42), generic pair-row abs bounds x HINF for the new
rows (theta_o^2: |C_q - C_o| + 0.75, theta_q^2 and theta_o theta_q: 0.7072, theta_o x (x, y of o and q): 1).
Modes: node <p0 comma> <D> <h> <classes|all>   (closure = no packing with side <= U in the node)
       central <D> <h> <classes|all>           (bootstrap; reports the final core-fibre bound max beta*D)"""
import sys, os, json, time
import numpy as np
from scipy.optimize import linprog
sys.dont_write_bytecode = True
from chartfloat import CLASS_LIST, BRANCHES, VAR, VIDX
import fbootstrap as FB
from hybrid import row_val
from a5_model import E1

HINF = float(os.environ.get("HINF", "1.05"))
B4 = float(os.environ.get("B4", "0.25"))          # a-priori range of x4, y4 (slot confinement)
B4T = float(os.environ.get("B4T", str(B4)))         # a-priori range of phi4
VAR4 = VAR + ["4:x", "4:y", "4:t"]
N4 = len(VAR4)
IDX4 = {v: k for k, v in enumerate(VAR4)}
P13 = [IDX4["0:t"], IDX4["3:t"], IDX4["8:t"], IDX4["7:t"]]
SQ4 = [IDX4["4:x"], IDX4["4:y"], IDX4["4:t"]]
NEW = ["pair:8:3:4:0", "pair:8:3:4:1", "pair:4:3:16:1", "pair:5:2:4:0", "pair:5:2:4:3"]


def poses(z):
    X = E1.copy()
    for a, v in enumerate(VAR4):
        i, c = v.split(":")
        X[int(i), "xyt".index(c)] += z[a]
    return X


def rows_at(rids, z):
    X = poses(z)
    return np.array([row_val(r, X) for r in rids])


def grad_at(rids, z, h=1e-6):
    G = np.zeros((len(rids), N4))
    for a in range(N4):
        zp = z.copy(); zp[a] += h; zm = z.copy(); zm[a] -= h
        G[:, a] = (rows_at(rids, zp) - rows_at(rids, zm)) / (2 * h)
    return G


def generic_H(spec):
    f = spec.split(":"); o, q = int(f[1]), int(f[3])
    M = np.zeros((N4, N4))
    to, tq = IDX4["%d:t" % o], IDX4["%d:t" % q]
    M[to, to] = np.hypot(*(E1[q, :2] - E1[o, :2])) + 0.75
    M[tq, tq] = 0.7072; M[to, tq] = M[tq, to] = 0.7072
    for c in ("x", "y"):
        for s in (o, q):
            j = IDX4["%d:%s" % (s, c)]
            M[to, j] = M[j, to] = 1.0
    return HINF * M


def class_rows(ci, HB):
    base = BRANCHES[CLASS_LIST[ci][0]][1]
    rids = [r for r in base if r != "strut:8:3:16:1"] + NEW
    Ms = []
    for r in rids:
        if r in HB:
            M = np.zeros((N4, N4)); M[:39, :39] = HINF * HB[r]; Ms.append(M)
        else:
            Ms.append(generic_H(r))
    return rids, Ms


def run(rids, Ms, z0, D, pinned, beta0, closure=True, maxit=60):
    free = [j for j in range(N4) if j not in pinned]
    g0 = rows_at(rids, z0); G = grad_at(rids, z0); m = len(rids)
    beta = beta0.copy()
    I = np.eye(N4); GT = G.T
    Aub = np.block([[GT, -I], [-GT, -I]]); bnds = [(0, None)] * (m + N4)
    for it in range(maxit):
        qv = np.array([beta @ M @ beta for M in Ms])
        if closure:
            c = np.concatenate([g0 + 0.5 * D * D * qv, D * beta])
            Aeq = np.concatenate([np.ones(m), np.zeros(N4)])[None, :]
            r = linprog(c, A_ub=Aub, b_ub=np.zeros(2 * N4), A_eq=Aeq, b_eq=[1.0], bounds=bnds, method="highs")
            if r.status == 0 and r.fun < -1e-12:
                return True, it + 1, beta
        c2 = np.concatenate([g0 / D + 0.5 * D * qv, beta])
        new = beta.copy()
        for j in free:
            vals = []
            for sg in (1, -1):
                b = np.zeros(2 * N4); b[j] = -sg; b[N4 + j] = sg
                rr = linprog(c2, A_ub=Aub, b_ub=b, bounds=bnds, method="highs")
                vals.append(rr.fun if rr.status == 0 else np.inf)
            new[j] = min(beta[j], max(vals))
        if closure and np.any(new[free] < -1e-12):
            return True, it + 1, new
        d = np.max(np.abs(new - beta)); beta = np.maximum(new, 0.0)
        if d < 1e-7:
            break
    return False, it + 1, beta


if __name__ == "__main__":
    mode = sys.argv[1]
    t0 = time.process_time()
    if mode == "node":
        p0 = np.array([float(a) for a in sys.argv[2].split(",")]); D = float(sys.argv[3]); h = float(sys.argv[4]); cs = sys.argv[5]
    else:
        p0 = np.zeros(4); D = float(sys.argv[2]); h = float(sys.argv[3]); cs = sys.argv[4]
    cls = list(range(len(CLASS_LIST))) if cs == "all" else [int(c) for c in cs.split(",")]
    HB = FB.actual_hess(max(D, np.abs(p0).max() + h))
    z0 = np.zeros(N4); z0[P13] = p0
    beta0 = np.ones(N4); beta0[P13] = h / D; beta0[SQ4[:2]] = B4 / D; beta0[SQ4[2]] = B4T / D
    res = []; allok = True; worst = 0.0
    for ci in cls:
        rids, Ms = class_rows(ci, HB)
        if mode == "node":
            ok, its, beta = run(rids, Ms, z0, D, set(P13), beta0, closure=True)
            res.append(dict(cls=ci, closed=ok, its=its)); allok &= ok
            if not ok:
                break
        else:
            ok, its, beta = run(rids, Ms, z0, D, set(P13), beta0, closure=False)
            core = [j for j in range(39) if j not in P13]
            fb = float(beta[core].max() * D); worst = max(worst, fb)
            res.append(dict(cls=ci, core_fibre_bound=fb, its=its, sq4_bounds=(beta[SQ4] * D).tolist()))
            if fb > 0.01:
                allok = False
                break
    if mode == "node":
        print("NODE4 p0=%s D=%.3f h=%.4f B4=%.2f B4T=%.3f: %s (%d classes) cpu %.0fs" % (p0, D, h, B4, B4T, "CLOSED" if allok and len(res) == len(cls) else "OPEN", len(res), time.process_time() - t0))
    else:
        print("CENTRAL4 D=%.3f h=%.4f B4=%.2f: worst core-fibre bound %.5f -> %s (%d classes) sq4 bounds %s cpu %.0fs" % (
            D, h, B4, worst, "inside LOCAL-E1" if allok and len(res) == len(cls) else "NOT closed", len(res),
            np.round(res[-1]["sq4_bounds"], 4), time.process_time() - t0))
    with open("../data/node4.jsonl", "a") as fh:
        fh.write(json.dumps(dict(mode=mode, p0=p0.tolist(), D=D, h=h, B4=B4, B4T=B4T, HINF=HINF, results=res,
                                 ok=bool(allok and len(res) == len(cls)), cpu=time.process_time() - t0, status="FLOAT")) + "\n")
