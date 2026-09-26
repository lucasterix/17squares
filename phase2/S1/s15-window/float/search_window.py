"""p2-s15-window, Step 1 (FLOAT): maximal feasibility margin of the non-tight relaxation at L = U in the window,
over the pose of S7 and the ordered chain slacks 0 <= a <= b <= d <= Sigma(th).
margin >= 0 means relaxed-feasible; the INFEASIBILITY GAP is  gap(th) = -max margin.
Method: random sampling (NS samples, uniform in phi in [0, pi/2), cx, cy in [1/2, L-1/2], ordered slacks),
top-K local refinement (Nelder-Mead then Powell) over all 6 variables.
Usage: python search_window.py OUT.json th1 th2 ...
"""
import sys, json, time, math
import numpy as np
from scipy.optimize import minimize
from model_float import margin, Sigma, U

def ordered(p, Sig):
    p = np.clip(np.asarray(p, float), 0.0, 1.0)
    a = Sig*p[0]; b = a + (Sig - a)*p[1]; d = b + (Sig - b)*p[2]
    return a, b, d

def run(th, NS=800_000, K=25, seed=0, chunk=200_000):
    rng = np.random.default_rng(seed)
    Sig = Sigma(th)
    best = []
    for i in range(0, NS, chunk):
        n = min(chunk, NS - i)
        phi = rng.uniform(0, np.pi/2, n); cx = rng.uniform(0.5, U - 0.5, n); cy = rng.uniform(0.5, U - 0.5, n)
        r = np.sort(rng.uniform(0, Sig, (n, 3)), axis=1)
        # also put 30% of the samples on faces of the slack set (a = 0, a = b, b = d, d = Sigma)
        k = rng.integers(0, 6, n)
        r[k == 0, 0] = 0.0; r[k == 1, 1] = r[k == 1, 0]; r[k == 2, 2] = r[k == 2, 1]; r[k == 3, 2] = Sig
        m = margin(th, phi, cx, cy, r[:, 0], r[:, 1], r[:, 2])
        idx = np.argsort(-m)[:K]
        for j in idx:
            a, b, d = r[j]
            p1 = a/Sig if Sig > 0 else 0; p2 = (b - a)/(Sig - a) if Sig - a > 1e-15 else 0
            p3 = (d - b)/(Sig - b) if Sig - b > 1e-15 else 0
            best.append((float(m[j]), [phi[j], cx[j], cy[j], p1, p2, p3]))
    best.sort(key=lambda t: -t[0])
    def fun(z):
        a, b, d = ordered(z[3:], Sig)
        return -float(margin(th, np.array([z[0]]), np.array([z[1]]), np.array([z[2]]), a, b, d)[0])
    res = (-np.inf, None)
    seen = []
    for m0, z0 in best[:K]:
        r1 = minimize(fun, np.array(z0), method='Nelder-Mead', options=dict(xatol=1e-10, fatol=1e-13, maxiter=8000))
        r2 = minimize(fun, r1.x, method='Powell', options=dict(xtol=1e-10, ftol=1e-13, maxiter=8000))
        r3 = minimize(fun, r2.x, method='Nelder-Mead', options=dict(xatol=1e-11, fatol=1e-14, maxiter=8000))
        val = -r3.fun
        seen.append((val, list(map(float, r3.x))))
        if val > res[0]: res = (val, r3.x)
    z = res[1]; a, b, d = ordered(z[3:], Sig)
    m, parts, p = margin(th, np.array([z[0]]), np.array([z[1]]), np.array([z[2]]), a, b, d, detail=True)
    seen.sort(key=lambda t: -t[0])
    return dict(th=th, Sigma=Sig, max_margin=float(res[0]), pose=list(map(float, z[:3])),
                slacks=[float(a), float(b), float(d)],
                parts={k: float(np.asarray(v).ravel()[0]) for k, v in parts.items()},
                local_optima_top=[round(v, 6) for v, _ in seen[:10]])

if __name__ == "__main__":
    out = sys.argv[1]; ths = [float(x) for x in sys.argv[2:]]
    res = []
    for th in ths:
        t0 = time.time(); r = run(th); r['sec'] = time.time() - t0; res.append(r)
        print(f"th={th:.4f} Sigma={r['Sigma']:.4f} max_margin={r['max_margin']:+.5f} pose={np.round(r['pose'],4)} "
              f"slacks(a,b,d)={np.round(r['slacks'],4)} active={ {k: round(v,4) for k,v in r['parts'].items() if v < r['max_margin'] + 0.02} } "
              f"({r['sec']:.0f}s)", flush=True)
        json.dump(res, open(out, 'w'), indent=1)
