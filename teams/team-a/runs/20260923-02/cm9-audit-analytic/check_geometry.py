#!/usr/bin/env python3
"""Independent exact geometry sanity replay for the CM9 audit.

Author: Team A auditor cm9-audit-analytic.  Imports nothing from the producer.
Squares use exactly rational rotations (Pythagorean (m,n)), so every chord is
computed exactly by intersecting the probe line with the four actual edges of
the rotated square (no closed-form chord formula is used for the 'actual'
value).  FINITE SAMPLES ONLY: this is a sanity check of the analytic lemmas,
not continuum coverage (the continuum is covered by the written proofs in the
audit report).

Replay (from the worktree root):
    /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/cm9-audit-analytic/check_geometry.py
Expected last line: ALL_GEOMETRY_CHECKS_PASS ...
Deterministic (fixed seed).  Never run with python -O.
"""
from fractions import Fraction as F
import random
import sys

if not __debug__:
    sys.exit("refusing to run with -O")

V = F(11689, 2500)
W = F(2289, 2000)
b = 1 / W
E = (W - 1) ** 2 / 2
q = 1 - E - F(1, 10**6)
G = V - 2 - 2 * b
w0 = 1 / G
D = max(V - 1 - F(5, 2) * b - q, G / 2)
T = W * W - 1

rng = random.Random(20260923)
COUNT = {}


def tick(k):
    COUNT[k] = COUNT.get(k, 0) + 1


def rot(m, n, sx=1, sy=1, swap=False):
    """exact rational (cos, sin) of a rotation; signs/swap give all quadrants"""
    r = m * m + n * n
    c, s = F(m * m - n * n, r), F(2 * m * n, r)
    if swap:
        c, s = s, c
    return c * sx, s * sy


def vertices(px, py, c, s):
    out = []
    for a, bb in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
        # centre + (a/2) e1 + (bb/2) e2, e1=(c,s), e2=(-s,c)
        out.append((px + F(a, 2) * c - F(bb, 2) * s, py + F(a, 2) * s + F(bb, 2) * c))
    return out


def actual_chord(x0, verts):
    """length of {x=x0} intersected with the INTERIOR of the convex polygon"""
    xs = [v[0] for v in verts]
    if x0 <= min(xs) or x0 >= max(xs):
        return F(0)  # supporting or missing line: empty interior chord
    ys = []
    for i in range(4):
        (x1, y1), (x2, y2) = verts[i], verts[(i + 1) % 4]
        if x1 == x2:
            continue  # a vertical edge cannot meet x0 strictly inside (x0 not extreme)
        if min(x1, x2) <= x0 <= max(x1, x2):
            ys.append(y1 + (y2 - y1) * (x0 - x1) / (x2 - x1))
    return max(ys) - min(ys)


def width(c, s):
    return abs(c) + abs(s)


def formula_chord(c, s, d):
    """the article's profile (Lemma chord), in unsigned (cu >= su >= 0) form"""
    cu, su = max(abs(c), abs(s)), min(abs(c), abs(s))
    w = cu + su
    if su == 0:
        return F(1) if d < F(1, 2) else F(0)
    if d <= (cu - su) / 2:
        return 1 / cu
    if d < w / 2:
        return (w / 2 - d) / (cu * su)
    return F(0)


def ell(hh, w):
    return w - hh * (w * w - 1)


# rotation pools --------------------------------------------------------------
pool_all, pool_small, pool_pin = [], [], []
for m in range(1, 70):
    for n in range(0, m):
        c, s = rot(m, n)
        if c < s or c <= 0:
            continue
        w = c + s
        pool_all.append((m, n))
        if w <= W:
            pool_small.append((m, n))
        if w0 <= w <= W:
            pool_pin.append((m, n))
assert pool_small and pool_pin
tick("pools")


def random_orientation(pool):
    m, n = rng.choice(pool)
    return rot(m, n, rng.choice((1, -1)), rng.choice((1, -1)), rng.choice((False, True)))


# A. chord formula versus actual edge intersection ---------------------------
for _ in range(1500):
    c, s = random_orientation(pool_all)
    cu, su = max(abs(c), abs(s)), min(abs(c), abs(s))
    w = cu + su
    px = w / 2 + F(rng.randrange(0, 10**6), 10**6) * (V - w)
    verts = vertices(px, F(7, 3), c, s)
    ds = [F(0), (cu - su) / 2, w / 2 - cu * su, w / 2, w / 2 + F(1, 10**9),
          w / 2 - F(1, 10**9), F(1, 2), F(rng.randrange(0, 10**6), 10**6)]
    for d in ds:
        for sign in (1, -1):
            x0 = px + sign * d
            a = actual_chord(x0, verts)
            assert a == formula_chord(c, s, d), (c, s, d)
            tick("A chord formula (exact edge intersection)")
            if su > 0 and d < w / 2:
                # threshold form: chord >= h iff d <= ell_h(w)/2, for h in (0,1]
                for hh in (F(1), F(1, 2), F(1, 7), 1 / W):
                    assert (a >= hh) == (d <= ell(hh, w) / 2)
                    tick("A threshold iff")

# B. four-line mass lemma on random admissible probe sets --------------------


def random_probes():
    # q0=q, q3=V-q, consecutive gaps <= q, strictly increasing
    while True:
        q1 = q + F(rng.randrange(1, 10**6), 10**6) * q
        q2 = q1 + F(rng.randrange(1, 10**6), 10**6) * q
        if q2 < V - q and (V - q) - q2 <= q:
            return [q, q1, q2, V - q]


def adversarial_centres(w, probes):
    cs = [w / 2, V - w / 2]
    for j in range(3):
        cs.append((probes[j] + probes[j + 1]) / 2)  # window centred in a gap
        for x in (probes[j], probes[j + 1]):
            for off in (w / 2, F(1, 2), w / 2 - (w * w - 1) / 2):
                cs += [x + off, x - off]  # probe on support line / window end
    return [p for p in cs if w / 2 <= p <= V - w / 2]


minimum_seen = None
for _ in range(600):
    probes = random_probes()
    for _ in range(4):
        c, s = random_orientation(pool_small)
        w = width(c, s)
        centres = adversarial_centres(w, probes)
        centres += [w / 2 + F(rng.randrange(0, 10**6), 10**6) * (V - w) for _ in range(3)]
        for px in centres:
            verts = vertices(px, F(5, 2), c, s)
            chords = [actual_chord(x, verts) for x in probes]
            tot = sum(chords)
            assert tot >= 1, (c, s, px, probes, chords)
            tick("B mass >= 1")
            if max(chords) < 1:
                # second case of the proof: the explicit bound
                gaps = [probes[j + 1] - probes[j] for j in range(3)]
                j = [k for k in range(3) if probes[k] <= px <= probes[k + 1]][0]
                Dp = gaps[j]
                assert w > 1 and tot >= 2 * (w - Dp) / (w * w - 1) > 1
                tick("B case-2 bound")
            if minimum_seen is None or tot < minimum_seen:
                minimum_seen = tot
# axis-parallel squares exactly on the probe lines (support lines)
for probes in (random_probes() for _ in range(200)):
    for x in probes:
        for px in (x + F(1, 2), x - F(1, 2)):
            if F(1, 2) <= px <= V - F(1, 2):
                verts = vertices(px, F(5, 2), F(1), F(0))
                assert sum(actual_chord(y, verts) for y in probes) >= 1
                tick("B axis square with a probe on a support line")

# C. pinned profile on [w0, W] x [b/2, D] -------------------------------------
for _ in range(400):
    c, s = random_orientation(pool_pin)
    w = width(c, s)
    px = F(5, 2)
    verts = vertices(px, F(5, 2), c, s)
    for d in [b / 2, D, G / 2, V - 1 - F(5, 2) * b - q] + \
             [b / 2 + F(rng.randrange(0, 10**6), 10**6) * (D - b / 2) for _ in range(6)]:
        hd = (W - 2 * d) / T
        assert 0 < hd < 1
        for sign in (1, -1):
            assert actual_chord(px + sign * d, verts) >= hd
            tick("C pinned profile")

# D. negative controls (must FAIL the corresponding claim) -------------------
# D1: the profile is false for an axis-parallel square at offset D (> 1/2)
verts = vertices(F(5, 2), F(5, 2), F(1), F(0))
assert D > F(1, 2) and actual_chord(F(5, 2) + D, verts) == 0 < (W - 2 * D) / T
tick("D1 axis counterexample to unpinned profile")
# D2: the profile also fails for a tilted square below w0 at offset D
bad = None
for (m, n) in pool_small:
    c, s = rot(m, n)
    w = c + s
    if 1 < w < w0 and actual_chord(F(5, 2) + D, vertices(F(5, 2), F(5, 2), c, s)) < (W - 2 * D) / T:
        bad = (m, n, w)
        break
assert bad is not None
tick("D2 tilted counterexample below w0")
_c, _s = rot(bad[0], bad[1])
print("  D2 witness: rotation (m,n)=(%d,%d), width %s ~ %.6f < w0 ~ %.6f; chord at D = %s ~ %.6f < h(D) ~ %.6f"
      % (bad[0], bad[1], bad[2], float(bad[2]), float(w0),
         actual_chord(F(5, 2) + D, vertices(F(5, 2), F(5, 2), _c, _s)),
         float(actual_chord(F(5, 2) + D, vertices(F(5, 2), F(5, 2), _c, _s))), float((W - 2 * D) / T)))
# D3: the gap bound matters: a probe gap of exactly 1 lets an axis square score 0
probes = [q, q + 1, q + 2, V - q]
verts = vertices(q + F(3, 2), F(5, 2), F(1), F(0))
assert sum(actual_chord(x, verts) for x in probes) == 0
tick("D3 gap-1 axis square with zero mass")

# E. the six designated chords of random chains (consequence of C) -------------
for _ in range(300):
    while True:
        u1 = 1 + b / 2 + F(rng.randrange(0, 10**6), 10**6) * (G - b)
        g1 = b + F(rng.randrange(0, 10**6), 10**6) * (G - b)
        g2 = b + F(rng.randrange(0, 10**6), 10**6) * (G - b)
        u2, u3 = u1 + g1, u1 + g1 + g2
        pins = all(1 + F(2 * k - 1, 2) * b <= u <= V - 1 - F(7 - 2 * k, 2) * b
                   for k, u in ((1, u1), (2, u2), (3, u3)))
        if pins and g1 + g2 <= V - 2 - b:
            break
    probes = [q, (u1 + u2) / 2, (u2 + u3) / 2, V - q]
    assert all(probes[j + 1] - probes[j] <= q for j in range(3))
    six = F(0)
    for k, u in enumerate((u1, u2, u3)):
        c, s = random_orientation(pool_pin)
        verts = vertices(u, F(5, 2), c, s)
        six += actual_chord(probes[k], verts) + actual_chord(probes[k + 1], verts)
    assert six >= (6 * W - 2 * V + 4 * q) / T
    tick("E six pinned chords >= B")

total = sum(COUNT.values())
for k in sorted(COUNT):
    print("  %-48s %d" % (k, COUNT[k]))
print("  (float, discovery only) smallest four-line mass seen: %.6f" % float(minimum_seen))
print("ALL_GEOMETRY_CHECKS_PASS (%d exact cases; finite samples, not continuum coverage)" % total)
