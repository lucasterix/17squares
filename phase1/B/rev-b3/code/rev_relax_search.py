"""rev-b3: own FLOAT implementation of the relaxed pocket (Lemma relax of pocket_theorem.tex) and a global search
for relaxed-feasible poses of S7 at block angles th < th0 (adversarial). Written from the definitions, numpy only.
margin(z) = min( container margin, min over obstacles of SAT-gap(S7, O) );  margin >= 0 <=> relaxed-feasible (up to
truncation of unbounded obstacles at 20).  Usage: python rev_relax_search.py [mode]  mode in {tight, nt}"""
import sys, json, time, math
import numpy as np
from scipy.optimize import minimize

TH0 = 0.87606873397666564003
U = 4.6755300936045509516
BIG = 20.0

def f(th):
    c, s = math.cos(th), math.sin(th)
    return (3 + 2*c + 3*s)/(c + s)

def obstacles(th, L=None, sig=(0.0, 0.0, 0.0), general=True):
    """th block angle; L side (default tight f(th)); sig = chain slacks (s1,s2,s3) for u3,u8,u0 shifts
    (u3 = u3t+s1, u8 = u3+1+s2, u0 = u8+1+s3). general: clamped Xr / general Yq bounds (Remarks clamp, yqgen)."""
    c, s = math.cos(th), math.sin(th)
    if L is None: L = f(th)
    u = np.array([c, s]); v = np.array([-s, c])
    u3 = c + 2*s + 0.5 + sig[0]; u8 = u3 + 1 + sig[1]; u0 = u8 + 1 + sig[2]
    P3 = v @ np.array([L - 2, 1.0]) + 1.5
    P8 = v @ np.array([L - 1, 2.0]) + 1.5
    P0 = 1 + (-s*(L - (c + s)/2) + c*(2 + (c + s)/2))
    ystar = (P3 + 0.5 + s)/c; Yq = ystar + 1
    xstar = (c*(L - 1) - P0 - 0.5)/s; Xr = xstar - 1
    offQ = u @ np.array([1.0, ystar]) - u3
    offR = u @ np.array([xstar, L - 1]) - u0
    info = dict(offQ=offQ, offR=offR, Yq_face=Yq, Xr_face=Xr)
    if general:
        # Yq general: point m on the +v face of S3(P3), u-coordinate min(u3+1/2, u.q); 15 above 6 gives 3
        if offQ + 0.5 > 0:
            tq = min(1.0, offQ + 0.5)
            V1 = (u3 - 0.5)*u + (P3 + 0.5)*v
            m = V1 + tq*u
            Yq = max(3.0, 1 + m[1])
        else:
            Yq = 3.0
        # Xr clamped: m = V1(S0(P0)) + max(0, offR+1/2) u   (valid if offR <= 1/2)
        V1 = (u0 - 0.5)*u + (P0 + 0.5)*v
        m = V1 + max(0.0, offR + 0.5)*u
        Xr = m[0] - 1
    def uvrect(a0, a1, b0, b1):
        return np.array([a0*u + b0*v, a1*u + b0*v, a1*u + b1*v, a0*u + b1*v])
    obs = {
        'O1': np.array([[0, L - 1], [1, L - 1], [1, L], [0, L]], float),
        'O15': np.array([[0, Yq - BIG], [1, Yq - BIG], [1, Yq], [0, Yq]], float),
        'O10': np.array([[Xr, L - 1], [Xr + BIG, L - 1], [Xr + BIG, L - 1 + BIG], [Xr, L - 1 + BIG]], float),
        'H3': uvrect(u3 - .5, u3 + .5, P3 + .5 - BIG, P3 + .5),
        'H8': uvrect(u8 - .5, u8 + .5, P8 + .5 - BIG, P8 + .5),
        'H0': uvrect(u0 - .5, u0 + .5, P0 + .5 - BIG, P0 + .5),
        'BL': uvrect(u3 - .5 - BIG, u3 - .5, -BIG, BIG),
        'BH': uvrect(u0 + .5, u0 + .5 + BIG, -BIG, BIG),
    }
    info.update(L=L, u3=u3, u8=u8, u0=u0, P3=P3, P8=P8, P0=P0, Yq=Yq, Xr=Xr)
    return obs, info

def normals_of(poly):
    e = np.roll(poly, -1, axis=0) - poly
    n = np.stack([-e[:, 1], e[:, 0]], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    return n[:2]          # rectangles/parallelograms: two directions suffice

def sq7(phi, cx, cy):
    """vertices (N,4,2) of S7."""
    cp, sp = np.cos(phi), np.sin(phi)
    V = []
    for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        V.append(np.stack([cx + (e1*cp - e2*sp)/2, cy + (e1*sp + e2*cp)/2], -1))
    return np.stack(V, 1)

def margin(phi, cx, cy, obs, L, detail=False):
    phi = np.atleast_1d(phi); cx = np.atleast_1d(cx); cy = np.atleast_1d(cy)
    V7 = sq7(phi, cx, cy)
    cont = np.minimum.reduce([V7[..., 0].min(1), V7[..., 1].min(1), L - V7[..., 0].max(1), L - V7[..., 1].max(1)])
    out = cont.copy(); parts = {'C': cont}
    cp, sp = np.cos(phi), np.sin(phi)
    ax7 = [np.stack([cp, sp], -1), np.stack([-sp, cp], -1)]
    for nm, P in obs.items():
        gap = np.full(len(phi), -np.inf)
        axes = ax7 + [np.broadcast_to(n, (len(phi), 2)) for n in normals_of(P)]
        for n in axes:
            p7 = np.einsum('nkd,nd->nk', V7, n)
            pO = np.einsum('kd,nd->nk', P, n)
            g = np.maximum(pO.min(1) - p7.max(1), p7.min(1) - pO.max(1))
            gap = np.maximum(gap, g)
        parts[nm] = gap
        out = np.minimum(out, gap)
    return (out, parts) if detail else out

def best_pose(obs, L, nsamp=400000, seed=0, topk=40, x0=None):
    rng = np.random.default_rng(seed)
    phi = rng.uniform(0, np.pi/2, nsamp); cx = rng.uniform(0.5, L - 0.5, nsamp); cy = rng.uniform(0.5, L - 0.5, nsamp)
    m = margin(phi, cx, cy, obs, L)
    idx = np.argsort(-m)[:topk]
    starts = [np.array([phi[i], cx[i], cy[i]]) for i in idx]
    if x0 is not None: starts.insert(0, np.array(x0))
    best = (-np.inf, None)
    fun = lambda z: -margin(z[0], z[1], z[2], obs, L)[0]
    for z in starts:
        r = minimize(fun, z, method='Nelder-Mead', options=dict(xatol=1e-11, fatol=1e-13, maxiter=4000))
        r = minimize(fun, r.x, method='Powell', options=dict(xtol=1e-11, ftol=1e-13, maxiter=4000))
        if -r.fun > best[0]: best = (-r.fun, r.x)
    return best

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else 'tight'
    E1pose = [0.6392056569382095, 1.430456380947585, 3.372493861493854]
    res = []
    if mode == 'tight':
        ths = [0.24, 0.26, 0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.84, 0.86, 0.87, 0.874,
               0.8755, TH0 - 1e-4, TH0 - 1e-5, TH0, TH0 + 1e-4, TH0 + 1e-3]
        for th in ths:
            obs, info = obstacles(th, general=True)
            t0 = time.time()
            m, z = best_pose(obs, info['L'], x0=E1pose)
            res.append(dict(th=th, L=info['L'], max_margin=m, pose=list(map(float, z)), offQ=info['offQ'], offR=info['offR']))
            print(f"th={th:.7f} L={info['L']:.6f} max margin={m:+.3e} pose={np.round(z, 6)} offQ={info['offQ']:+.3f} offR={info['offR']:+.3f} ({time.time()-t0:.0f}s)", flush=True)
    json.dump(res, open('../runs/relax_search_%s.json' % mode, 'w'), indent=1)
