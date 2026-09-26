"""Explicit (human-provable) generalised Burns bounds with independent angles (FLOAT evaluation):
deviation lemma (B1 Lemma 2.6) with the lever arm bounded by the forcing cell (|m.Delta| <= rho for the
transverse axis m of the square owning the separating normal):
    d.Delta_j >= D_j(d) := min_{n in N_j} [ cos<(d,n) sep_j(n) - |sin<(d,n)| rho_j ].
Chain  (direction d = u_psi, psi in [0,pi/2], maximised):
    L(c+s) >= (c+s) om3/2 + D_L1+D_L2+D_L3+D_L4 (along d) + c om6/2 + s (om8/2 + D_L5(e2)).
Pocket (turn at 10 into e2 = sin(psi) u_psi + cos(psi) v_psi, psi maximised; default psi = beta10):
    L(1+s c) >= s[(c+s) om3/2 + D_L1+D_L6+D_L7 (along u_psi)]
              + c[s om9/2 + c(om13/2 + D_L10(e2)) + D_L9 + D_L8 (along v_psi)] + om16/2 + D_L11(e2).
At common angles both reduce EXACTLY to f and h (checked below)."""
import sys, math
import numpy as np
from scipy.optimize import minimize_scalar
sys.path.insert(0, '.')
from word import LINKS, om, nearest_normal, D2R, BB, LB, U, burns_angles, f_chain, h_pocket, BLOCK, FRAME

LK = {l[0]: l for l in LINKS}


def D(name, ang, dpsi):
    """lower bound of d.(zB - zA) for d = u_dpsi, valid for every branch of link `name` (cells assumed)."""
    _, A, B, kind, nom = LK[name]
    nomr = nom*D2R
    pA, pB = ang[A], ang[B]
    rho = 0.5*(1 + om(pA - pB))
    nA, nB = nearest_normal(pA, nomr), nearest_normal(pB, nomr)
    cands = [nA, nB] if kind == 'pp' else ([nA] if kind == 'nA' else [nB])
    best = math.inf
    for n in cands:
        sep = 0.5*(om(pA - n) + om(pB - n))
        e = dpsi - n
        ce, se = math.cos(e), abs(math.sin(e))
        if ce < 0:
            return -math.inf
        best = min(best, ce*sep - se*rho)
    return best


def chain_dev(ang, L=None, psi=None):
    def val(p):
        c, s = math.cos(p), math.sin(p)
        rhs = (c + s)*om(ang[3])/2 + D('L1', ang, p) + D('L2', ang, p) + D('L3', ang, p) + D('L4', ang, p) \
            + c*om(ang[6])/2 + s*(om(ang[8])/2 + D('L5', ang, math.pi/2))
        return rhs/(c + s)
    if psi is not None:
        return val(psi)
    b0 = ang[1]
    r = minimize_scalar(lambda p: -val(p), bounds=(b0 - 0.2, b0 + 0.2), method='bounded', options=dict(xatol=1e-12))
    return max(-r.fun, val(b0))


def pocket_dev(ang, psi=None):
    def val(p):
        c, s = math.cos(p), math.sin(p)
        up = (c + s)*om(ang[3])/2 + D('L1', ang, p) + D('L6', ang, p) + D('L7', ang, p)
        vp_const = s*om(ang[9])/2 + c*(om(ang[13])/2 + D('L10', ang, math.pi/2)) + D('L9', ang, p + math.pi/2) \
            + D('L8', ang, p + math.pi/2)
        rhs = s*up + c*vp_const + om(ang[16])/2 + D('L11', ang, math.pi/2)
        return rhs/(1 + s*c)
    if psi is not None:
        return val(psi)
    b0 = ang[10]
    r = minimize_scalar(lambda p: -val(p), bounds=(b0 - 0.2, b0 + 0.2), method='bounded', options=dict(xatol=1e-12))
    return max(-r.fun, val(b0))


def Gdev(ang):
    return max(chain_dev(ang), pocket_dev(ang))


def min_over_b(dev, lo=-3.0, hi=3.0, n=25):
    bs = BB + np.linspace(lo, hi, n)*D2R
    vals = [Gdev(burns_angles(b, dev)) for b in bs]
    k = int(np.argmin(vals))
    a, c = bs[max(k-1, 0)], bs[min(k+1, n-1)]
    r = minimize_scalar(lambda b: Gdev(burns_angles(b, dev)), bounds=(a, c), method='bounded',
                        options=dict(xatol=1e-10))
    return (r.fun, r.x) if r.fun < vals[k] else (vals[k], bs[k])


if __name__ == "__main__":
    import json, time
    t0 = time.process_time()
    for db in (-2, -0.5, 0, 0.5, 2):
        b = BB + db*D2R; a = burns_angles(b)
        print("common b=%.3f: chain_dev=%.12f f=%.12f | pocket_dev=%.12f h=%.12f" %
              (b/D2R, chain_dev(a, psi=b), f_chain(b), pocket_dev(a, psi=b), h_pocket(b)))
    m0, b0 = min_over_b({})
    print("min_b Gdev at 0 deviation: %.12f (LB %.12f) at %.6f deg" % (m0, LB, b0/D2R))
    out = {}
    for q in BLOCK + FRAME:
        for sg in (1, -1):
            r = {}
            for t in (1e-4, 1e-3):
                m, _ = min_over_b({q: sg*t}); r['rate_%g' % t] = (LB - m)/t
            lo, hi = 0.0, 0.2
            if min_over_b({q: sg*hi})[0] >= U:
                W = hi
            else:
                for it in range(22):
                    mid = 0.5*(lo + hi)
                    if min_over_b({q: sg*mid})[0] >= U: lo = mid
                    else: hi = mid
                W = lo
            r['window_deg'] = W/D2R
            out['%d%s' % (q, '+' if sg > 0 else '-')] = r
            print("dev-bound sq %2d %s: rate(1e-4)=%+.4f rate(1e-3)=%+.4f /rad window=%.5f deg%s" %
                  (q, '+' if sg > 0 else '-', r['rate_0.0001'], r['rate_0.001'], r['window_deg'],
                   ' (>=0.2rad)' if W >= 0.2 else ''), flush=True)
    json.dump(dict(dirs=out, cpu_s=time.process_time() - t0), open('../runs/devbound_dirs.json', 'w'), indent=1)
    print("cpu %.1f" % (time.process_time() - t0))
