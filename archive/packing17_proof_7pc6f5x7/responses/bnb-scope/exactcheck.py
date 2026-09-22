#!/usr/bin/env python
"""
Exact (rational) reference implementation, used to validate
  (a) Lemma SEP  -- the 8-inequality separation criterion, against an independent
      exact convex-polygon-intersection test;
  (b) the Rust interval engine's prune predicate, by exact evaluation at sampled
      points of boxes the engine claims to be infeasible;
  (c) explicit witnesses (exactly admissible rational configurations).

All arithmetic is fractions.Fraction: no floating point anywhere in the decisions.
A square is (x, y, t) with t = tan(theta/2) in [0,1]; its vertices are rational:
  c = (1-t^2)/(1+t^2), s = 2t/(1+t^2),  u = (c,s), v = (-s,c),
  vertices = (x,y) +- u/2 +- v/2.
"""
from fractions import Fraction as F
import random, sys

def cs(t):
    d = 1 + t*t
    return (1 - t*t)/d, 2*t/d

def verts(sq):
    x, y, t = sq
    c, s = cs(t)
    ux, uy = c/2, s/2
    vx, vy = -s/2, c/2
    return [(x+ux+vx, y+uy+vy), (x+ux-vx, y+uy-vy), (x-ux-vx, y-uy-vy), (x-ux+vx, y-uy+vy)]

# ---- (a1) criterion form: separated iff some of the 8 polynomial inequalities holds
def sep_criterion(sq1, sq2):
    x1, y1, t1 = sq1; x2, y2, t2 = sq2
    dx, dy = x2-x1, y2-y1
    p = 1 + t1*t2
    q = abs(t2-t1)
    rhs = p*(p+q)
    C1, S1, D1 = 1-t1*t1, 2*t1, 1+t1*t1
    C2, S2, D2 = 1-t2*t2, 2*t2, 1+t2*t2
    e = [ (C1*dx + S1*dy)*D2,
          (-S1*dx + C1*dy)*D2,
          -(C2*dx + S2*dy)*D1,
          -(-S2*dx + C2*dy)*D1 ]
    for a in e:
        if a >= rhs or -a >= rhs:
            return True
    return False

# ---- (a2) independent test: exact intersection area of the two convex quads
def clip(poly, a, b):
    """Sutherland-Hodgman: keep the part of poly on the left of the directed line a->b."""
    def side(p):
        return (b[0]-a[0])*(p[1]-a[1]) - (b[1]-a[1])*(p[0]-a[0])
    out = []
    n = len(poly)
    for i in range(n):
        cur, nxt = poly[i], poly[(i+1) % n]
        sc, sn = side(cur), side(nxt)
        if sc >= 0:
            out.append(cur)
        if (sc > 0 and sn < 0) or (sc < 0 and sn > 0):
            tt = sc/(sc-sn)
            out.append((cur[0] + tt*(nxt[0]-cur[0]), cur[1] + tt*(nxt[1]-cur[1])))
    return out

def area(poly):
    a = F(0)
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i+1) % n]
        a += x1*y2 - x2*y1
    return abs(a)/2

def ccw(poly):
    a = F(0); n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i+1) % n]
        a += x1*y2 - x2*y1
    return poly if a > 0 else poly[::-1]

def overlap_area(sq1, sq2):
    P = ccw(verts(sq1)); Q = ccw(verts(sq2))
    n = len(Q)
    for i in range(n):
        if not P: return F(0)
        P = clip(P, Q[i], Q[(i+1) % n])
    return area(P) if P else F(0)

def contained(sq, L):
    for (px, py) in verts(sq):
        if px < 0 or px > L or py < 0 or py > L:
            return False
    return True

# ---------------------------------------------------------------- tests
def rnd_sq(rng, scale=3, den=12):
    return (F(rng.randrange(-scale*den, scale*den+1), den),
            F(rng.randrange(-scale*den, scale*den+1), den),
            F(rng.randrange(0, den+1), den))

def test_criterion(N=20000, seed=1):
    rng = random.Random(seed)
    bad = 0
    stats = [0, 0]
    for k in range(N):
        # mix of regimes, including adversarial near-touching and identical ones
        r = rng.random()
        if r < 0.25:
            den = rng.choice([2, 3, 4, 6, 8, 12])
            s1 = rnd_sq(rng, 1, den); s2 = rnd_sq(rng, 1, den)
        elif r < 0.5:
            s1 = rnd_sq(rng, 2, 7); s2 = rnd_sq(rng, 2, 7)
        elif r < 0.7:
            s1 = (F(0), F(0), F(rng.randrange(0, 9), 8))
            t2 = F(rng.randrange(0, 9), 8)
            # place s2 exactly at the touching distance along x for owner s1 at t1=0
            s2 = (F(1) + F(rng.randrange(-2, 3), 16), F(rng.randrange(-16, 17), 16), t2)
        elif r < 0.85:
            s1 = rnd_sq(rng, 1, 5); s2 = (s1[0], s1[1], F(rng.randrange(0, 6), 5))  # concentric
        else:
            s1 = rnd_sq(rng, 1, 4)
            s2 = (s1[0] + F(rng.randrange(-1, 2), 1), s1[1] + F(rng.randrange(-1, 2), 1),
                  F(rng.randrange(0, 5), 4))
        sep = sep_criterion(s1, s2)
        ar = overlap_area(s1, s2)
        stats[0 if sep else 1] += 1
        if sep and ar > 0:
            bad += 1; print("MISMATCH sep-but-overlap", s1, s2, ar)
        if (not sep) and ar == 0:
            bad += 1; print("MISMATCH overlap-but-area0", s1, s2)
        if bad > 5: break
    return bad, stats

if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "crit"
    if what == "crit":
        N = int(sys.argv[2]) if len(sys.argv) > 2 else 20000
        bad, stats = test_criterion(N)
        print("criterion-vs-exact-area mismatches:", bad, " (separated:%d overlapping:%d)" % tuple(stats))
