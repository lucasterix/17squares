"""rev-b3: adversarial FLOAT search in the NON-TIGHT relaxation at L = U (Lemma monoL), incl. b3's open window
th in (0.45,0.65): maximise the feasibility margin over the pose of S7 AND explicit ordered chain slacks
(u3 = u3t+s1, u8 = u3+1+s2, u0 = u8+1+s3, s_i >= 0, s1+s2+s3 <= Sigma(th) = (U-f(th))(c+s)), with the general
(weakest) slider bounds (Remarks clamp, yqgen).  Usage: python rev_nt_search.py th1 th2 ...  """
import sys, json, math, time
import numpy as np
from scipy.optimize import minimize
from rev_relax_search import obstacles, margin, f, U

def slack_from(z, Sig):
    a = np.abs(z[:3]); tot = a.sum()
    if tot > 1: a = a/tot
    return tuple(a*Sig)

def run(th, nsamp=120000, seed=0):
    rng = np.random.default_rng(seed)
    c, s = math.cos(th), math.sin(th)
    Sig = max(0.0, (U - f(th))*(c + s))
    pats = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1), (.5, .5, 0), (.5, 0, .5), (0, .5, .5), (1/3, 1/3, 1/3)]
    pats += [tuple(rng.dirichlet([1, 1, 1])*rng.random()) for _ in range(6)]
    cands = []
    for p in pats:
        sig = tuple(np.array(p)*Sig)
        obs, info = obstacles(th, L=U, sig=sig, general=True)
        phi = rng.uniform(0, np.pi/2, nsamp); cx = rng.uniform(0.5, U - 0.5, nsamp); cy = rng.uniform(0.5, U - 0.5, nsamp)
        m = margin(phi, cx, cy, obs, U)
        for i in np.argsort(-m)[:6]:
            cands.append((m[i], np.array([p[0], p[1], p[2], phi[i], cx[i], cy[i]])))
    cands.sort(key=lambda x: -x[0])
    def fun(z):
        sg = slack_from(z, Sig)
        obs, info = obstacles(th, L=U, sig=sg, general=True)
        return -margin(z[3], z[4], z[5], obs, U)[0]
    best = (-np.inf, None)
    for m0, z in cands[:25]:
        r = minimize(fun, z, method='Nelder-Mead', options=dict(xatol=1e-10, fatol=1e-12, maxiter=6000))
        r = minimize(fun, r.x, method='Powell', options=dict(xtol=1e-10, ftol=1e-12, maxiter=6000))
        if -r.fun > best[0]: best = (-r.fun, r.x)
    z = best[1]; sg = slack_from(z, Sig)
    return dict(th=th, Sigma=Sig, max_margin=float(best[0]), slacks=list(map(float, sg)), pose=list(map(float, z[3:])))

if __name__ == "__main__":
    out = []
    for a in sys.argv[1:]:
        th = float(a); t0 = time.time()
        r = run(th); out.append(r)
        print(f"th={th:.4f} Sigma={r['Sigma']:.4f} max margin={r['max_margin']:+.4e} slacks={np.round(r['slacks'],4)} pose={np.round(r['pose'],5)} ({time.time()-t0:.0f}s)", flush=True)
    json.dump(out, open('../runs/nt_search_%s_%s.json' % (sys.argv[1], sys.argv[-1]), 'w'), indent=1)
