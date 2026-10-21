"""tp_point.py -- exact T-only tilt-point exclusion from Lemma ATC(a) (no core variables).

Own code (worker `interaction`, Team A run 20260924-08).  Fractions only; no floating point in any decision.

Claim checked (CONDITIONAL on the C14X typing rows B1-B3 with the live components of si 12, and on Fix;
Lemma ATC is proved in LEMMA_ATC.md):
  In C14^c(H), H = {(0,1),(1,2)} (orbit si 12), no admissible packing at L <= V has two T squares of cell 0102
  with the given signs (s0, s1) and both tilts equal to 2 atan(m), m = 497689/1280000 (the tilt point of the
  committed coupled witness wit_12_c_0102-0102_mm, whose signs are (-,-)).

Method.
 1. Typing box.  For a T square of cell 0102 with tilt t (w = cos t + sin t, f = w - gamma (w^2 - 1)), the
    C14X rows give  x - f/2 >= s,  x + f/2 <= EX = 172481/64000,  y - f/2 >= 2s,  y + f/2 <= EY = 147339/40000
    (components J_x = [0, EX] with bands C_0, C_1 and label 1; J_y = [7937/8000, EY] with bands C_1, C_2 and
    label 2; component values as recomputed by two kernels in c14r3-si12 PROOF_SI12.txt step 1).  Hence the
    centre lies in the closed box Z = [s + f/2, EX - f/2] x [2s + f/2, EY - f/2].
 2. Single-square refutation by ATC(a).  For a closed box B of centres and a rational line l strictly inside a
    band, on which the chord exists for EVERY centre of B, the lower chord endpoint is at most a_max and the
    upper at least b_min (lower boundary function convex, upper concave in the offset, so extremes at the ends
    of the offset interval).  With the tokens guaranteed on l (Fix: column/row k tokens on band-k lines) and
    anchors G_1 < ... < G_n, a single chord (a, b) is ATC(a)-feasible only if a >= E_i and b <= S_i for some
    slot i, where E_i is the greedy top of tokens 1..i stacked from 0 and S_i the greedy bottom of tokens
    i+1..n stacked from V.  B is refuted on l if every slot has a_max < E_i or b_min > S_i.  (Omitting the other
    T square's chord only weakens the test.)
 3. Covers.  Z is split by quadrisection; refuted boxes are dropped; kept boxes cover every centre satisfying
    typing and single-square ATC(a).  One cover per sign.
 4. Pair test (separating axis, exact).  Squares T0 (sign s0) and T1 (sign s1) with disjoint interiors have an
    edge normal n of one of them with |n . (z1 - z0)| >= 1/2 + (|n.u'| + |n.v'|)/2 (u', v' the other square's
    frame).  For boxes B0, B1 the maximum of |n . D| over D in B1 - B0 is attained at a corner of the difference
    box.  Conflict-driven refinement splits only boxes in pairs that still admit separation.  When no pair
    admits separation, the tilt point is excluded.

Usage:  /opt/homebrew/bin/python3 tp_point.py S0 S1     (S0, S1 in {-1, 1})  -> TP POINT EXCLUDED / NOT EXCLUDED
"""
import os
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tslib import V, S, D, GAM, Sq, chord  # noqa: E402

EX = Fr(172481, 64000)
EY = Fr(147339, 40000)
HOLES = {(0, 1), (1, 2)}
TOK = [(k, l) for k in range(4) for l in range(4) if (k, l) not in HOLES]
M = Fr(497689, 1280000)
R_LINES = 40


class Shape:
    def __init__(self, sign):
        self.sign = sign
        self.q = Sq.from_m(0, 0, M, sign, "T")
        self.c, self.sn = self.q.c, self.q.sn
        self.w = abs(self.c) + abs(self.sn)
        self.f = self.w - GAM * (self.w * self.w - 1)
        self.vx = sorted(v[0] for v in self.q.vertices())
        self.vy = sorted(v[1] for v in self.q.vertices())
        self.normals = [(self.c, self.sn), (-self.sn, self.c)]

    def halfwidth(self, n):
        return (abs(n[0] * self.c + n[1] * self.sn) + abs(-n[0] * self.sn + n[1] * self.c)) / 2


def make_lines():
    out = []
    for ax in ('v', 'h'):
        for k in range(4):
            lo, hi = k * S + D, (k + 1) * S
            ts = [lo + (hi - lo) * Fr(r, R_LINES) for r in range(1, R_LINES)]
            ts += [lo + (hi - lo) / 10 ** 6, hi - (hi - lo) / 10 ** 6]
            G = sorted((l * S + D, (l + 1) * S) for (a, b) in TOK
                       for l in [b if ax == 'v' else a] if (a if ax == 'v' else b) == k)
            E = [Fr(0)]
            for (g, h) in G:
                st = max(E[-1], h - 1)
                assert st <= g
                E.append(st + 1)
            Sx = [V]
            for (g, h) in reversed(G):
                en = min(Sx[-1], g + 1)
                assert en >= h
                Sx.append(en - 1)
            Sx = list(reversed(Sx))
            slots = [(E[i], Sx[i]) for i in range(len(G) + 1)]
            for t in ts:
                assert lo < t < hi
                out.append((ax, t, slots))
    return out


LINES = make_lines()


def bounds(sh, ax, t, box):
    (x0, x1), (y0, y1) = box
    if ax == 'v':
        u0, u1, span, base0, base1 = t - x1, t - x0, (sh.vx[0], sh.vx[-1]), y0, y1
    else:
        u0, u1, span, base0, base1 = t - y1, t - y0, (sh.vy[0], sh.vy[-1]), x0, x1
    if not (span[0] < u0 and u1 < span[1]):
        return None
    lows = [chord(sh.q, ax, u)[0] for u in (u0, u1)]
    highs = [chord(sh.q, ax, u)[1] for u in (u0, u1)]
    return (base1 + max(lows), base0 + min(highs))


def refuted(sh, box):
    for (ax, t, slots) in LINES:
        bd = bounds(sh, ax, t, box)
        if bd is None:
            continue
        a_max, b_min = bd
        if all(a_max < Ei or b_min > Si for (Ei, Si) in slots):
            return (ax, t)
    return None


def split4(box):
    (x0, x1), (y0, y1) = box
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    return [(bx, by) for bx in ((x0, xm), (xm, x1)) for by in ((y0, ym), (ym, y1))]


def typing_box(sh):
    return ((S + sh.f / 2, EX - sh.f / 2), (2 * S + sh.f / 2, EY - sh.f / 2))


def cover(sh, depth):
    stack = [(typing_box(sh), 0)]
    kept, nref = [], 0
    while stack:
        box, dep = stack.pop()
        if refuted(sh, box):
            nref += 1
            continue
        if dep >= depth:
            kept.append((box, dep))
            continue
        for b in split4(box):
            stack.append((b, dep + 1))
    return kept, nref


def pair_possible(sh0, B0, sh1, B1):
    (x0, x1), (y0, y1) = B0
    (p0, p1), (q0, q1) = B1
    dxs = (p0 - x1, p1 - x0)
    dys = (q0 - y1, q1 - y0)
    for (own, other) in ((sh0, sh1), (sh1, sh0)):
        for n in own.normals:
            need = Fr(1, 2) + other.halfwidth(n)
            if max(abs(n[0] * a + n[1] * b) for a in dxs for b in dys) >= need:
                return True
    return False


def run(s0, s1, start_depth=5, max_depth=12, verbose=True):
    sh = {s0: Shape(s0), s1: Shape(s1)}
    covers = {}
    nref = 0
    for sg in set((s0, s1)):
        covers[sg], r = cover(sh[sg], start_depth)
        nref += r
    A = list(covers[s0])
    B = list(covers[s1])
    rnd = 0
    while True:
        rnd += 1
        invA, invB = set(), set()
        for i, (b0, _) in enumerate(A):
            for j, (b1, _) in enumerate(B):
                if pair_possible(sh[s0], b0, sh[s1], b1):
                    invA.add(i)
                    invB.add(j)
        if verbose:
            print("  round %d: boxes %d/%d, involved %d/%d, refuted so far %d" % (
                rnd, len(A), len(B), len(invA), len(invB), nref), flush=True)
        if not invA and not invB:
            return True, nref, len(A) + len(B)
        newA, newB = [], []
        for (L, inv, new, sg) in ((A, invA, newA, s0), (B, invB, newB, s1)):
            for i, (box, dep) in enumerate(L):
                if i not in inv:
                    new.append((box, dep))
                    continue
                if dep >= max_depth:
                    return False, nref, len(A) + len(B)
                for c in split4(box):
                    if refuted(sh[sg], c):
                        nref += 1
                    else:
                        new.append((c, dep + 1))
        A, B = newA, newB


def main():
    s0 = int(sys.argv[1]) if len(sys.argv) > 1 else -1
    s1 = int(sys.argv[2]) if len(sys.argv) > 2 else -1
    print("tilt point m = %s (both), signs (%+d, %+d); %d band lines" % (M, s0, s1, len(LINES)))
    ok, nref, nbox = run(s0, s1)
    print("refuted boxes %d, final kept boxes %d" % (nref, nbox))
    print("TP POINT EXCLUDED" if ok else "TP POINT NOT EXCLUDED (max depth reached)")


if __name__ == "__main__":
    main()
