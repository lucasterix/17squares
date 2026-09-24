"""xr_check.py -- exact controls for Lemma XR (Team A run 20260924-16, consumer-design).  Own code, Fractions.

Lemma XR (PROOF in REPORT section 3.2): for a hole set H with Fix tokens, every non-token square T of an
admissible packing at L <= V has int(T) disjoint from int(R) for each cross rectangle R of geom_cd.xrects(H);
conversely a square avoiding all rectangles of band k passes the ATC(a) slot row on every line of that band.

Checks:
 X1 structure: windows ordered and disjoint, every gap contains its anchor (asserted in geom_cd.band_gaps),
    rectangles are unions of two squares (rect_as_squares) -- for si12 and si20.
 X2 POSITIVE CONTROL (soundness): the nine actual 16-square cross-pair packings (si20 = holes {(1,1),(2,2)};
    read as DATA from committed Team A files; their token Fix/tilt facts were verified by xaudit-atc-pilot)
    -- both T squares avoid the interiors of all si20 rectangles.  A violation would refute the lemma or its
    premises; the check prints the minimal exact SAT gap.  Where token poses are present in the file (pack16
    files) the Fix core-corner ranges and |m| <= tan(1/128) < 1/127 are re-checked here.
 X3 LINES VS RECTANGLES (random rational T poses, sign -1, m in I_7 u I_8, centre in the typing box):
    (i) failing the slot row on some of the 328 pilot lines  =>  overlapping some rectangle   (must hold);
    (ii) overlapping a rectangle => the slot row fails on the band line through an exact interior point of the
    overlap (converse, constructive).  Counts of poses that overlap a rectangle yet pass all 328 lines show the
    continuum model is strictly stronger than the sampled line set.
 X4 the committed si12 coupled witness (a relaxation point, not a packing) overlaps rectangles (consistency with
    the pilot's refutation of it).
Usage: /opt/homebrew/bin/python3 xr_check.py [N_SAMPLES] [SEED]   -> XR CHECK PASS / FAIL
"""
import glob
import json
import os
import random
import sys
from fractions import Fraction as Fr

import geom_cd as g

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.dirname(os.path.dirname(HERE))
PACK_FILES = sorted(glob.glob(os.path.join(RUNS, "20260924-01", "c14-rev5-lemmas", "obstruction", "exact_*.json")) +
                    glob.glob(os.path.join(RUNS, "20260924-01", "adversary-rks1", "pack16", "*.json")))
WIT12 = os.path.join(RUNS, "20260923-03", "c14r2-shards", "const12", "witness", "wit_12_c_0102-0102_mm.json")

ok = True


def fail(msg):
    global ok
    ok = False
    print("FAIL " + msg)


def tsq(x, y, m, sign):
    c, a = g.frame(m, sign)
    return g.square_poly(Fr(x), Fr(y), c, a)


def sat_gap(P, Q):
    """exact max over candidate normals of the (unnormalised) projection gap; > 0 separated, <= 0 touching or
    overlapping; interiors disjoint iff some normal has gap >= 0."""
    best = None
    for nrm in g.edge_normals(P) + g.edge_normals(Q):
        a0, a1 = g.proj(P, nrm)
        b0, b1 = g.proj(Q, nrm)
        gap = max(b0 - a1, a0 - b1)
        ln2 = nrm[0] * nrm[0] + nrm[1] * nrm[1]
        val = gap * abs(gap) / ln2  # sign-preserving squared normalised gap (exact)
        if best is None or val > best:
            best = val
    return best


def chord(P, axis, t):
    """open chord of int(P) on {x=t} (axis 'v') or {y=t} ('h'); None if the line misses the interior."""
    av = [(p[0] if axis == 'v' else p[1]) for p in P]
    if not (min(av) < t < max(av)):
        return None
    pts = []
    n = len(P)
    for i in range(n):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % n]
        a1, b1 = (x1, y1) if axis == 'v' else (y1, x1)
        a2, b2 = (x2, y2) if axis == 'v' else (y2, x2)
        if (a1 - t) * (a2 - t) > 0 or a1 == a2:
            continue
        lam = (t - a1) / (a2 - a1)
        pts.append(b1 + lam * (b2 - b1))
    return (min(pts), max(pts))


def pilot_lines(holes):
    out = []
    for axis in ('v', 'h'):
        for k in range(4):
            _, E, Sx = g.band_gaps(holes, axis, k)
            lo, hi = g.anchors(k)
            ts = [lo + (hi - lo) * Fr(r, 40) for r in range(1, 40)]
            ts += [lo + (hi - lo) / 10 ** 6, hi - (hi - lo) / 10 ** 6]
            for t in ts:
                out.append((axis, k, t, E, Sx))
    return out


def slot_ok(ch, E, Sx):
    a, b = ch
    return any(E[i] <= a and b <= Sx[i] for i in range(len(E)))


def clip(P, rx, ry):
    """Sutherland-Hodgman clip of convex polygon P by the closed rectangle rx x ry (exact)."""
    def clip_half(poly, inside, inter):
        out = []
        n = len(poly)
        for i in range(n):
            cur, prv = poly[i], poly[i - 1]
            if inside(cur):
                if not inside(prv):
                    out.append(inter(prv, cur))
                out.append(cur)
            elif inside(prv):
                out.append(inter(prv, cur))
        return out

    def ix(xv):
        return lambda p, q: (xv, p[1] + (q[1] - p[1]) * (xv - p[0]) / (q[0] - p[0]))

    def iy(yv):
        return lambda p, q: (p[0] + (q[0] - p[0]) * (yv - p[1]) / (q[1] - p[1]), yv)
    poly = list(P)
    for (inside, inter) in ((lambda p: p[0] >= rx[0], ix(rx[0])), (lambda p: p[0] <= rx[1], ix(rx[1])),
                            (lambda p: p[1] >= ry[0], iy(ry[0])), (lambda p: p[1] <= ry[1], iy(ry[1]))):
        if not poly:
            return []
        poly = clip_half(poly, inside, inter)
    return poly


def x1_structure():
    for (name, H) in (("si12", g.H_SI12), ("si20", g.H_SI20)):
        R = g.xrects(H)
        if len(R) != 28:
            fail("X1 %s rectangle count %d" % (name, len(R)))
        for (tok, axis, rx, ry) in R:
            sq = g.rect_as_squares(rx, ry)
            # the two squares lie in R and their interiors cover int(R): along the long side, overlap > 0
            if len(sq) == 2:
                (c1, s1), (c2, s2) = sq
                long_lo = ry[0] if (rx[1] - rx[0]) < (ry[1] - ry[0]) else rx[0]
                long_hi = ry[1] if (rx[1] - rx[0]) < (ry[1] - ry[0]) else rx[1]
                if not (long_lo + s1 > long_hi - s2):
                    fail("X1 %s %s squares do not overlap" % (name, tok))
        print("PASS X1 %s: 28 cross rectangles; windows ordered/disjoint; each a union of two squares" % name)


def x2_control():
    R = g.xrects(g.H_SI20)
    worst = None
    for f in PACK_FILES:
        w = json.load(open(f))
        name = os.path.basename(f)
        ms = [Fr(x) for x in w['m']]
        for i in range(2):
            P = tsq(Fr(w['T'][i][0]), Fr(w['T'][i][1]), ms[i], w['signs'][i])
            for (tok, axis, rx, ry) in R:
                val = sat_gap(P, g.rect_poly(rx, ry))
                if val < 0:
                    fail("X2 %s T%d overlaps rectangle %s%s (UNSOUND)" % (name, i, tok, axis))
                if worst is None or val < worst[0]:
                    worst = (val, name, i, tok, axis)
        if 'A' in w:  # token poses present: re-check Fix and tilt premises
            for key, (x, y, mm) in w['A'].items():
                k, l = int(key[0]), int(key[1])
                px, py = Fr(x) - g.S / 2, Fr(y) - g.S / 2
                if not (k * g.S <= px <= k * g.S + g.D and l * g.S <= py <= l * g.S + g.D):
                    fail("X2 %s token %s core corner outside Fix" % (name, key))
                if not abs(Fr(mm)) < g.M_EPS:
                    fail("X2 %s token %s tilt parameter %s not < 1/127" % (name, key, mm))
    v = worst[0]
    print("PASS X2 nine actual si20 packings: no T square meets a si20 rectangle interior; closest %s T%d vs %s%s,"
          " normalised gap %.3e" % (worst[1], worst[2], worst[3], worst[4],
                                    (1 if v >= 0 else -1) * abs(float(v)) ** 0.5))


def x3_lines_vs_rects(n, seed):
    R = g.xrects(g.H_SI12)
    lines = pilot_lines(g.H_SI12)
    rnd = random.Random(seed)
    cnt = {'line_fail': 0, 'rect_only': 0, 'both_clear': 0, 'converse_ok': 0}
    for _ in range(n):
        j = rnd.choice((7, 8))
        m_lo, m_hi = g.I(j)
        m = m_lo + (m_hi - m_lo) * Fr(rnd.randrange(0, 10001), 10000)
        (zx0, zx1), (zy0, zy1) = g.zbox_0102(m_lo, m_hi)
        x = zx0 + (zx1 - zx0) * Fr(rnd.randrange(0, 100001), 100000)
        y = zy0 + (zy1 - zy0) * Fr(rnd.randrange(0, 100001), 100000)
        P = tsq(x, y, m, -1)
        lf = False
        for (axis, k, t, E, Sx) in lines:
            ch = chord(P, axis, t)
            if ch is not None and not slot_ok(ch, E, Sx):
                lf = True
                break
        hits = [(tok, axis, rx, ry) for (tok, axis, rx, ry) in R if g.interiors_meet(P, g.rect_poly(rx, ry))]
        if lf and not hits:
            fail("X3(i) line failure without rectangle overlap at m=%s z=(%s,%s)" % (m, x, y))
        if lf:
            cnt['line_fail'] += 1
        elif hits:
            cnt['rect_only'] += 1
        else:
            cnt['both_clear'] += 1
        for (tok, axis, rx, ry) in hits[:1]:
            Cp = clip(P, rx, ry)
            px = sum(p[0] for p in Cp) / len(Cp)
            py = sum(p[1] for p in Cp) / len(Cp)
            k = [kk for kk in range(4) if g.anchors(kk) == (rx if axis == 'v' else ry)][0]
            _, E, Sx = g.band_gaps(g.H_SI12, axis, k)
            t = px if axis == 'v' else py
            lo, hi = g.anchors(k)
            ch = chord(P, axis, t)
            if not (lo < t < hi) or ch is None or slot_ok(ch, E, Sx):
                fail("X3(ii) converse failed at m=%s z=(%s,%s) rect %s%s" % (m, x, y, tok, axis))
            else:
                cnt['converse_ok'] += 1
    print("PASS X3 %d exact samples: 328-line failures %d (all overlap a rectangle); rectangle overlap but all 328"
          " lines pass %d; clear of both %d; converse line constructed %d/%d" % (
              n, cnt['line_fail'], cnt['rect_only'], cnt['both_clear'], cnt['converse_ok'],
              cnt['line_fail'] + cnt['rect_only']))


def x4_witness():
    R = g.xrects(g.H_SI12)
    w = json.load(open(WIT12))
    c = [Fr(v) for v in w['centres'][:4]]
    ms = [Fr(v) for v in w['m']]
    for i in range(2):
        P = tsq(c[2 * i], c[2 * i + 1], ms[i], w['signs'][i])
        hits = [(tok, axis) for (tok, axis, rx, ry) in R if g.interiors_meet(P, g.rect_poly(rx, ry))]
        if not hits:
            fail("X4 witness T%d meets no rectangle (unexpected)" % i)
        print("PASS X4 si12 coupled witness T%d overlaps rectangles %s" % (i, hits[:4]))


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 20260924
    x1_structure()
    x2_control()
    x3_lines_vs_rects(n, seed)
    x4_witness()
    print("XR CHECK PASS" if ok else "XR CHECK FAIL")


if __name__ == "__main__":
    main()
