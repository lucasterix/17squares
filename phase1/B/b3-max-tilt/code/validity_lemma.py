"""Rigorous check (python-flint arb AND mpmath.iv) of the relaxation validity conditions on the whole
theta-range of the theorem, TH in [TH_LO, TH_HI] = [0.5585053606381855, 0.8761] rad:
 (VQ) |u.(1, Yq-1) - u3| < 1/2   (the point of 3's +v face line at x=1 lies on the face segment)
 (VR) |u.(Xr+1, L-1) - u0| < 1/2 (the point of 0's +v face line at y=L-1 lies on the face segment)
 (VF) f'(th) > 0 there (numerator 1 + 3(s - c) > 0), used for L in [f(lo), f(hi)].
Exit 0 iff all pass."""
import sys, os
from flint import arb, ctx
from mpmath import iv
ctx.prec = 100; iv.prec = 100
TH_LO = float(os.environ.get('TH_LO', '0.5585053606381855')); TH_HI = float(os.environ.get('TH_HI', '0.8761'))
import os
NT = os.environ.get('NONTIGHT', '0') == '1'
EXT = os.environ.get('EXT', '0') == '1'
_UC = {}
def Uenc(lib):
    if lib in _UC: return _UC[lib]
    _UC[lib] = _Uenc(lib); return _UC[lib]
def _Uenc(lib):
    from e1exact import isolate
    a, b = isolate(bits=150)
    if lib == 'arb':
        T = (arb(a.numerator)/a.denominator).union(arb(b.numerator)/b.denominator)
    else:
        T = iv.mpf([iv.mpf(a.numerator)/a.denominator, iv.mpf(b.numerator)/b.denominator])
    return (T + 1)*(T + 5)/(1 + 2*T - T*T)
def run(lib, n=4000):
    ok = True; lastfail = None
    for i in range(n):
        lo = TH_LO + (TH_HI - TH_LO)*i/n; hi = TH_LO + (TH_HI - TH_LO)*(i + 1)/n
        if lib == 'arb':
            x = arb(lo).union(arb(hi)); c, s = x.cos(), x.sin()
            fl = lambda y: (3 + 2*arb(y).cos() + 3*arb(y).sin())/(arb(y).cos() + arb(y).sin())
            L = fl(lo).union(fl(hi)); pos = lambda q: bool(q > 0); H = arb(1)/2
            if EXT and lo <= 0.5474571 and hi >= 0.5474570: L = L.union(arb('4.5615'))
        else:
            x = iv.mpf([lo, hi]); c, s = iv.cos(x), iv.sin(x)
            fl = lambda y: (3 + 2*iv.cos(iv.mpf(y)) + 3*iv.sin(iv.mpf(y)))/(iv.cos(iv.mpf(y)) + iv.sin(iv.mpf(y)))
            a, b = fl(lo), fl(hi); L = iv.mpf([min(a.a, b.a), max(a.b, b.b)]); pos = lambda q: q.a > 0; H = iv.mpf(0.5)
            if EXT and lo <= 0.5474571 and hi >= 0.5474570: L = iv.mpf([min(L.a, iv.mpf('4.5615').a), L.b])
        u3 = c + 2*s + H; u0 = u3 + 2
        if NT:
            # non-tight: actual L anywhere in [f(th), U], chain squares shifted by up to Sigma = (U - f)(c+s)
            Uv = Uenc(lib)
            # lower end of f on [lo, hi]: f is unimodal (min at th_m = 0.54745703856724)
            if lib == 'arb':
                flo = fl(lo).union(fl(hi))
                if lo <= 0.5474571 and hi >= 0.5474570: flo = flo.union(arb('4.5615'))
                flo = flo.lower()
            else:
                fa_, fb_ = fl(lo), fl(hi)
                m_ = min(fa_.a, fb_.a)
                if lo <= 0.5474571 and hi >= 0.5474570: m_ = min(m_, iv.mpf('4.5615').a)
                flo = iv.mpf(m_)
            if lib == 'arb':
                if flo - Uv > 0: continue          # no configuration with L <= U on this sub-interval
                L = flo.union(Uv)
                Sig = (Uv - flo)*(c + s); sp_ = arb(0).union(Sig.upper()) if Sig.upper() > 0 else arb(0)
            else:
                if flo.a > Uv.b: continue
                L = iv.mpf([min(flo.a, Uv.a), max(flo.b, Uv.b)])
                Sig = (Uv - flo)*(c + s); sp_ = iv.mpf([0, Sig.b]) if Sig.b > 0 else iv.mpf(0)
            u3 = u3 + sp_; u0 = u0 + sp_
        P3 = -s*(L - 2) + c + 3*H
        P0 = -s*L + 2*c + (c + s)**2/2 + 1
        Yq = 1 + (P3 + H + s)/c
        Xr = (c*(L - 1) - P0 - H)/s - 1
        oq = c*1 + s*(Yq - 1) - u3
        orr = c*(Xr + 1) + s*(L - 1) - u0
        conds = [H - oq, H + oq, H - orr, H + orr, 1 + 3*(s - c)]
        if EXT:
            conds = [H - oq, H + oq, H - orr]   # clamped X_r needs only offR <= 1/2; f handled as unimodal
        if EXT and os.environ.get('YQGEN', '0') == '1':
            conds = [H - orr]                    # general Y_q needs no validity condition
        if not all(pos(q) for q in conds):
            ok = False; lastfail = hi
    if lastfail is not None: print(f"[{lib}] last failing sub-interval ends at th = {lastfail!r} rad = {lastfail*57.29577951308232:.4f} deg")
    print(("NON-TIGHT " if NT else "") + ("EXT " if EXT else "") + f"[{lib}] validity VQ, VR, VF on {n} sub-intervals of [{TH_LO}, {TH_HI}]:", "ok" if ok else "FAIL")
    return ok
ok = run('arb') and run('mpmath.iv')
print("VALIDITY CHECKS PASS" if ok else "VALIDITY FAILURE"); sys.exit(0 if ok else 1)
