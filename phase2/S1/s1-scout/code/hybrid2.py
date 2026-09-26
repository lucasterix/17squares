"""p2-s1-scout: FLOAT hybrid-node test for COORDINATE pose sets (e.g. P13 = (phi0, phi3, phi8, phi7)).
Pose p pinned in a box p0 + [-h, h]^k (h = 0: exact), fibre w = remaining 39-k chart coordinates, |w_j| <= beta_j D.
Same certificate logic as hybrid.py (closure LP + bootstrap sweeps), rows evaluated in float at z0 = E(p0),
UPPER row bound over the P-box by first-order enclosure (+ 4h^2 k), fibre-gradient variation added to |err|.
Also: scan over random/ray pose points.  Usage:
  hybrid2.py node <Pname> <p0 comma> <D> <classes> [h]
  hybrid2.py scan <Pname> <radii comma> <ndir> <D> <classes> <out.jsonl> [seed]
"""
import sys, json, time
import numpy as np
from scipy.optimize import linprog
sys.dont_write_bytecode = True
from chartfloat import CLASS_LIST, BRANCHES, NV, VIDX, name, load_hess_bounds
from fbootstrap import hess_at, class_Hpos
from fibre import CANDIDATES
from hybrid import rows_at, grad_at


def pidx(P):
    return [VIDX["%s:%s" % (p[1:], p[0])] for p in P]


import os
LINBOX = os.environ.get("LINBOX", "1") == "1"
DL = float(os.environ.get("DL", "0"))      # side L = U + DL (side-growth form: closure proves L - U > DL on the node)


def node(P, p0, D, cls, HB, h=0.0, maxit=40, verbose=False):
    """LINBOX=1 (default): the P-box deviation q = p - p0, |q| <= h, enters the certificate like a fibre coordinate
    with fixed bound beta_P = h/D (its gradient terms can be cancelled by the multipliers); the Hessian bounds HB
    must then cover the whole node box.  LINBOX=0: crude first-order row enclosure (older variant)."""
    ids = pidx(P)
    z0 = np.zeros(NV); z0[ids] = p0
    pinned = set(ids)
    free = [j for j in range(NV) if j not in pinned]
    out = []
    for ci in cls:
        cl = CLASS_LIST[ci]
        rids = BRANCHES[cl[0]][1]
        g0 = rows_at(rids, z0)
        if DL:
            from chartfloat import DL as DLCOEF
            g0 = g0 + DL * np.array([DLCOEF[r] for r in rids])
        G = grad_at(rids, z0)
        Gerr = np.zeros_like(G)
        if h > 0 and not LINBOX:
            e = 1e-5
            for k in ids:
                zp = z0.copy(); zp[k] += e; zm = z0.copy(); zm[k] -= e
                g0 = g0 + h * np.abs(rows_at(rids, zp) - rows_at(rids, zm)) / (2 * e)
                zp = z0.copy(); zp[k] += 1e-4; zm = z0.copy(); zm[k] -= 1e-4
                Gerr = Gerr + h * np.abs(grad_at(rids, zp) - grad_at(rids, zm)) / 2e-4
            g0 = g0 + 4.0 * h * h * len(ids)
        Ms = class_Hpos(cl, HB)
        m = len(rids)
        beta = np.ones(NV); beta[list(pinned)] = (h / D) if (LINBOX and h > 0) else 0.0
        I = np.eye(NV); GT = G.T
        Aub = np.block([[GT, -I], [-GT, -I]])
        bnds = [(0, None)] * (m + NV)
        closed = False; clval = None; it = 0
        for it in range(maxit):
            qv = np.array([beta @ M @ beta for M in Ms])
            ge = Gerr @ beta
            c = np.concatenate([g0 + 0.5 * D * D * qv + D * ge, D * beta])
            Aeq = np.concatenate([np.ones(m), np.zeros(NV)])[None, :]
            r = linprog(c, A_ub=Aub, b_ub=np.zeros(2 * NV), A_eq=Aeq, b_eq=[1.0], bounds=bnds, method="highs")
            clval = r.fun
            if r.status == 0 and r.fun < -1e-12:
                closed = True; break
            c2 = np.concatenate([g0 / D + 0.5 * D * qv + ge, beta])
            new = beta.copy()
            for j in free:
                vals = []
                for sg in (1, -1):
                    b = np.zeros(2 * NV); b[j] = -sg; b[NV + j] = sg
                    rr = linprog(c2, A_ub=Aub, b_ub=b, bounds=bnds, method="highs")
                    vals.append(rr.fun if rr.status == 0 else np.inf)
                new[j] = min(beta[j], max(vals))
            if np.any(new[free] < -1e-12):
                closed = True; break
            d = np.max(np.abs(new - beta)); beta = np.maximum(new, 0.0)
            if d < 1e-7:
                break
        out.append(dict(cls=ci, closed=closed, its=it + 1, closure_value=float(clval),
                        max_beta=float(beta[free].max()), arg=name(free[int(np.argmax(beta[free]))])))
        if verbose:
            print("   class %2d closed %s its %d clval %.3e maxbeta %.4f (%s)" % (ci, closed, it + 1, clval,
                                                                                beta[free].max(), out[-1]["arg"]))
        if not closed:
            break
    return out


if __name__ == "__main__":
    HB100, _ = load_hess_bounds("../data/hess_bounds_1_100.json")
    HB17, _ = load_hess_bounds("../data/hess_bounds_17_1000.json")
    mode, Pname = sys.argv[1], sys.argv[2]
    P = CANDIDATES[Pname]
    if mode == "node":
        p0 = np.array([float(a) for a in sys.argv[3].split(",")]); D = float(sys.argv[4])
        cls = list(range(len(CLASS_LIST))) if sys.argv[5] == "all" else [int(c) for c in sys.argv[5].split(",")]
        h = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0
        HB = hess_at(max(D, np.abs(p0).max() + h), HB100, HB17)
        t0 = time.process_time()
        out = node(P, p0, D, cls, HB, h=h, verbose=True)
        ok = all(o["closed"] for o in out) and len(out) == len(cls)
        print("NODE %s p0=%s D=%.3f h=%.1e : %s cpu %.1fs" % (Pname, p0, D, h, "CLOSED" if ok else "OPEN",
                                                            time.process_time() - t0))
    else:
        radii = [float(r) for r in sys.argv[3].split(",")]
        ndir, D = int(sys.argv[4]), float(sys.argv[5])
        cls = list(range(len(CLASS_LIST))) if sys.argv[6] == "all" else [int(c) for c in sys.argv[6].split(",")]
        outfn = sys.argv[7]; seed = int(sys.argv[8]) if len(sys.argv) > 8 else 0
        rng = np.random.default_rng(seed)
        t0 = time.process_time()
        k = len(P)
        dirs = []
        for i in range(k):                       # coordinate directions first (the soft ones)
            for s in (1, -1):
                d = np.zeros(k); d[i] = s; dirs.append(d)
        while len(dirs) < ndir:
            d = rng.uniform(-1, 1, k); dirs.append(d / np.abs(d).max())
        dirs = dirs[:max(ndir, 2 * k)]
        with open(outfn, "a") as fh:
            for r in radii:
                for d in dirs:
                    p0 = r * d
                    HB = hess_at(max(D, r), HB100, HB17)
                    res = node(P, p0, D, cls, HB)
                    c0 = all(o["closed"] for o in res) and len(res) == len(cls)
                    hstar = 0.0
                    if c0:
                        lo, hi = 0.0, 0.5 * r
                        for _ in range(5):
                            mid = 0.5 * (lo + hi)
                            HBm = hess_at(max(D, r + mid), HB100, HB17)
                            rm = node(P, p0, D, cls, HBm, h=mid)
                            if all(o["closed"] for o in rm) and len(rm) == len(cls):
                                lo = mid
                            else:
                                hi = mid
                        hstar = lo
                    rec = dict(P=Pname, r=r, dir=d.tolist(), D=D, classes=cls, closed_h0=c0, hstar=hstar,
                               alpha=hstar / r, cpu=time.process_time() - t0, status="FLOAT")
                    fh.write(json.dumps(rec) + "\n"); fh.flush()
                    print("%s r %.3f dir %s D %.3f closed %s h* %.2e alpha %.3f cpu %.0fs" % (
                        Pname, r, np.round(d, 2), D, c0, hstar, hstar / r, time.process_time() - t0), flush=True)
