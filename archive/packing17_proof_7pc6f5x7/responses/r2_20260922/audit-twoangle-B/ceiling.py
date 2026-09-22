"""Mechanism ceiling W* of cor:thirteen and an exact extremal near-witness of the theorem's own relaxation.
All decisions exact (Fraction). Floats printed only for the eye."""
from fractions import Fraction as F
from sat_exact import *
import json

L = F(11689, 2500); s = F(3937, 4000); d = L - 4*s; g = L - 4; D = s + d; h = s - d
def f_of(w): return w - g*(w*w - 1)
def G(W): return f_of(W) + 1/W - D          # corollary needs G(W) > 0 ; ceiling W* is the root

lo, hi = F(121, 100), F(1211, 1000)
assert G(lo) > 0 and G(hi) < 0
for _ in range(80):
    mid = (lo + hi)/2
    if G(mid) > 0: lo = mid
    else: hi = mid
print("W* enclosure: [%s, %s]" % (float(lo), float(hi)), " width", float(hi-lo))
Wstar_lo, Wstar_hi = lo, hi
print("121/100 < W* : ", F(121,100) < Wstar_lo, " relative gap (W*-1.21)/1.21 ~", float((Wstar_lo - F(121,100))/F(121,100)))
# also the other alternative's ceiling: 2 f(W) = D  -> W2
lo2, hi2 = F(121,100), F(2)
assert 2*f_of(lo2) - D > 0 and 2*f_of(hi2) - D < 0
for _ in range(80):
    mid = (lo2+hi2)/2
    if 2*f_of(mid) - D > 0: lo2 = mid
    else: hi2 = mid
print("ceiling of alternative 1 (2f(W)=D): W ~", float(lo2), " (far away; alternative 2 is binding)")

# tilt (deg) at W*, for the eye
import math
tstar = math.asin(float(Wstar_lo)/math.sqrt(2)) - math.pi/4
print("tilt at W* ~ %.6f deg (vs 13.825996 at 121/100)" % math.degrees(tstar))

# --- exact rational rotation with w slightly above W* ---
best = None
from math import gcd
for m in range(2, 400):
    for n in range(1, m):
        if gcd(m, n) != 1 or (m - n) % 2 == 0: continue
        c = F(m*m - n*n, m*m + n*n); sn = F(2*m*n, m*m + n*n)
        for (a, b) in ((c, sn), (sn, c)):
            w = a + b
            if w >= Wstar_hi and (best is None or w < best[0]):
                best = (w, a, b, m, n)
w, c, sn, m, n = best
print("rational rotation just above W*: (c,s) = (%s, %s) from (m,n)=(%d,%d); w = %s ~ %.7f; w - W* < %.2e" % (c, sn, m, n, w, float(w), float(w - Wstar_lo)))
f = f_of(w)
assert G(w) <= 0, "need f + 1/w <= D so that the pair can be separated"
print("f(w) =", f, "~", float(f), "  D - f =", float(D - f), "  1/w =", float(1/w))

results = {}
for (k, r) in [(1, 1), (0, 0), (1, 0), (2, 2)]:
    z1 = (k*s + f/2, r*s + f/2)
    z2 = (z1[0] + (D - f), z1[1] + (D - f))
    Q1 = mk(z1[0], z1[1], c, sn); Q2 = mk(z2[0], z2[1], c, sn)
    ok, ax = disjoint_interiors(Q1, Q2)
    # fat intervals A_i = (x_i - f/2, x_i + f/2) inside the window [ks, (k+1)s+d]
    win = (k*s, (k+1)*s + d)
    A1 = (z1[0] - f/2, z1[0] + f/2); A2 = (z2[0] - f/2, z2[0] + f/2)
    inwin = A1[0] >= win[0] and A2[1] <= win[1]
    inf = max(abs(z2[0]-z1[0]), abs(z2[1]-z1[1]))
    p = p12(Q1, Q2)
    cont = in_container(Q1, L) and in_container(Q2, L)
    # pinned rectangles: C_i x B_j (i != k), B_i x C_j (j != r)
    C = [(i*s + d, (i+1)*s) for i in range(4)]
    B = [(j + g, j + 1) for j in range(4)]
    viol = []
    for Q, name in ((Q1, "Q1"), (Q2, "Q2")):
        for i in range(4):
            for j in range(4):
                if i != k and meets_open_rect(Q, C[i][0], C[i][1], B[j][0], B[j][1]):
                    viol.append((name, "C%d x B%d" % (i, j)))
                if j != r and meets_open_rect(Q, B[i][0], B[i][1], C[j][0], C[j][1]):
                    viol.append((name, "B%d x C%d" % (i, j)))
    # a concrete interior witness point for cell (1,1): (ks - 1/10, rs + 4/5)
    wit = None
    if (k, r) == (1, 1):
        px, py = k*s - F(1,10), r*s + F(4,5)
        wit = (str(px), str(py), contains_open_point(Q1, px, py), "in C_%d x C_%d" % (k-1, r),
               C[k-1][0] < px < C[k-1][1] and C[r][0] < py < C[r][1])
    results[str((k, r))] = dict(z1=[str(z1[0]), str(z1[1])], z2=[str(z2[0]), str(z2[1])], rotation=[str(c), str(sn)],
        disjoint=ok, axis=[str(ax[0]), str(ax[1])] if ok else None, inf_dist=str(inf), p12=str(p), inf_ge_p12=inf >= p,
        fat_intervals_in_window=inwin, in_container=cont, pinned_violations=viol, witness_point=wit)
    print("cell", (k, r), "disjoint", ok, "||dz||inf>=p12", inf >= p, "A_i in window", inwin, "container", cont,
          "pinned violations:", len(viol), viol[:4], "witness:", wit)
json.dump(dict(Wstar_lo=str(Wstar_lo), Wstar_hi=str(Wstar_hi), rotation=[str(c), str(sn)], w=str(w), f=str(f), cells=results),
          open("ceiling_witness.json", "w"), indent=1)
print("wrote ceiling_witness.json")
