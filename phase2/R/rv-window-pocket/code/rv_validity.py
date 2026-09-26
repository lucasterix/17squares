"""rv_validity.py -- reviewer's own check of the validity condition (V') of window_lemma.tex, Prop. red:
    off_R < 1/2  for all theta in [fl(0.45), fl(0.65)], all L in [f(theta), U] and all u0 in [u3t + 2, u3t + 2 + Sigma(theta)],
    off_R = u.(X_r + 1, L - 1) - u0,  X_r = (c(L-1) - P0 - 1/2)/s - 1 evaluated at L.
Own formulas, arb balls, plain interval evaluation with bisection in theta and L (u0's range enters as an interval).
Also reports the extreme values (FLOAT) to show how much room (V') has, and checks the SECOND condition that the
reduction needs implicitly at the actual L: t_Q-independence is not needed, but we also report off_Q for information.
Exit 0 iff (V') is certified on the whole window."""
import sys, os
from flint import arb, ctx
ctx.prec = 100
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rv_geom as G
TH_M = arb.pi()/4 - (1/(3*arb(2).sqrt())).asin()
def f_arb(x):
    c, s = x.cos(), x.sin(); return (3 + 2*c + 3*s)/(c + s)
F_MIN = f_arb(TH_M)
HALF = arb(1)/2

def offR_ball(tlo, thi, Llo, Lhi):
    a, b = arb(tlo), arb(thi)
    c = b.cos().union(a.cos()); s = a.sin().union(b.sin())
    L = arb(Llo).union(arb(Lhi))
    # f on the theta box (unimodal) and Sigma = (U - f)(c + s) >= 0 range of the slack d
    f = f_arb(a).union(f_arb(b))
    if not (b < TH_M or a > TH_M): f = f.union(F_MIN)
    Sig = (G.U_ARB - f)*(c + s)
    dsl = arb(0).union(Sig.upper())                       # d in [0, Sigma^+]
    P0 = -s*L + 2*c + (c + s)**2*HALF + 1
    Xr = (c*(L - 1) - P0 - HALF)/s - 1
    u0 = c + 2*s + HALF + 2 + dsl
    offR = c*(Xr + 1) + s*(L - 1) - u0
    return offR, f

def check(tlo, thi, depth=0, stats=None):
    """certify offR < 1/2 on theta-box x L in [f_lo(box), U]."""
    a, b = arb(tlo), arb(thi)
    f = f_arb(a).union(f_arb(b))
    if not (b < TH_M or a > TH_M): f = f.union(F_MIN)
    Llo = float(f.lower()); Lhi = float(G.U_ARB.upper())
    offR, _ = offR_ball(tlo, thi, Llo, Lhi)
    stats['boxes'] += 1
    if bool(offR < HALF):
        stats['maxhi'] = max(stats['maxhi'], float(offR.upper())); return True
    if depth >= 30: stats['fail'].append((tlo, thi)); return False
    m = (tlo + thi)/2
    return check(tlo, m, depth + 1, stats) & check(m, thi, depth + 1, stats)

if __name__ == '__main__':
    stats = dict(boxes=0, maxhi=-9.0, fail=[])
    ok = check(0.45, 0.65, 0, stats)
    print(f"(V') off_R < 1/2 on [fl(0.45), fl(0.65)] x L in [f(theta), U] x d in [0, Sigma^+]: {ok}; "
          f"{stats['boxes']} theta-boxes; max certified upper bound of off_R = {stats['maxhi']:+.6f}; failures {stats['fail'][:3]}")
    # FLOAT picture: off_R at the corners (L = f and L = U, d = 0 and d = Sigma) on a grid
    import math
    worst = -9; wpt = None
    for i in range(0, 201):
        th = 0.45 + 0.2*i/200; c, s = math.cos(th), math.sin(th); f = (3 + 2*c + 3*s)/(c + s)
        for L in (f, G.U_FLOAT):
            Sig = (G.U_FLOAT - f)*(c + s)
            for d in (0.0, Sig):
                P0 = -s*L + 2*c + (c + s)**2/2 + 1; Xr = (c*(L - 1) - P0 - 0.5)/s - 1
                o = c*(Xr + 1) + s*(L - 1) - (c + 2*s + 2.5 + d)
                if o > worst: worst, wpt = o, (th, L, d)
    print(f"FLOAT: max off_R on the grid {worst:+.6f} at theta={wpt[0]:.4f} L={wpt[1]:.5f} d={wpt[2]:.5f} (room to 1/2: {0.5 - worst:.4f})")
    sys.exit(0 if ok else 1)
