"""Independent Fraction-only replay of thm:negative (e) and the two-square witness (f).
Own separating-axis code and own chord profile (edge-inequality method, NOT the master's
min(1/c,(w/2-|x-z|)/(ct)) formula).  Every decision is exact.  Floats printed only for the eye.
Convention (R6): rectangles C_k x B_l etc. are OPEN; a square's interior is OPEN; SAT with
non-strict comparison max(P)<=min(R) certifies int(P) ∩ int(R) = ∅ (touching allowed).
"""
from fractions import Fraction as F
import json, sys

V = F(11689, 2500); s = F(3937, 4000); d = V - 4*s; g = V - 4; D = s + d
C = [(k*s + d, (k+1)*s) for k in range(4)]
B = [(F(k) + g, F(k+1)) for k in range(4)]
assert 0 < d < s < 1 and 0 < g < 1 and V == 4 + g == 4*s + d
assert 7071**2 < 2*5000**2 and g + d == F(7071, 5000)          # gamma+d < sqrt2, exact

def square(centre, u):                       # u=(ux,uy) unit edge direction, v = rot90(u)
    ux, uy = u; assert ux*ux + uy*uy == 1
    v = (-uy, ux); x0, y0 = centre; h = F(1, 2)
    verts = [(x0 + a*ux + b*v[0], y0 + a*uy + b*v[1]) for a in (-h, h) for b in (-h, h)]
    return dict(c=centre, u=u, v=v, verts=verts)

def inside_open(Q, pt):                      # strict interior test
    ox, oy = pt[0] - Q['c'][0], pt[1] - Q['c'][1]
    pu = Q['u'][0]*ox + Q['u'][1]*oy; pv = Q['v'][0]*ox + Q['v'][1]*oy
    return abs(pu) < F(1, 2) and abs(pv) < F(1, 2), (pu, pv)

def sat(P, R, axes):
    """Return a separating axis (proves disjoint interiors) or None (no conclusion)."""
    for ax in axes:
        p = [ax[0]*x + ax[1]*y for x, y in P]; r = [ax[0]*x + ax[1]*y for x, y in R]
        if max(p) <= min(r) or max(r) <= min(p):
            return ax
    return None

def rect(xi, yi):
    (x0, x1), (y0, y1) = xi, yi
    return [(x0, y0), (x0, y1), (x1, y0), (x1, y1)]

def axes_for(Q):
    return [(F(1), F(0)), (F(0), F(1)), Q['u'], Q['v']]

def chord_v(Q, x):
    """Length of the OPEN vertical interior chord at abscissa x (0 if x is outside the open projection).
    Edge-inequality method: |u.(z-z0)|<=1/2, |v.(z-z0)|<=1/2 each give a y-interval."""
    X = x - Q['c'][0]; lo = []; hi = []
    for n in (Q['u'], Q['v']):
        nx, ny = n
        if ny == 0:
            if abs(nx*X) >= F(1, 2): return F(0)
            continue
        a, b = (-F(1, 2) - nx*X)/ny, (F(1, 2) - nx*X)/ny
        lo.append(min(a, b)); hi.append(max(a, b))
    L_ = max(lo); H_ = min(hi)
    return max(F(0), H_ - L_)

def chord_h(Q, y):
    Qt = dict(c=(Q['c'][1], Q['c'][0]), u=(Q['u'][1], Q['u'][0]), v=(Q['v'][1], Q['v'][0]))
    return chord_v(Qt, y)

def budget_max(Qs, interval, chordf):
    """Exact sup over the CLOSED interval of the sum of chord lengths: piecewise linear with
    breakpoints at vertex abscissae, so max is attained at a knot or an endpoint."""
    lo, hi = interval
    knots = {lo, hi}
    for Q in Qs:
        for (vx, vy) in Q['verts']:
            t = vx if chordf is chord_v else vy
            if lo < t < hi: knots.add(t)
    return max(sum(chordf(Q, t) for Q in Qs) for t in sorted(knots)), sorted(knots)

out = {}
# ------------------------------------------------------------------ (e) thm:negative
p = F(67, 50); Qe = square((p, p), (F(21, 29), F(-20, 29)))
assert all(0 <= x <= V and 0 <= y <= V for x, y in Qe['verts'])
axe = axes_for(Qe)
grid = []; done = 0
for k in range(4):
    for l in range(4):
        ax = sat(Qe['verts'], rect(C[k], C[l]), axe); done += 1
        grid.append((k, l, ax)); assert ax is not None, ("grid", k, l)
print(f"(e) grid rectangles C_k x C_l separated: {done}/16")
pinned = []; done = 0
for k in (1, 2, 3):
    for l in range(4):
        ax = sat(Qe['verts'], rect(C[k], B[l]), axe); done += 1
        pinned.append(("C%d x B%d" % (k, l), ax)); assert ax is not None
for k in range(4):
    for l in (1, 2, 3):
        ax = sat(Qe['verts'], rect(B[k], C[l]), axe); done += 1
        pinned.append(("B%d x C%d" % (k, l), ax)); assert ax is not None
print(f"(e) pinned rectangles (hole (0,0)) separated: {done}/24")
# chord budgets (single square): <= gamma on closed C_1,C_2,C_3 ; <= gamma+1 everywhere
bud_e = []
for k in (1, 2, 3):
    mv, _ = budget_max([Qe], C[k], chord_v); mh, _ = budget_max([Qe], C[k], chord_h)
    assert mv <= g and mh <= g; bud_e.append((k, mv, mh))
maxchord_v, _ = budget_max([Qe], (p - 1, p + 1), chord_v)   # whole projection inside
maxchord_h, _ = budget_max([Qe], (p - 1, p + 1), chord_h)
assert maxchord_v == maxchord_h == F(29, 21) < 1 + g
print(f"(e) chord <= gamma on C_1..C_3 both directions: 6/6 ; max chord 29/21 < 1+gamma")
# analytic constants stated in thm:negative
c, a = F(21, 29), F(20, 29)
assert (c + a)*(p - s) == F(58343, 116000) > F(1, 2)
fat = (c + a) - g*2*c*a
assert (p - fat/2, p + fat/2) == (F(102024, 105125), F(179711, 105125))
assert 0 < p - fat/2 < s and s < p + fat/2 < s + d
# vertical chord on x in C_1 lies in [406797/400000, 11661/7000]: recompute by my method
def vchord_bounds(Q, x):
    X = x - Q['c'][0]; lo=[]; hi=[]
    for nx, ny in (Q['u'], Q['v']):
        a_, b_ = (-F(1,2) - nx*X)/ny, (F(1,2) - nx*X)/ny
        lo.append(min(a_,b_)); hi.append(max(a_,b_))
    return Q['c'][1] + max(lo), Q['c'][1] + min(hi)
ylo_at_left, yhi_at_left = vchord_bounds(Qe, s + d)
assert ylo_at_left == F(406797, 400000) and yhi_at_left == F(11661, 7000)
assert 1 <= ylo_at_left and yhi_at_left <= 1 + g
# monotone in X on C_1 (check at both ends and that lower increases / upper decreases)
ylo_r, yhi_r = vchord_bounds(Qe, 2*s)
assert ylo_r >= ylo_at_left and yhi_r <= yhi_at_left and ylo_r <= yhi_r
print("(e) analytic constants of thm:negative reproduced exactly: 5/5")
# sanity instance of thm:anisotropic: exhibit interior points in C_0 x B_l and B_k x C_0
pt1 = (F(98, 100), F(999, 1000)); ok1, _ = inside_open(Qe, pt1)
assert ok1 and C[0][0] < pt1[0] < C[0][1] and B[0][0] < pt1[1] < B[0][1]
pt2 = (pt1[1], pt1[0]); ok2, _ = inside_open(Qe, pt2)
assert ok2 and B[0][0] < pt2[0] < B[0][1] and C[0][0] < pt2[1] < C[0][1]
print("(e) anisotropic instance: int Q meets C_0 x B_0 and B_0 x C_0 (explicit rational points)")
out['e'] = dict(grid=[(k,l,[str(v) for v in ax]) for k,l,ax in grid],
                pinned=[(n,[str(v) for v in ax]) for n,ax in pinned],
                budgets_C123=[(k,str(mv),str(mh)) for k,mv,mh in bud_e],
                fat=[str(p-fat/2), str(p+fat/2)], hit_points=[[str(v) for v in pt1],[str(v) for v in pt2]])

# ------------------------------------------------------------------ (f) two-square witness
cc, tt = F(4, 5), F(3, 5); w = cc + tt; fat2 = w - g*2*cc*tt
p1, p2 = s + fat2/2, 2*s + d - fat2/2
assert (p1, p2) == (F(679981, 500000), F(582847, 250000))
Q1 = square((p1, p1), (cc, tt)); Q2 = square((p2, p2), (cc, tt))
assert all(0 <= x <= V and 0 <= y <= V for Q in (Q1, Q2) for x, y in Q['verts'])
ax12 = sat(Q1['verts'], Q2['verts'], axes_for(Q1)); assert ax12 is not None
print("(f) containment 8/8 vertices; pair separation axis:", ax12)
done = 0; gridf = []
for i, Q in enumerate((Q1, Q2)):
    for k in range(4):
        for l in range(4):
            ax = sat(Q['verts'], rect(C[k], C[l]), axes_for(Q)); done += 1
            assert ax is not None, (i, k, l); gridf.append((i, k, l, [str(v) for v in ax]))
print(f"(f) grid rectangles separated: {done}/32")
budf = []
for k in range(4):
    bound = g + (1 if k == 1 else 0)
    mv, kv = budget_max([Q1, Q2], C[k], chord_v)
    mh, kh = budget_max([Q1, Q2], C[k], chord_h)
    assert mv <= bound and mh <= bound, (k, mv, mh, bound)
    budf.append(dict(k=k, max_v=str(mv), max_h=str(mh), bound=str(bound), knots_v=[str(t) for t in kv]))
    print(f"(f) column/row {k}: max sum v={mv} (~{float(mv):.6f}) h={mh} bound={bound} (~{float(bound):.6f}) knots={len(kv)}")
print("(f) chord budgets: 4/4 columns and 4/4 rows within bound")
bad = (F(42, 25), F(49, 50))
assert B[1][0] < bad[0] < B[1][1] and C[0][0] < bad[1] < C[0][1]
okb, prods = inside_open(Q1, bad)
assert okb and prods == (F(70133, 2500000), F(-1239981, 2500000))
print("(f) rejection point (42/25,49/50) in B_1 x C_0, strictly inside Q1: local coords", prods)
# full pinned tally for hole (1,1): which of the 24 rectangles fail SAT, per square
fails = []
for i, Q in enumerate((Q1, Q2)):
    for k in range(4):
        for l in range(4):
            if k != 1 and sat(Q['verts'], rect(C[k], B[l]), axes_for(Q)) is None: fails.append((i, "C%d x B%d" % (k, l)))
            if l != 1 and sat(Q['verts'], rect(B[k], C[l]), axes_for(Q)) is None: fails.append((i, "B%d x C%d" % (k, l)))
print("(f) pinned rectangles (hole (1,1)) with NO separating axis, tested 48/48:", fails)
# exhibit an interior witness point for each failure (SAT failure alone is not a proof of overlap)
def find_interior(Q, xi, yi, N=64):
    (x0,x1),(y0,y1) = xi, yi
    for i in range(1, N):
        for j in range(1, N):
            pt = (x0 + (x1-x0)*F(i,N), y0 + (y1-y0)*F(j,N))
            if inside_open(Q, pt)[0]: return pt
    return None
wit = {}
for i, name in fails:
    Q = (Q1, Q2)[i]; A_, kk, _, B_, ll = name[0], int(name[1]), None, name[5], int(name[6])
    xi = C[kk] if A_ == 'C' else B[kk]; yi = B[ll] if B_ == 'B' else C[ll]
    pt = find_interior(Q, xi, yi); wit[f"Q{i+1}:{name}"] = None if pt is None else [str(v) for v in pt]
print("(f) interior witness points for each failed pinned rectangle:", wit)
out['f'] = dict(grid=gridf, budgets=budf, rejection=dict(point=[str(v) for v in bad], local=[str(v) for v in prods]),
                pinned_failures=fails, pinned_witness_points=wit, pair_axis=[str(v) for v in ax12])
json.dump(out, open(sys.argv[1], 'w'), indent=1)
print("ALL EXACT CHECKS PASSED; certificate written")
