"""rev-b3: all real roots of PT in (0,1) = all block angles where the E1-branch pocket system W1=W2=0 closes.
For each: solve for w (common root of N1,N2), reconstruct S7's centre (a=a_lo, b=b_hi), and evaluate the referee's
full relaxed-pocket margin (FLOAT) -> is there a second E1-branch closing point below th0 that is relaxed-feasible?"""
import sympy as sp, math, numpy as np
import mpmath as mp
from rev_relax_search import obstacles, margin, f
mp.mp.dps = 40
t, w = sp.symbols('t w')
PT = [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]
PTe = sum(a*t**(18 - i) for i, a in enumerate(PT))
rts = [r for r in sp.Poly(PTe, t).real_roots()]
print("real roots of PT:", [float(r) for r in rts])
c = (1 - t**2)/(1 + t**2); s = 2*t/(1 + t**2)
L = (t + 1)*(t + 5)/(1 + 2*t - t**2)
P3 = -s*(L - 2) + c + sp.Rational(3, 2); P8 = -s*(L - 1) + 2*c + sp.Rational(3, 2)
P0 = -s*(L - (c + s)/2) + c*(2 + (c + s)/2) + 1
Yq = (P3 + sp.Rational(1, 2) + s)/c + 1; Xr = (c*(L - 1) - P0 - sp.Rational(1, 2))/s - 1
cp = (1 - w**2)/(1 + w**2); spp = 2*w/(1 + w**2)
sig = spp*c - cp*s; kap = cp*c + spp*s; H = sp.Rational(1, 2)
alo = cp + spp*Yq + H; ahi = cp*Xr + spp*(L - 1) - H; bhi = -spp + cp*(L - 1) - H
W1 = sp.together(ahi - alo); W2 = sp.together(sig*(alo + H) + kap*(bhi - H) - P8 - H)
N1 = sp.fraction(sp.factor(W1))[0]; N2 = sp.fraction(sp.factor(W2))[0]
for r in rts:
    tv = float(r)
    if not (0 < tv < 1): continue
    th = 2*math.atan(tv)
    p1 = sp.Poly(N1.subs(t, sp.Float(sp.N(r, 40), 40)), w); p2 = sp.Poly(N2.subs(t, sp.Float(sp.N(r, 40), 40)), w)
    ws = [complex(z) for z in sp.Poly(p1, w).nroots(n=30)]
    for wz in ws:
        if abs(wz.imag) > 1e-8: continue
        wv = wz.real
        if abs(complex(p2.eval(wv))) > 1e-6: continue
        phi = 2*math.atan(wv) % (math.pi/2)
        phi_raw = 2*math.atan(wv)
        cpv, spv = math.cos(phi_raw), math.sin(phi_raw)
        subs = {t: tv, w: wv}
        a_ = float(alo.subs(subs)); b_ = float(bhi.subs(subs))
        cx = a_*cpv - b_*spv; cy = a_*spv + b_*cpv
        obs, info = obstacles(th, general=False)
        m, parts = margin(phi_raw, cx, cy, obs, info['L'], detail=True)
        print(f"t={tv:.12f} th={math.degrees(th):.6f}deg L=f={f(th):.8f} w={wv:+.8f} phi={math.degrees(phi_raw):.4f}deg C=({cx:.5f},{cy:.5f}) "
              f"margin={float(m[0]):+.3e} parts={ {k: round(float(v[0]), 4) for k, v in parts.items()} } offQ={info['offQ']:+.3f} offR={info['offR']:+.3f}")
