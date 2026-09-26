"""FLOAT: pocket boundary of E1's branch in the (th, L)-plane: L_pocket(th) = min{L : exists phi with
W1(th,phi,L) >= 0 and W2(th,phi,L) >= 0} (obstacles as functions of (th, L), chain squares anchored at (1,2)),
compared with the chain curve f(th). Also Burns: g(b) (tight) and h(b) (bottom-anchored), exact formulas."""
import mpmath as mp
mp.mp.dps = 20
from w2d import W
def Fmax(th, L):
    # max over phi of min(W1, W2): golden-section on the crossing
    best = max((min(W(th, mp.radians(p), L)), p) for p in [30 + 0.25*k for k in range(61)])
    p0 = mp.radians(best[1])
    g = lambda ph: -min(W(th, ph, L))
    a, b = p0 - mp.radians(0.3), p0 + mp.radians(0.3)
    for _ in range(80):
        m1 = a + (b - a)*0.382; m2 = a + (b - a)*0.618
        if g(m1) < g(m2): b = m2
        else: a = m1
    return -g((a + b)/2)
f = lambda th: (3 + 2*mp.cos(th) + 3*mp.sin(th))/(mp.cos(th) + mp.sin(th))
th0 = mp.mpf('0.8760687339766656400253824')
print(" th(deg)    f(th)       L_pocket(th)   L_pocket-f")
rows = []
for d in [-3, -2, -1, -0.5, -0.2, 0, 0.2, 0.5, 1, 2]:
    th = th0 + mp.radians(d)
    a, b = f(th) - mp.mpf('0.2'), f(th) + mp.mpf('0.2')
    for _ in range(45):
        m = (a + b)/2
        if Fmax(th, m) >= 0: b = m
        else: a = m
    Lp = (a + b)/2
    rows.append((d, Lp))
    print(f"{float(mp.degrees(th)):9.4f}  {float(f(th)):.7f}  {float(Lp):.7f}   {float(Lp - f(th)):+.2e}")
import json
json.dump([[float(mp.degrees(th0 + mp.radians(d))), float(f(th0 + mp.radians(d))), float(Lp)] for d, Lp in rows],
          open('../runs/pocket_region_float.json', 'w'), indent=1)
