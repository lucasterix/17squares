#!/opt/homebrew/bin/python3
"""Exact admissible-centre regions of the same-cell analysis and the exact SAT slack at a fixed orientation pair.

Resolver ff1-manuscript-audit-f0 (Team A, run 20260923-01). Own code; nothing imported from producers/auditors.

Model (SOLUTION.tex lines 1334-1422, SAME_CELL.tex Sec. 1-2), at L0=11689/2500, s=3937/4000, d=L0-4s,
gamma=L0-4, D=s+d, bands C_k=(ks+d,(k+1)s), B_i=(i+gamma,i+1). For a cell (k,r) and an orientation with an
exact Pythagorean frame (c,sn)=(cos th, sin th), w=|c|+|sn|, f=w-gamma(w^2-1):
  R(th) = closed box [max(w/2,ks+f/2), min(L0-w/2,(k+1)s+d-f/2)] x [same with r]
          minus the 24 open octagons Rect (+) int Q_th, Rect in {C_k' x B_i : k'!=k} u {B_i x C_l : l!=r},
          minus (only if k,r in {1,2}) the four open corner quadrants of lem:corner.
An open octagon is {z : n.z < h_Rect(n) + h_Q(n) for n in {+-e1,+-e2,+-u,+-v}} (support functions of a
Minkowski sum; interior of a full-dimensional polygon = all inequalities strict).
max of a linear functional over R(th) = max over arrangement vertices lying in the closed box and in no open
removed set (R is a finite union of closed faces of the arrangement of all boundary lines).

SAT (both squares unit): interiors disjoint iff |n.(a1-a2)| >= h for some n in {u1,v1,u2,v2},
h = 1/2 + (|cos(th1-th2)|+|sin(th1-th2)|)/2. The deficit of a pair is g(a1,a2) = min_n (h - |n.(a1-a2)|)
(g > 0 iff interiors meet). At fixed orientations and cell, inf over R1 x R2 of g equals
  m* = min over (n, eps=+-1) of [ h - (max_{R1} eps n.a1 - min_{R2} eps n.a2) ].
Replay: /opt/homebrew/bin/python3 sat_slack.py   (prints the exact results used in REPORT.md)
"""
from fractions import Fraction as F
import sys

L0 = F(11689, 2500)
s = F(3937, 4000)
d = L0 - 4 * s
gamma = L0 - 4
D = s + d


def C(k):
    return (k * s + d, (k + 1) * s)


def Bi(i):
    return (i + gamma, i + 1)


def frame(t):
    t = F(t)
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


class Region:
    def __init__(self, k, r, fr):
        c, sn = fr
        self.k, self.r, self.c, self.sn = k, r, c, sn
        self.w = w = abs(c) + abs(sn)
        self.f = f = w - gamma * (w * w - 1)
        u, v = (c, sn), (-sn, c)
        self.u, self.v = u, v
        bx0, bx1 = max(w / 2, k * s + f / 2), min(L0 - w / 2, (k + 1) * s + d - f / 2)
        by0, by1 = max(w / 2, r * s + f / 2), min(L0 - w / 2, (r + 1) * s + d - f / 2)
        self.box = (bx0, bx1, by0, by1)
        self.empty_box = bx0 > bx1 or by0 > by1
        normals = [(F(1), F(0)), (F(-1), F(0)), (F(0), F(1)), (F(0), F(-1)), u, (-u[0], -u[1]), v, (-v[0], -v[1])]

        def hQ(n):
            return (abs(dot(n, u)) + abs(dot(n, v))) / 2

        rects = []
        for kp in range(4):
            if kp != k:
                for i in range(4):
                    rects.append((C(kp), Bi(i)))
        for l in range(4):
            if l != r:
                for i in range(4):
                    rects.append((Bi(i), C(l)))
        self.polys = []   # each: list of (n, b) meaning n.z < b
        for (x1, x2), (y1, y2) in rects:
            # prune: octagon inside (x1-w/2, x2+w/2) x (y1-w/2, y2+w/2)
            if x2 + w / 2 <= bx0 or x1 - w / 2 >= bx1 or y2 + w / 2 <= by0 or y1 - w / 2 >= by1:
                continue
            cons = []
            for n in normals:
                hR = max(n[0] * x1, n[0] * x2) + max(n[1] * y1, n[1] * y2)
                cons.append((n, hR + hQ(n)))
            self.polys.append(cons)
        if k in (1, 2) and r in (1, 2):
            xr, xl = (k + 1) * s + d - w / 2, k * s + w / 2
            yt, yb = (r + 1) * s + d - w / 2, r * s + w / 2
            ex, ey = (F(1), F(0)), (F(0), F(1))
            mx, my = (F(-1), F(0)), (F(0), F(-1))
            # NE: x > xr and y > yt  <=>  -x < -xr, -y < -yt ; etc.
            self.polys.append([(mx, -xr), (my, -yt)])
            self.polys.append([(ex, xl), (ey, yb)])
            self.polys.append([(ex, xl), (my, -yt)])
            self.polys.append([(mx, -xr), (ey, yb)])
        self._verts = None

    def covered(self, z):
        for cons in self.polys:
            if all(dot(n, z) < b for n, b in cons):
                return True
        return False

    def in_box(self, z):
        bx0, bx1, by0, by1 = self.box
        return bx0 <= z[0] <= bx1 and by0 <= z[1] <= by1

    def vertices(self):
        if self._verts is not None:
            return self._verts
        if self.empty_box:
            self._verts = []
            return self._verts
        bx0, bx1, by0, by1 = self.box
        lines = {((F(1), F(0)), bx0), ((F(1), F(0)), bx1), ((F(0), F(1)), by0), ((F(0), F(1)), by1)}
        for cons in self.polys:
            for n, b in cons:
                # canonical direction: first nonzero component positive
                if n[0] < 0 or (n[0] == 0 and n[1] < 0):
                    n, b = (-n[0], -n[1]), -b
                lines.add((n, b))
        lines = list(lines)
        pts = set()
        for i in range(len(lines)):
            (a1, b1), c1 = lines[i]
            for j in range(i + 1, len(lines)):
                (a2, b2), c2 = lines[j]
                det = a1 * b2 - a2 * b1
                if det == 0:
                    continue
                x = (c1 * b2 - c2 * b1) / det
                y = (a1 * c2 - a2 * c1) / det
                z = (x, y)
                if self.in_box(z):
                    pts.add(z)
        self._verts = [z for z in pts if not self.covered(z)]
        return self._verts

    def support(self, n):
        """max of n.z over the region and an argmax vertex, or None if the region is empty."""
        best = None
        for z in self.vertices():
            val = dot(n, z)
            if best is None or val > best[0]:
                best = (val, z)
        return best


def pair_h(fr1, fr2):
    c1, s1 = fr1
    c2, s2 = fr2
    cosD, sinD = c1 * c2 + s1 * s2, s1 * c2 - c1 * s2
    return F(1, 2) + (abs(cosD) + abs(sinD)) / 2


def deficit(fr1, a1, fr2, a2):
    h = pair_h(fr1, fr2)
    c1, s1 = fr1
    c2, s2 = fr2
    dz = (a1[0] - a2[0], a1[1] - a2[1])
    ns = [(c1, s1), (-s1, c1), (c2, s2), (-s2, c2)]
    return min(h - abs(dot(n, dz)) for n in ns)


def slack(k, r, fr1, fr2):
    R1, R2 = Region(k, r, fr1), Region(k, r, fr2)
    if not R1.vertices() or not R2.vertices():
        return None
    h = pair_h(fr1, fr2)
    c1, s1 = fr1
    c2, s2 = fr2
    best = None
    for n in [(c1, s1), (-s1, c1), (c2, s2), (-s2, c2)]:
        for e in (1, -1):
            nn = (e * n[0], e * n[1])
            m1 = R1.support(nn)
            m2 = R2.support((-nn[0], -nn[1]))
            val = h - (m1[0] + m2[0])
            if best is None or val < best[0]:
                best = (val, nn, m1[1], m2[1])
    return best, R1, R2


def contained(fr, a):
    c, sn = fr
    w = abs(c) + abs(sn)
    return w / 2 <= a[0] <= L0 - w / 2 and w / 2 <= a[1] <= L0 - w / 2


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    print("L0=%s s=%s d=%s gamma=%s D=%s" % (L0, s, d, gamma, D))
