"""p2-s1-scout: FLOAT simulation of one S1.3 'hybrid' node: pose P0a = (theta_B = mean(phi0,phi3,phi8), phi7) fixed at
p0 (box width -> 0), fibre w (chart coordinates with mean(w_t0,w_t3,w_t8) = 0, w_t7 = 0) with |w_j| <= beta_j * D.

Rows of chart B' are evaluated in float at the pose z0 = E(p0) (t0=t3=t8=theta_B, t7=phi7, rest 0), gradient
at z0 by central differences, second-order remainder bounded with a2's Hessian bounds (extrapolated, FLOAT).
For a first-order class (branch) and fixed side (dL <= 0):
  (bootstrap)  sigma w_j / D <= lam.g0/D + sum_k |err_k| beta_k + (D/2) lam.q(beta),  err = G^T lam + Pm^T mu + sigma e_j
  (closure)    infeasible if  min_{lam>=0, sum lam = 1}  lam.g0 + D sum_k |err_k| beta_k + (D^2/2) lam.q(beta) < 0,
               err = G^T lam + Pm^T mu.
Node closed iff closure holds (possibly after bootstrap sweeps) for every class.
Usage: hybrid.py <tb> <p7> <D> <classes|all>
"""
import sys, json, time
import numpy as np
from scipy.optimize import linprog
sys.dont_write_bytecode = True
from chartfloat import CLASS_LIST, BRANCHES, NV, VAR, VIDX, name, load_hess_bounds, GRAD
from fbootstrap import hess_at, class_Hpos
from a5_model import E1 as E1F, U as UF, EPS, N0

# float E1 poses in chart variable order
CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]


def poses(z):
    X = E1F.copy()
    for a, v in enumerate(VAR):
        i, c = v.split(":"); i = int(i)
        X[i, "xyt".index(c)] += z[a]
    return X


def vert(X, i, k):
    c, s = np.cos(X[i, 2]), np.sin(X[i, 2])
    e1, e2 = EPS[k] * 2
    u = np.array([c, s]); vv = np.array([-s, c])
    return X[i, :2] + 0.5 * (e1 * u + e2 * vv)


def nrm(X, o, m):
    c, s = np.cos(X[o, 2]), np.sin(X[o, 2])
    return np.array([[c, s], [-s, c], [-c, -s], [s, -c]][m])


def row_val(spec, X):
    f = spec.split(":")
    if f[0] == "wall":
        i, k, w = int(f[1]), int(f[2]), f[3]
        P = vert(X, i, k)
        return {"x>=0": P[0], "y>=0": P[1], "x<=L": UF - P[0], "y<=L": UF - P[1]}[w]
    if f[0] in ("pair", "strut"):
        o, m, q, k = map(int, f[1:])
        off = 0.5 if f[0] == "pair" else 1.5
        return nrm(X, o, m) @ (vert(X, q, k) - X[o, :2]) - off
    if f[0] == "shelfmid":
        return X[6, 1] - 0.5 * np.cos(X[6, 2]) - 1.0
    raise ValueError(spec)


def rows_at(rids, z):
    X = poses(z)
    return np.array([row_val(r, X) for r in rids])


def grad_at(rids, z, h=1e-6):
    G = np.zeros((len(rids), NV))
    for a in range(NV):
        zp = z.copy(); zp[a] += h
        zm = z.copy(); zm[a] -= h
        G[:, a] = (rows_at(rids, zp) - rows_at(rids, zm)) / (2 * h)
    return G


T = {n: VIDX["%d:t" % i] for n, i in (("t0", 0), ("t3", 3), ("t8", 8), ("t7", 7))}


def embed(tb, p7):
    z0 = np.zeros(NV)
    for n in ("t0", "t3", "t8"):
        z0[T[n]] = tb
    z0[T["t7"]] = p7
    return z0


def node(tb, p7, D, cls, HB, maxit=40, verbose=False, h=0.0):
    """h > 0: P-box [tb-h,tb+h] x [p7-h,p7+h]; g0 replaced by its upper bound g0(p0) + h*(|dg0/dtb| + |dg0/dp7|) + 4h^2 and the
    fibre gradient error h*(|dG/dtb|+|dG/dp7|) added to |err| (FLOAT first-order box enclosure)."""
    z0 = embed(tb, p7)
    Pm = np.zeros((1, NV)); Pm[0, [T["t0"], T["t3"], T["t8"]]] = 1.0 / 3
    pinned = {T["t7"]}
    out = []
    for ci in cls:
        cl = CLASS_LIST[ci]
        rids = BRANCHES[cl[0]][1]
        g0 = rows_at(rids, z0)
        G = grad_at(rids, z0)
        if h > 0:
            e = 1e-5
            dgt = (rows_at(rids, embed(tb + e, p7)) - rows_at(rids, embed(tb - e, p7))) / (2 * e)
            dgp = (rows_at(rids, embed(tb, p7 + e)) - rows_at(rids, embed(tb, p7 - e))) / (2 * e)
            g0 = g0 + h * (np.abs(dgt) + np.abs(dgp)) + 4.0 * h * h   # UPPER bound of the rows over the P-box
            dGt = (grad_at(rids, embed(tb + 1e-4, p7)) - grad_at(rids, embed(tb - 1e-4, p7))) / 2e-4
            dGp = (grad_at(rids, embed(tb, p7 + 1e-4)) - grad_at(rids, embed(tb, p7 - 1e-4))) / 2e-4
            Gerr = h * (np.abs(dGt) + np.abs(dGp))          # |G(p) - G(p0)| <= Gerr entrywise (first order)
        else:
            Gerr = np.zeros_like(G)
        Ms = class_Hpos(cl, HB)
        m = len(rids)
        beta = np.ones(NV); beta[list(pinned)] = 0.0
        free = [j for j in range(NV) if j not in pinned]
        I = np.eye(NV)
        GT = G.T; PT = Pm.T
        Aub = np.block([[GT, -I, PT, -PT], [-GT, -I, -PT, PT]])
        bnds = [(0, None)] * (m + NV + 2)
        closed = False; it = 0; clval = None
        for it in range(maxit):
            qv = np.array([beta @ M @ beta for M in Ms])
            # closure LP: min lam.g0 + D beta.u + D^2/2 lam.q, sum lam = 1, -u <= G^T lam + Pm^T mu <= u
            ge = Gerr @ beta
            c = np.concatenate([g0 + 0.5 * D * D * qv + D * ge, D * beta, np.zeros(2)])
            Aeq = np.concatenate([np.ones(m), np.zeros(NV + 2)])[None, :]
            r = linprog(c, A_ub=Aub, b_ub=np.zeros(2 * NV), A_eq=Aeq, b_eq=[1.0], bounds=bnds, method="highs")
            clval = r.fun
            if r.status == 0 and r.fun < -1e-12:
                closed = True
                break
            # bootstrap sweep
            c2 = np.concatenate([g0 / D + 0.5 * D * qv + ge, beta, np.zeros(2)])
            new = beta.copy()
            for j in free:
                vals = []
                for sg in (1, -1):
                    b = np.zeros(2 * NV); b[j] = -sg; b[NV + j] = sg
                    rr = linprog(c2, A_ub=Aub, b_ub=b, bounds=bnds, method="highs")
                    vals.append(rr.fun if rr.status == 0 else np.inf)
                new[j] = min(beta[j], max(vals))
            if np.any(new[free] < -1e-12):
                closed = True   # a coordinate bound became negative on both sides: empty
                break
            d = np.max(np.abs(new - beta))
            beta = np.maximum(new, 0.0)
            if d < 1e-7:
                break
        out.append(dict(cls=ci, closed=closed, its=it + 1, closure_value=float(clval) if clval is not None else None,
                        max_beta=float(beta[free].max()), arg=name(free[int(np.argmax(beta[free]))]),
                        min_g0=float(g0.min()), argmin_g0=rids[int(np.argmin(g0))]))
        if verbose:
            print("   class %2d closed %s its %d clval %.3e maxbeta %.4f (%s) min g0 %.4f (%s)" % (
                ci, closed, it + 1, clval, beta[free].max(), out[-1]["arg"], g0.min(), out[-1]["argmin_g0"]), flush=True)
        if not closed:
            break
    return out


if __name__ == "__main__":
    tb, p7, D = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
    cls = list(range(len(CLASS_LIST))) if sys.argv[4] == "all" else [int(c) for c in sys.argv[4].split(",")]
    hbox = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
    HB100, _ = load_hess_bounds("../data/hess_bounds_1_100.json")
    HB17, _ = load_hess_bounds("../data/hess_bounds_17_1000.json")
    HB = hess_at(max(D, abs(tb), abs(p7)), HB100, HB17)
    t0 = time.process_time()
    out = node(tb, p7, D, cls, HB, verbose=True, h=hbox)
    ok = all(o["closed"] for o in out) and len(out) == len(cls)
    rec = dict(tb=tb, p7=p7, D=D, h=hbox, classes=out, node_closed=ok, cpu_s=time.process_time() - t0, status="FLOAT")
    open("../data/hybrid.jsonl", "a").write(json.dumps(rec) + "\n")
    print("NODE tb=%+.4f p7=%+.4f D=%.3f : %s  cpu %.1fs" % (tb, p7, D, "CLOSED" if ok else "OPEN", rec["cpu_s"]))
