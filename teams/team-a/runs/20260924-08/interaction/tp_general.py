"""tp_general.py -- T-only tilt-point test (typing + single-square ATC(a) + T-T separation), general version of
tp_point.py for a constant hole set, one cell (both T squares in it) and possibly different tilts.

Own code (worker `interaction`, Team A run 20260924-08).  Exact Fractions.  Same method and soundness argument
as tp_point.py (see its docstring); the typing box is given per instance.

Instances (all CONDITIONAL on the C14X typing rows / live components and Fix):
  si12_0102 : holes {(0,1),(1,2)}, x in [s+f/2, 172481/64000-f/2], y in [2s+f/2, 147339/40000-f/2]
  si20_0101 : holes {(1,1),(2,2)}, x,y in [7937/8000+f/2, 2s+d-f/2]      (SI20FD class definition)
  si20_0202 : holes {(1,1),(2,2)}, x,y in [2s+f/2, 147339/40000-f/2]
Usage: /opt/homebrew/bin/python3 tp_general.py INSTANCE m0 m1 s0 s1  -> TP GENERAL EXCLUDED / NOT EXCLUDED
"""
import os
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tslib import V, S, D, GAM, Sq, chord  # noqa: E402

R_LINES = 40
INST = {
    'si12_0102': ({(0, 1), (1, 2)}, lambda f: ((S + f / 2, Fr(172481, 64000) - f / 2),
                                               (2 * S + f / 2, Fr(147339, 40000) - f / 2))),
    'si20_0101': ({(1, 1), (2, 2)}, lambda f: ((Fr(7937, 8000) + f / 2, 2 * S + D - f / 2),
                                               (Fr(7937, 8000) + f / 2, 2 * S + D - f / 2))),
    'si20_0202': ({(1, 1), (2, 2)}, lambda f: ((2 * S + f / 2, Fr(147339, 40000) - f / 2),
                                               (2 * S + f / 2, Fr(147339, 40000) - f / 2))),
}


class Shape:
    def __init__(self, m, sign):
        self.m, self.sign = Fr(m), sign
        self.q = Sq.from_m(0, 0, self.m, sign, "T")
        self.c, self.sn = self.q.c, self.q.sn
        self.w = abs(self.c) + abs(self.sn)
        self.f = self.w - GAM * (self.w * self.w - 1)
        self.vx = sorted(v[0] for v in self.q.vertices())
        self.vy = sorted(v[1] for v in self.q.vertices())
        self.normals = [(self.c, self.sn), (-self.sn, self.c)]

    def halfwidth(self, n):
        return (abs(n[0] * self.c + n[1] * self.sn) + abs(-n[0] * self.sn + n[1] * self.c)) / 2


def make_lines(holes):
    tok = [(k, l) for k in range(4) for l in range(4) if (k, l) not in holes]
    out = []
    for ax in ('v', 'h'):
        for k in range(4):
            lo, hi = k * S + D, (k + 1) * S
            ts = [lo + (hi - lo) * Fr(r, R_LINES) for r in range(1, R_LINES)]
            ts += [lo + (hi - lo) / 10 ** 6, hi - (hi - lo) / 10 ** 6]
            G = sorted((l * S + D, (l + 1) * S) for (a, b) in tok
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
                out.append((ax, t, slots))
    return out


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


def refuted(sh, box, lines):
    for (ax, t, slots) in lines:
        bd = bounds(sh, ax, t, box)
        if bd is None:
            continue
        a_max, b_min = bd
        if all(a_max < Ei or b_min > Si for (Ei, Si) in slots):
            return True
    return False


def split4(box):
    (x0, x1), (y0, y1) = box
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    return [(bx, by) for bx in ((x0, xm), (xm, x1)) for by in ((y0, ym), (ym, y1))]


def cover(sh, Z, depth, lines):
    stack = [(Z, 0)]
    kept, nref = [], 0
    while stack:
        box, dep = stack.pop()
        if box[0][0] > box[0][1] or box[1][0] > box[1][1]:
            continue
        if refuted(sh, box, lines):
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


def run(inst, m0, m1, s0, s1, start_depth=5, max_depth=12, verbose=True):
    holes, zbox = INST[inst]
    lines = make_lines(holes)
    sh0, sh1 = Shape(m0, s0), Shape(m1, s1)
    A, n0 = cover(sh0, zbox(sh0.f), start_depth, lines)
    B, n1 = cover(sh1, zbox(sh1.f), start_depth, lines)
    nref = n0 + n1
    rnd = 0
    while True:
        rnd += 1
        invA, invB = set(), set()
        for i, (b0, _) in enumerate(A):
            for j, (b1, _) in enumerate(B):
                if pair_possible(sh0, b0, sh1, b1):
                    invA.add(i)
                    invB.add(j)
        if verbose:
            print("  round %d: boxes %d/%d, involved %d/%d, refuted so far %d" % (
                rnd, len(A), len(B), len(invA), len(invB), nref), flush=True)
        if not invA and not invB:
            return True, nref, len(A) + len(B)
        newA, newB = [], []
        for (L, inv, new, sh) in ((A, invA, newA, sh0), (B, invB, newB, sh1)):
            for i, (box, dep) in enumerate(L):
                if i not in inv:
                    new.append((box, dep))
                    continue
                if dep >= max_depth:
                    return False, nref, len(A) + len(B)
                for c in split4(box):
                    if refuted(sh, c, lines):
                        nref += 1
                    else:
                        new.append((c, dep + 1))
        A, B = newA, newB


def main():
    inst = sys.argv[1]
    m0, m1 = Fr(sys.argv[2]), Fr(sys.argv[3])
    s0, s1 = int(sys.argv[4]), int(sys.argv[5])
    print("instance %s, m = (%s, %s), signs (%+d, %+d)" % (inst, m0, m1, s0, s1))
    ok, nref, nbox = run(inst, m0, m1, s0, s1, max_depth=int(sys.argv[6]) if len(sys.argv) > 6 else 11)
    print("refuted boxes %d, final kept boxes %d" % (nref, nbox))
    print("TP GENERAL EXCLUDED" if ok else "TP GENERAL NOT EXCLUDED (max depth reached)")


if __name__ == "__main__":
    main()
