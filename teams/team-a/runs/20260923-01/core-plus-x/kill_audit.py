"""Independent consistency audit of box kills (NOT part of the certificate; a bug detector).

For randomly chosen leaves of a bb2 certificate, the float engine's kill REASON is recomputed, random exact points
(Q1, Q2) are drawn inside the two boxes, and the corresponding constraint is evaluated on the ACTUAL squares with
independently written exact code (cpx_exact.py geometry; own corner-lemma, capacity and union-length code).
Every sampled point must violate the named constraint (a box kill is a statement about all its points).

Usage: /opt/homebrew/bin/python3 kill_audit.py CERTDIR NLEAVES [SEED]
Expected last line: KILL AUDIT PASSED
"""
import base64
import json
import os
import random
import sys
import zlib
from fractions import Fraction as Fr

import bb2
from cpx_exact import (V, GAMMA, S, DD, C, B, Sq, gap_sq_rect, gap_sq_sq, clip_area, containment_excess,
                       band_shadow, sup_chord_sum, line_chord, first_quadrant_normal, edge_with_normal)

D = S + DD
F_LOW = Fr(14142135, 10000000) - GAMMA


def sq_at(t, x, y):
    q = 1 + t * t
    return Sq((x, y), ((1 - t * t) / q, 2 * t / q))


def refl(q, fx, fy):
    if fx:
        q = q.reflect_x()
    if fy:
        q = q.reflect_y()
    return q


def lemma_hyp(q, X, Y, ylo, xhi):
    """Lemma 6 hypotheses (standard orientation) at a point; returns True if they hold AND the width inequality
    (xhi - X)^2 + (Y - ylo)^2 < 1 holds (then the lemma forbids pinning of both lines)."""
    n = first_quadrant_normal(q)
    if not (n[0] > 0 and n[1] > 0):
        return False
    em = edge_with_normal(q, (-n[0], -n[1]))
    ep = edge_with_normal(q, n)
    cx = line_chord(q, 1, X)
    cy = line_chord(q, 0, Y)
    if cx is None or cy is None:
        return False
    if not (min(p[0] for p in em) <= X <= max(p[0] for p in em)):
        return False
    if not (min(p[1] for p in ep) <= Y <= max(p[1] for p in ep)):
        return False
    return cx[1] > ylo and cy[0] < xhi and (xhi - X) ** 2 + (Y - ylo) ** 2 < 1


def point_cuts(q, r):
    """cuts (X, kind) in ORIGINAL coordinates at which no core may straddle, from Lemma 6 applied to the four
    reflections of q about x = V/2, y = V/2 (reflections map B-intervals, band ends and pinned rows to themselves
    with indices k -> 3 - k)."""
    ends_x = [(k * S, "L") for k in range(1, 5)] + [(k * S + DD, "R") for k in range(4)]
    rows_y = [(l * S, l - 1) for l in range(1, 5)] + [(l * S + DD, l) for l in range(4)]
    cuts = set()
    for fx in (False, True):
        for fy in (False, True):
            qq = refl(q, fx, fy)
            for X0, kind in ends_x:
                X = V - X0 if fx else X0
                for Y0, row in rows_y:
                    if row == r:
                        continue
                    Y = V - Y0 if fy else Y0
                    cx = line_chord(qq, 1, X)
                    cy = line_chord(qq, 0, Y)
                    if cx is None or cy is None:
                        continue
                    ylos = [Fr(m) for m in (1, 2, 3, 4) if Fr(m) < cx[1]]
                    xhis = [m + GAMMA for m in (0, 1, 2, 3) if m + GAMMA > cy[0]]
                    if not ylos or not xhis:
                        continue
                    if lemma_hyp(qq, X, Y, max(ylos), min(xhis)):
                        cuts.add((X0, kind))
    return sorted(cuts)


def phi(q, r):
    out = []
    g = band_shadow(q, 0, C[r])
    if g:
        out.append(g)
    for i in range(4):
        fx = band_shadow(q, 0, B[i])
        if fx:
            for k in range(4):
                a, b = max(fx[0], C[k][0]), min(fx[1], C[k][1])
                if a < b:
                    out.append((a, b))
    return out


def capacity(forb, cuts):
    """independent: greedy placement of cores from the left, respecting open forbidden intervals and cuts
    (L-cut X: forbid p < X <= p + s; R-cut X: forbid p <= X < p + s).  Greedy leftmost placement is optimal for
    unit-length interval packing with forbidden sets (exchange argument)."""
    forb = sorted(forb)
    count = 0
    p = Fr(0)
    for _ in range(4):
        # advance p to the least feasible left end >= p
        moved = True
        while moved:
            moved = False
            for a, b in forb:
                if p < b and p + S > a:          # (p, p+s) meets (a, b)
                    p = b
                    moved = True
            for X, kind in cuts:
                if kind == "L" and p < X <= p + S:
                    p = X
                    moved = True
                if kind == "R" and p <= X < p + S:
                    # need p > X; the infimum X is not attained: move just beyond (strict)
                    p = X + Fr(1, 10 ** 30)
                    moved = True
        if p + S <= V:
            count += 1
            p = p + S
        else:
            break
    return count


def union_len(ivs):
    tot = Fr(0)
    cur = None
    for a, b in sorted(ivs):
        if cur is None or a > cur[1]:
            if cur:
                tot += cur[1] - cur[0]
            cur = [a, b]
        else:
            cur[1] = max(cur[1], b)
    if cur:
        tot += cur[1] - cur[0]
    return tot


def theorem_a_point(q, r):
    if r == 2:
        q = q.reflect_y()
    elif r != 1:
        return False
    from cpx_exact import corner_lemma_left
    try:
        a, _ = corner_lemma_left(q)
        b, _ = corner_lemma_left(q.reflect_x())
    except AssertionError:
        return False
    g = band_shadow(q, 0, C[1])
    return a and b and g is not None and g[0] < 3 * S and g[1] > S + DD


def violated(reason, Q1, Q2, r, jb):
    """The engine restricts every box to its containment-admissible x-range, so a sampled point may instead violate
    containment (C0); that is accepted (and counted separately)."""
    code = reason[1:] if reason[0] in "12" else reason
    qs = [Q1] if reason[0] == "1" else [Q2] if reason[0] == "2" else [Q1, Q2]
    if any(containment_excess(x) > 0 for x in qs):
        return True
    return _violated(code, qs, Q1, Q2, r, jb)


def _violated(code, qs, Q1, Q2, r, jb):
    q = qs[0]
    if code == "S1":
        return q.f >= D - F_LOW
    if code == "S2":
        return containment_excess(q) > 0
    if code == "S3":
        return any(clip_area(q.P, [(B[i][0], C[l][0]), (B[i][1], C[l][0]), (B[i][1], C[l][1]), (B[i][0], C[l][1])])
                   > 0 for l in range(4) if l != r for i in range(4))
    if code == "S4":
        return theorem_a_point(q, r)
    if code == "S5":
        return capacity(phi(q, r), point_cuts(q, r)) < 3
    if code == "S6":
        return not any(gap_sq_rect(q, B[i], C[r]) < 0 for i in range(4))
    if code == "S7":
        return not any(gap_sq_rect(q, C[k], B[m]) < 0 for k in range(4) for m in range(4))
    if code == "P1":
        return Q1.f + Q2.f > D
    if code == "P2":
        return clip_area(Q1.P, Q2.P) > 0
    if code == "PM":
        g = [band_shadow(x, 0, C[r]) for x in (Q1, Q2)]
        return union_len([t for t in g if t]) > D
    if code == "P4":
        return any(sup_chord_sum([Q1, Q2], 0, C[l][0], C[l][1])[0] > GAMMA + (1 if l == r else 0) for l in range(4))
    if code == "P3":
        return capacity(phi(Q1, r) + phi(Q2, r), point_cuts(Q1, r) + point_cuts(Q2, r)) < 3
    raise ValueError(reason)


def main():
    cdir = sys.argv[1]
    nleaves = int(sys.argv[2])
    rng = random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 1)
    dom = json.load(open(os.path.join(cdir, "domain.json")))
    bb2.set_roots(dom)
    r, jb = dom["r"], dom["jb"]
    tasks = []
    for fn in sorted(os.listdir(cdir)):
        if fn.startswith("tasks_"):
            for line in open(os.path.join(cdir, fn)):
                try:
                    tasks.append(json.loads(line))
                except ValueError:
                    pass
    leaves = []
    while len(leaves) < nleaves:
        t = rng.choice(tasks)
        trace = zlib.decompress(base64.b64decode(t["trace_z"])).decode()
        stack = [(tuple(t["box1"]), tuple(t["box2"]))]
        pos = 0
        ks = []
        while stack:
            n1, n2 = stack.pop()
            c = trace[pos]
            pos += 1
            if c == ".":
                if bb2.size(n1) >= bb2.size(n2):
                    stack += [(cc, n2) for cc in bb2.split(n1)]
                else:
                    stack += [(n1, cc) for cc in bb2.split(n2)]
            elif c == "K":
                ks.append((n1, n2))
        leaves += rng.sample(ks, min(len(ks), 20))
    stats = {}
    bad = []
    for n1, n2 in leaves[:nleaves]:
        reason = bb2.node_kill(n1, n2, r, jb, bb2.FL)
        e1, e2 = bb2.coords(n1, bb2.EX), bb2.coords(n2, bb2.EX)
        for _ in range(3):
            pick = lambda lo, hi: lo + (hi - lo) * Fr(rng.randint(0, 1000), 1000)
            Q1 = sq_at(pick(e1[0], e1[1]), pick(e1[2], e1[3]), pick(e1[4], e1[5]))
            Q2 = sq_at(pick(e2[0], e2[1]), pick(e2[2], e2[3]), pick(e2[4], e2[5]))
            ok = violated(reason, Q1, Q2, r, jb)
            stats[reason] = stats.get(reason, [0, 0])
            stats[reason][0] += 1
            if not ok:
                stats[reason][1] += 1
                bad.append((reason, n1, n2))
    print("audited leaves:", len(leaves[:nleaves]), "points per leaf: 3")
    print("per reason [points, NOT violated]:", stats)
    if bad:
        print("MISMATCH examples:", bad[:5])
    print("KILL AUDIT PASSED" if not bad else "KILL AUDIT FOUND MISMATCHES")


if __name__ == "__main__":
    main()
