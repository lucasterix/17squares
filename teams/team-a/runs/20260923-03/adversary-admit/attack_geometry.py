#!/usr/bin/env python3
"""attack_geometry.py -- adversary-admit, items 1 and 4: geometry decisions of admit_indep.py
against the auditor's own brute-force exact reference bf_indep.py (different method).

Object under test: object_copy/admit_indep.py (verbatim `git show 8cff644:`; sha256 004215ae...).
It is IMPORTED here only as the object of the audit (functions pair_gaps, overlap_witness,
check_geometry); every verdict below is judged against bf_indep, which imports nothing from it.

Part P (pairs): seeded random pairs at exact first contact (moving apart along a rational
direction), at vertex-vertex contact, vertex-on-edge contact, collinear edge contact, each
also perturbed by +-1e-30 and +-1e-60; plus random pairs.  Angles: 16 primitive Pythagorean
triples with all sign/swap variants, quarter turns, and random tan(theta/2) = p/q.
Part C (configurations): seeded random 17-square configurations (walls and pairs), compared
as exact violation SETS.
Replay (from this directory):  /opt/homebrew/bin/python3 attack_geometry.py [seed] [npairs] [nconf]
"""
import os
import random
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "object_copy"))
import admit_indep as OBJ          # object of audit (verbatim copy)
import bf_indep as BF              # auditor's reference

TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (12, 35, 37), (9, 40, 41),
           (28, 45, 53), (11, 60, 61), (33, 56, 65), (16, 63, 65), (48, 55, 73), (13, 84, 85),
           (36, 77, 85), (39, 80, 89), (65, 72, 97)]
ANGLES = [(F(1), F(0)), (F(0), F(1)), (F(-1), F(0)), (F(0), F(-1))]
for a, b, c in TRIPLES:
    for x, y in ((a, b), (b, a)):
        for sx in (1, -1):
            for sy in (1, -1):
                ANGLES.append((F(sx * x, c), F(sy * y, c)))


def rand_angle(rng):
    if rng.random() < 0.7:
        return rng.choice(ANGLES)
    t = F(rng.randint(-40, 40), rng.randint(1, 40))
    return ((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t))


def verts(q):
    return BF.verts(q)


def obj_pair(qi, qj):
    """Object's decision: True = interiors meet.  Also enforces its internal consistency."""
    gaps = OBJ.pair_gaps(qi, qj)
    best = max(g[0] for g in gaps)
    wit = OBJ.overlap_witness(qi, qj)
    if best >= 0 and wit is not None:
        raise RuntimeError("object inconsistency (separated + witness)")
    if best < 0 and wit is None:
        raise RuntimeError("object inconsistency (overlap without witness)")
    if wit is not None:   # independent re-check of the witness with auditor code
        for q in (qi, qj):
            P = verts(q)
            m = 4
            if not all(BF.cross(P[k], P[(k + 1) % m], wit) > 0 for k in range(m)):
                raise RuntimeError("object witness not strictly interior (auditor check)")
    return best < 0


def contact_along(qa, qb_rot, w):
    """t* = first separation time of B = A + t*w (auditor's derivation of the SAT profile)."""
    c1, s1 = qa[2], qa[3]
    c2, s2 = qb_rot
    normals = [(c1, s1), (-s1, c1), (c2, s2), (-s2, c2)]
    best = None
    for n in normals:
        wn = abs(w[0] * n[0] + w[1] * n[1])
        if wn == 0:
            continue
        h = (abs(c1 * n[0] + s1 * n[1]) + abs(-s1 * n[0] + c1 * n[1]) +
             abs(c2 * n[0] + s2 * n[1]) + abs(-s2 * n[0] + c2 * n[1])) / 2
        t = h / wn
        best = t if best is None or t < best else best
    return best


EPSS = [F(1, 10 ** 30), F(1, 10 ** 60)]


def pair_cases(rng, npairs):
    for _ in range(npairs):
        kind = rng.randrange(5)
        A = (F(rng.randint(-20, 20), rng.randint(1, 9)), F(rng.randint(-20, 20), rng.randint(1, 9))) + rand_angle(rng)
        rb = rand_angle(rng)
        if kind == 0:          # first contact along a rational direction, +- eps
            w = (F(rng.randint(-9, 9)), F(rng.randint(-9, 9)))
            if w == (0, 0):
                w = (F(1), F(0))
            t = contact_along(A, rb, w)
            for dt in [0] + [e for e in EPSS] + [-e for e in EPSS] + [t / 2]:
                tt = t + dt
                yield "contact", A, (A[0] + tt * w[0], A[1] + tt * w[1]) + rb
        elif kind == 1:        # vertex-vertex contact, then random eps pushes
            B0 = (F(0), F(0)) + rb
            va = verts(A)[rng.randrange(4)]
            vb = verts(B0)[rng.randrange(4)]
            B = (va[0] - vb[0], va[1] - vb[1]) + rb
            yield "vv", A, B
            for e in EPSS:
                d = (F(rng.randint(-3, 3)), F(rng.randint(-3, 3)))
                yield "vv_eps", A, (B[0] + e * d[0], B[1] + e * d[1]) + rb
        elif kind == 2:        # vertex of B on the relative interior (or end) of an edge of A
            P = verts(A)
            m = rng.randrange(4)
            lam = F(rng.randint(0, 12), 12)
            pt = (P[m][0] + lam * (P[(m + 1) % 4][0] - P[m][0]), P[m][1] + lam * (P[(m + 1) % 4][1] - P[m][1]))
            B0 = (F(0), F(0)) + rb
            vb = verts(B0)[rng.randrange(4)]
            B = (pt[0] - vb[0], pt[1] - vb[1]) + rb
            yield "ve", A, B
            ex, ey = P[(m + 1) % 4][0] - P[m][0], P[(m + 1) % 4][1] - P[m][1]
            nrm = (ey, -ex)    # outward for a counter-clockwise polygon
            for e in EPSS:
                for sg in (1, -1):
                    yield "ve_eps", A, (B[0] + sg * e * nrm[0], B[1] + sg * e * nrm[1]) + rb
        elif kind == 3:        # collinear edge contact: B = A's frame up to quarter turns, slid along the edge
            c, s = A[2], A[3]
            qt = rng.randrange(4)
            cb, sb = [(c, s), (-s, c), (-c, -s), (s, -c)][qt]
            u, v = (c, s), (-s, c)
            slide = F(rng.randint(-14, 14), 10)
            B = (A[0] + u[0] + slide * v[0], A[1] + u[1] + slide * v[1], cb, sb)
            yield "ee", A, B
            for e in EPSS:
                for sg in (1, -1):
                    yield "ee_eps", A, (B[0] + sg * e * u[0], B[1] + sg * e * u[1], cb, sb)
        else:                  # random nearby pair
            B = (A[0] + F(rng.randint(-15, 15), 10), A[1] + F(rng.randint(-15, 15), 10)) + rb
            yield "rand", A, B


def config_cases(rng, nconf):
    for _ in range(nconf):
        L = F(rng.randint(40, 60), 10)
        sq = []
        for _k in range(17):
            sq.append((F(rng.randint(3, int(L * 10) - 3), 10), F(rng.randint(3, int(L * 10) - 3), 10)) + rand_angle(rng))
        yield L, sq


def near_feasible_cases(rng, nconf):
    """(a) 5x5 grid at L=5 (exact contacts) with per-square shifts in {-1,0,1}*1e-30;
    (b) master V-control (object_copy/control_packing_at_V.json) with shifts {-1,0,1}*delta,
        delta in {1e-5, 2e-6}, and a random quarter-turn relabel of each (c,s)."""
    L0, sqV = BF.load(os.path.join(HERE, "object_copy", "control_packing_at_V.json"))
    e = F(1, 10 ** 30)
    for k in range(nconf):
        if k % 2 == 0:
            sq = []
            for j in range(17):
                x, y = F(2 * (j % 5) + 1, 2), F(2 * (j // 5) + 1, 2)
                c, s = [(F(1), F(0)), (F(0), F(1)), (F(-1), F(0)), (F(0), F(-1))][rng.randrange(4)]
                sq.append((x + e * rng.randint(-1, 1), y + e * rng.randint(-1, 1), c, s))
            yield F(5), sq
        else:
            d = rng.choice([F(1, 10 ** 5), F(2, 10 ** 6)])
            sq = []
            for (x, y, c, s) in sqV:
                c2, s2 = [(c, s), (-s, c), (-c, -s), (s, -c)][rng.randrange(4)]
                sq.append((x + d * rng.randint(-1, 1), y + d * rng.randint(-1, 1), c2, s2))
            yield L0, sq


def obj_sets(L, sq):
    geo = OBJ.check_geometry(L, sq)
    walls, pairs = set(), set()
    for v in geo["violations"]:
        if v["type"] == "wall":
            walls.add((v["square"], v["side"]))
        else:
            pairs.add(tuple(v["pair"]))
    return walls, pairs


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 20260923
    npairs = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
    nconf = int(sys.argv[3]) if len(sys.argv) > 3 else 300
    rng = random.Random(seed)
    stats, bad = {}, 0
    for kind, A, B in pair_cases(rng, npairs):
        o = obj_pair(A, B)
        o2 = obj_pair(B, A)            # both orders
        r = BF.interiors_meet(A, B)
        key = (kind, "overlap" if r else "disjoint")
        stats[key] = stats.get(key, 0) + 1
        if o != r or o2 != r:
            bad += 1
            print("MISMATCH", kind, A, B, "object", o, o2, "bf", r)
    for k in sorted(stats):
        print("pairs %-8s %-9s %d" % (k[0], k[1], stats[k]))
    npair_total = sum(stats.values())
    cbad, ctot, nfeas, nviol = 0, 0, 0, 0
    for L, sq in config_cases(rng, nconf):
        ctot += 1
        ow, op = obj_sets(L, sq)
        bw, bp = BF.geometry(L, sq)
        if (ow, op) != (bw, bp):
            cbad += 1
            print("CONFIG MISMATCH", ow ^ bw, op ^ bp)
        nviol += len(bw) + len(bp)
        nfeas += (not bw and not bp)
    nb, nt, nf2, nv2 = 0, 0, 0, 0
    for L, sq in near_feasible_cases(rng, nconf):
        nt += 1
        ow, op = obj_sets(L, sq)
        bw, bp = BF.geometry(L, sq)
        if (ow, op) != (bw, bp):
            nb += 1
            print("NEAR-FEASIBLE MISMATCH", ow ^ bw, op ^ bp)
        nv2 += len(bw) + len(bp)
        nf2 += (not bw and not bp)
    print("pairs: %d decisions (x2 orders), %d mismatches" % (npair_total, bad))
    print("near-feasible configs: %d, %d mismatches, %d violations compared, %d feasible" % (nt, nb, nv2, nf2))
    print("configs: %d, %d mismatches, %d violations compared, %d feasible" % (ctot, cbad, nviol, nfeas))


if __name__ == "__main__":
    main()
