"""
INDEPENDENT AUDIT OF THE GEOMETRIC CORE OF THE GAP-BAND THEOREM.

The proof in check_gapband.py derives the cell property from the separating
axis theorem.  This file NEVER uses the separating axis theorem.  It decides
overlap by Sutherland-Hodgman convex clipping of the two actual squares and
measuring the intersection AREA.  If the proof is right, two squares whose
centres lie in a common cell of the certified grid must always have positive
intersection area.

It tests the WHOLE chain, not the p-formula alone:
  * the wall inset  a_i in [w(th_i)/2, L - w(th_i)/2]  that gives a tilted
    square its eps,
  * the column/row widths C1 (boundary) and C2 (interior),
  * the boundary/interior distinction, which is where the theorem's strength
    comes from and where an error would hide.

Deterministic extremal placements (opposite corners of each cell, which
maximise |dx| and |dy| simultaneously) plus randomised search.
"""
import math, random

DEG = math.pi / 180.0
def w(t): return abs(math.cos(t)) + abs(math.sin(t))

# ---------- overlap by polygon clipping (independent of the SAT) ----------
def poly(cx, cy, t):
    c, s = math.cos(t), math.sin(t)
    return [(cx + c*x - s*y, cy + s*x + c*y) for x, y in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]

def clip(sub, cl):
    out = sub
    for i in range(len(cl)):
        A, B = cl[i], cl[(i+1) % len(cl)]
        ex, ey = B[0]-A[0], B[1]-A[1]
        inp, out = out, []
        if not inp: return []
        for j in range(len(inp)):
            P, Q = inp[j], inp[(j+1) % len(inp)]
            sp = ex*(P[1]-A[1]) - ey*(P[0]-A[0])
            sq = ex*(Q[1]-A[1]) - ey*(Q[0]-A[0])
            if sp >= 0: out.append(P)
            if (sp > 0) != (sq > 0) and sp != sq:
                u = sp/(sp-sq)
                out.append((P[0]+u*(Q[0]-P[0]), P[1]+u*(Q[1]-P[1])))
    return out

def inter_area(c1, t1, c2, t2):
    P = clip(poly(c1[0], c1[1], t1), poly(c2[0], c2[1], t2))
    if len(P) < 3: return 0.0
    return abs(sum(P[i][0]*P[(i+1) % len(P)][1] - P[(i+1) % len(P)][0]*P[i][1]
                   for i in range(len(P))))/2

# ---------------------------- the certified grid --------------------------
def run(delta, a, b, C1, C2, L, label, ntrial=40000, seed=1):
    print("\n=== %s ===" % label)
    print("D = [-%g,%g] u +-[%g,%g] deg ; C1=%.6f C2=%.6f ; L=%.6f" % (delta,delta,a,b,C1,C2,L))
    xs = [0.5, 0.5+C1, 0.5+C1+C2, 0.5+C1+2*C2, L-0.5]
    xs = [min(v, L-0.5) for v in xs]
    widths = [xs[i+1]-xs[i] for i in range(4)]
    print("column edges:", ["%.5f" % v for v in xs])
    print("column widths:", ["%.6f" % v for v in widths],
          " (need <= C1, C2, C2, C1)")
    assert widths[0] <= C1+1e-15 and widths[1] <= C2+1e-15 \
       and widths[2] <= C2+1e-15 and widths[3] <= C1+1e-15, "GRID DOES NOT COVER"

    # angle sample set: extremes of every band plus interior points
    angs = [0.0, delta, -delta, delta/2, a, b, (a+b)/2, -a, -b, -(a+b)/2]
    angs = [x*DEG for x in angs]

    # HALF-OPEN cells.  The proof partitions the centre range into
    # [x0,x1) [x1,x2) [x2,x3) [x3,x4], so two centres in one cell satisfy
    # |dx| < width  STRICTLY for the first three columns; for the last the
    # width is itself STRICTLY below C1 because L < 4.6756 <= 1+2C1+2C2.
    # We therefore retract each upper endpoint by ETA.  The value at the
    # closed corner is reported separately: there the squares merely TOUCH
    # (area 0, disjoint interiors, admissible), which is why the proof may
    # not use closed cells.
    ETA = 1e-9
    worst = (1e9, None); bad = 0; closed_zero = 0
    for ci in range(4):
        for cj in range(4):
            for t1 in angs:
                for t2 in angs:
                    e1, e2 = (w(t1)-1)/2, (w(t2)-1)/2   # each square's own inset
                    lox1, hix1 = max(xs[ci], 0.5+e1), min(xs[ci+1], L-0.5-e1)
                    lox2, hix2 = max(xs[ci], 0.5+e2), min(xs[ci+1], L-0.5-e2)
                    loy1, hiy1 = max(xs[cj], 0.5+e1), min(xs[cj+1], L-0.5-e1)
                    loy2, hiy2 = max(xs[cj], 0.5+e2), min(xs[cj+1], L-0.5-e2)
                    if lox1 > hix1 or lox2 > hix2 or loy1 > hiy1 or loy2 > hiy2:
                        continue
                    if inter_area((lox1, loy1), t1, (hix2, hiy2), t2) <= 0.0:
                        closed_zero += 1
                    for (px, qx) in ((lox1, hix2-ETA), (hix1-ETA, lox2)):
                        for (py, qy) in ((loy1, hiy2-ETA), (hiy1-ETA, loy2)):
                            A = inter_area((px, py), t1, (qx, qy), t2)
                            if A < worst[0]:
                                worst = (A, (ci, cj, math.degrees(t1), math.degrees(t2), px, py, qx, qy))
                            if A <= 0.0: bad += 1
    print("closed-cell corners that merely TOUCH (area 0, not a violation): %d" % closed_zero)
    print("deterministic extremal placements (half-open): %d with ZERO overlap" % bad)
    print("   smallest intersection area found = %.8f" % worst[0])
    if worst[1]:
        ci, cj, d1, d2, px, py, qx, qy = worst[1]
        print("   attained in cell (%d,%d) angles %.3f/%.3f deg at (%.5f,%.5f)-(%.5f,%.5f)"
              % (ci, cj, d1, d2, px, py, qx, qy))

    # ---- randomised search ----------------------------------------------
    rnd = random.Random(seed)
    def rand_ang():
        r = rnd.random()
        if r < 0.34: return rnd.uniform(-delta, delta)*DEG
        return rnd.uniform(a, b)*DEG * (1 if rnd.random() < .5 else -1)
    bad2 = 0; worst2 = 1e9
    for _ in range(ntrial):
        ci, cj = rnd.randrange(4), rnd.randrange(4)
        t1, t2 = rand_ang(), rand_ang()
        e1, e2 = (w(t1)-1)/2, (w(t2)-1)/2
        def samp(c, e):
            lo, hi = max(xs[c], 0.5+e), min(xs[c+1], L-0.5-e)
            return None if lo > hi else rnd.uniform(lo, hi)
        p = [samp(ci, e1), samp(cj, e1), samp(ci, e2), samp(cj, e2)]
        if any(v is None for v in p): continue
        A = inter_area((p[0], p[1]), t1, (p[2], p[3]), t2)
        worst2 = min(worst2, A)
        if A <= 0.0: bad2 += 1
    print("randomised trials: %d with ZERO overlap (of %d); min area %.8f"
          % (bad2, ntrial, worst2))
    ok = (bad == 0 and bad2 == 0)
    print("VERDICT: %s" % ("cell property holds on every sample" if ok
                           else "*** COUNTEREXAMPLE TO THE CELL PROPERTY ***"))
    return ok

if __name__ == "__main__":
    # constants are taken from the EXACT checker, not retyped by hand
    from fractions import Fraction as F
    import check_gapband as G
    def consts(delta, a, b):
        ok, d = G.certify(delta, a, b, F(46756, 10000), verbose=False)
        assert ok, "exact certificate does not hold for this box"
        C1 = G.floor_frac(min(d['alpha'], d['beta'], d['gamma']+d['eps'], d['pmp']+d['eps']))
        C2 = G.floor_frac(min(d['alpha'], d['beta'], d['gamma'], d['pmp']))
        return float(C1), float(C2)
    cA = consts(F(1, 2), 6, 7);        okA = run(0.5, 6, 7, *cA, 4.6756, "CERTIFICATE A (brief's box)")
    cB = consts(1, F(535, 100), 7);    okB = run(1.0, 5.35, 7, *cB, 4.6756, "CERTIFICATE B")
    cC = consts(F(1, 2), 6, F(72, 10)); okC = run(0.5, 6, 7.2, *cC, 4.6756, "CERTIFICATE C")
    # POSITIVE CONTROL: the audit must be able to SEE a separated pair.
    print("\n=== POSITIVE CONTROL (the audit must detect a real separation) ===")
    A = inter_area((0, 0), 0.0, (1.001, 0), 0.0)
    B = inter_area((0, 0), 0.0, (0.999, 0), 0.0)
    print("   two axis-parallel squares at dx=1.001 -> area %.8f (want 0)" % A)
    print("   two axis-parallel squares at dx=0.999 -> area %.8f (want >0)" % B)
    assert A == 0.0 and B > 0.0, "AUDIT TOOL IS BLIND"
    assert okA and okB and okC, "CELL PROPERTY VIOLATED"
    print("\nALL AUDITS PASSED")
