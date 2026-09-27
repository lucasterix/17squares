"""Mountain-pass estimates between catalogued basins (FLOAT upper estimates).
usage: passes.py <A_level> <B_level> <out.json> [K] [variant]
A, B: basins_all.json entries (closest L).  Correspondence: D4 image of B and permutation minimising
sum |c_i - c'_pi(i)|^2 + beta * angle-distance^2 (Hungarian); B's angles unwrapped to the nearest representative mod pi/2.
Descending continuation in lam with bisection refinement; each lam: mu-continuation relax of the band."""
import sys, os, json, time, math
import numpy as np
from scipy.optimize import linear_sum_assignment
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from band import relax, band_E, interp, resample, sides, N3, n

U = 4.675530093604550951634
BAS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-structure/basins_all.json'


def to_X(sq):
    s = np.array(sq, float)
    X = np.concatenate([s[:, 0], s[:, 1], s[:, 2]])
    t = X[2 * n:]; h = 0.5 * (np.abs(np.cos(t)) + np.abs(np.sin(t)))
    X[:n] -= (X[:n] - h).min(); X[n:2 * n] -= (X[n:2 * n] - h).min()
    return X


def side(X):
    t = X[2 * n:]; h = 0.5 * (np.abs(np.cos(t)) + np.abs(np.sin(t)))
    return max((X[:n] + h).max() - (X[:n] - h).min(), (X[n:2 * n] + h).max() - (X[n:2 * n] - h).min())


def d4(X, L):
    out = []
    x, y, t = X[:n], X[n:2 * n], X[2 * n:]
    for sx in (0, 1):
        for sy in (0, 1):
            for sw in (0, 1):
                xx = L - x if sx else x.copy(); yy = L - y if sy else y.copy(); tt = t.copy()
                if sx:
                    tt = np.pi - tt
                if sy:
                    tt = -tt
                if sw:
                    xx, yy = yy, xx; tt = np.pi / 2 - tt
                Y = np.concatenate([xx, yy, tt])
                out.append(to_X(np.stack([Y[:n], Y[n:2 * n], Y[2 * n:]], 1)))
    return out


def wrap(d):
    return (d + np.pi / 4) % (np.pi / 2) - np.pi / 4


def match(A, B, beta=1.0):
    best = None
    LB = side(B)
    for Bg in d4(B, LB):
        ca = np.stack([A[:n], A[n:2 * n]], 1); cb = np.stack([Bg[:n], Bg[n:2 * n]], 1)
        C = ((ca[:, None, :] - cb[None, :, :]) ** 2).sum(2) + beta * wrap(A[2 * n:][:, None] - Bg[2 * n:][None, :]) ** 2
        r, c = linear_sum_assignment(C)
        cost = C[r, c].sum()
        if best is None or cost < best[0]:
            P = np.concatenate([Bg[:n][c], Bg[n:2 * n][c], Bg[2 * n:][c]])
            P[2 * n:] = A[2 * n:] + wrap(P[2 * n:] - A[2 * n:])
            best = (cost, P)
    return best


def feasible_band(Z, K, lam, A, B, mus=(1e4, 1e6, 1e8, 1e10), tol=1e-12, maxiter=6000):
    # success = every image and the 3 interior samples per segment (s = 1/4, 1/2, 3/4) are packings in [0, lam]^2
    # up to depth ~1e-6 (the energy's own sample points, band_E with nsub = 4)
    for mu in mus:
        Z, f = relax(Z, K, lam, mu, A, B, maxiter=maxiter)
    e = band_E(Z, K, lam, A, B, 4)
    return Z, e, e <= tol


def run(A, B, K=48, lam_hi=None, log=None, tmax=900.0):
    t0 = time.process_time()
    LA, LB = side(A), side(B)
    base = max(LA, LB)
    lam = base + 0.05 if lam_hi is None else lam_hi
    Z = interp(A, B, K)
    for _ in range(6):
        Z, e, ok = feasible_band(Z, K, lam, A, B)
        if ok:
            break
        lam += 0.05
    if not ok:
        return dict(ok=False, lam=lam)
    best = (lam, Z.copy())
    step = min(0.01, (lam - base) / 2)
    hist = [(lam, True)]
    while step > 1e-4 and time.process_time() - t0 < tmax:
        lt = best[0] - step
        if lt <= base:
            step /= 2
            continue
        Zs = best[1].copy()
        # shrink interior images towards the origin corner by lt/lam (keeps them inside the smaller box)
        Zs2 = Zs.reshape(K - 1, N3).copy()
        Zs2[:, :2 * n] *= lt / best[0]
        Zt, e, ok = feasible_band(Zs2.ravel(), K, lt, A, B)
        if not ok:
            Zt, e, ok = feasible_band(Zs, K, lt, A, B)
        hist.append((lt, bool(ok)))
        if log:
            log('  lam-base %.6f step %.2e ok %s e %.1e cpu %.0f' % (lt - base, step, ok, e, time.process_time() - t0))
        if ok:
            best = (lt, Zt.copy())
            step *= 1.5
        else:
            step /= 3
    lam, Z = best
    s = sides(Z, K, A, B)
    kmax = int(np.argmax(s))
    return dict(ok=True, lam=lam, lam_minus_U=lam - U, LA=LA, LB=LB, base=base, barrier_above_base=lam - base,
                highest_image=kmax, highest_side=float(s[kmax]), sides=[float(v) for v in s],
                saddle=[float(v) for v in (Z[(kmax - 1) * N3:kmax * N3] if 0 < kmax < K else (A if kmax == 0 else B))],
                band=[float(v) for v in Z], K=K, hist=hist, cpu=time.process_time() - t0,
                maxE_check=float(band_E(Z, K, lam + 1e-9, A, B, 4)), dense_dip_E=float(band_E(Z, K, lam + 1e-9, A, B, 32)))


if __name__ == '__main__':
    la, lb, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
    K = int(sys.argv[4]) if len(sys.argv) > 4 else 48
    variant = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    bas = json.load(open(BAS))
    ca = sorted([b for b in bas if abs(b['L'] - la) < 2e-6], key=lambda b: b['L'])
    cb = sorted([b for b in bas if abs(b['L'] - lb) < 2e-6], key=lambda b: b['L'])
    A = to_X(ca[0]['sq']); Braw = to_X(cb[min(variant, len(cb) - 1)]['sq'])
    cost, B = match(A, Braw)
    logf = open(out + '.log', 'a')
    lg = lambda s: (logf.write(s + '\n'), logf.flush())
    lg('A %.6f B %.6f match cost %.4f' % (side(A), side(B), cost))
    r = run(A, B, K=K, log=lg)
    r.update(A_level=la, B_level=lb, match_cost=cost, variant=variant)
    json.dump(r, open(out, 'w'))
    lg('RESULT ok %s lam-U %.6f barrier_above_base %.6f cpu %.0f check %.1e' % (r['ok'], r.get('lam_minus_U', -1), r.get('barrier_above_base', -1), r.get('cpu', -1), r.get('maxE_check', -1)))
