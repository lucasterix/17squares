"""Exact R_perp kernel (Team A xaudit-b-dtl, run 20260923-01).

Written from scratch from PROBLEM.tex conventions; imports nothing from Team B.
All decisions use fractions.Fraction.  No floats are used in any decision.

Conventions
-----------
* Square i: closed set c_i + R_theta [-1/2,1/2]^2 given by rational (cos, sin).
* Interior chord on the line {<x,n> = t}: length of the open segment line cap int(P);
  it equals the closed chord for a_P < t < b_P (a_P, b_P the support values of P)
  and is 0 for t <= a_P or t >= b_P (supporting lines carry interior chord 0).
* Lengths are measured by the parameter u = <x,d>, d = (-n2, n1), i.e. |n| times
  the Euclidean length; the factor |n| is common to both sides of every
  inequality checked here.
* Octagon core O(Q) = Q cap sigma(Q), sigma the mirror in the horizontal line
  through the centre of Q, i.e. the square with the same centre and (cos, -sin).
"""
from fractions import Fraction as Fr

NORMALS = [(1, 0), (0, 1), (1, 1), (1, -1)]


def fr(s):
    return Fr(s)


def square_vertices(cx, cy, c, s):
    """CCW vertices of c + R[-1/2,1/2]^2 with e1=(c,s), e2=(-s,c)."""
    e1 = (c, s)
    e2 = (-s, c)
    out = []
    for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        out.append((cx + (a * e1[0] + b * e2[0]) / 2, cy + (a * e1[1] + b * e2[1]) / 2))
    return out


def halfplanes_of_square(cx, cy, c, s):
    """List of (nx, ny, rhs) meaning nx*x + ny*y <= rhs."""
    hp = []
    for (nx, ny) in ((c, s), (-s, c)):
        k = nx * cx + ny * cy
        hp.append((nx, ny, k + Fr(1, 2)))
        hp.append((-nx, -ny, -k + Fr(1, 2)))
    return hp


def clip(poly, hp):
    """Sutherland-Hodgman clip of a convex polygon by half-plane nx*x+ny*y <= r."""
    nx, ny, r = hp
    out = []
    m = len(poly)
    for i in range(m):
        p = poly[i]
        q = poly[(i + 1) % m]
        fp = nx * p[0] + ny * p[1] - r
        fq = nx * q[0] + ny * q[1] - r
        if fp <= 0:
            out.append(p)
        if (fp < 0 < fq) or (fq < 0 < fp):
            lam = fp / (fp - fq)
            out.append((p[0] + lam * (q[0] - p[0]), p[1] + lam * (q[1] - p[1])))
    # remove consecutive duplicates
    res = []
    for v in out:
        if not res or res[-1] != v:
            res.append(v)
    if len(res) > 1 and res[0] == res[-1]:
        res.pop()
    return res


def octagon(cx, cy, c, s):
    poly = square_vertices(cx, cy, c, s)
    for hp in halfplanes_of_square(cx, cy, c, -s):
        poly = clip(poly, hp)
    return poly


def proj(v, n):
    return v[0] * n[0] + v[1] * n[1]


def uval(v, n):
    return -n[1] * v[0] + n[0] * v[1]


def closed_chord(poly, n, t):
    """Return (umin, umax) of poly cap {<x,n>=t}, or None if empty."""
    us = []
    m = len(poly)
    for i in range(m):
        a = poly[i]
        b = poly[(i + 1) % m]
        ta, tb = proj(a, n), proj(b, n)
        if ta == t:
            us.append(uval(a, n))
        if (ta < t < tb) or (tb < t < ta):
            lam = (t - ta) / (tb - ta)
            p = (a[0] + lam * (b[0] - a[0]), a[1] + lam * (b[1] - a[1]))
            us.append(uval(p, n))
    if not us:
        return None
    return (min(us), max(us))


def support(poly, n):
    ps = [proj(v, n) for v in poly]
    return (min(ps), max(ps))


def edge_normals(poly):
    m = len(poly)
    out = []
    for i in range(m):
        a = poly[i]
        b = poly[(i + 1) % m]
        out.append((-(b[1] - a[1]), b[0] - a[0]))
    return out


def interiors_disjoint(P, Q):
    """Exact decision: True iff int P cap int Q is empty (convex polygons with
    nonempty interior).  Proof: int P cap int Q empty  <=>  0 not in int(P-Q)
    <=> some facet normal nu of P-Q (an edge normal of P or of -Q) has
    max_P <.,nu> <= min_Q <.,nu>.  Both orientations of each edge normal of P
    and Q are tested, so all facet normals of P-Q are covered."""
    for nu in edge_normals(P) + edge_normals(Q):
        pp = [proj(v, nu) for v in P]
        qq = [proj(v, nu) for v in Q]
        if max(pp) <= min(qq) or max(qq) <= min(pp):
            return True
    return False


class Config:
    def __init__(self, L, squares):
        self.L = L
        self.sq = squares  # list of (cx, cy, c, s)
        for (cx, cy, c, s) in squares:
            assert c * c + s * s == 1, "cos^2+sin^2 != 1"
        self.polys = [square_vertices(*q) for q in squares]
        self.octs = [octagon(*q) for q in squares]
        self.box = [(Fr(0), Fr(0)), (L, Fr(0)), (L, L), (Fr(0), L)]

    # ---------------- R1 -----------------
    def check_R1(self):
        mn = None
        for P in self.polys:
            for (x, y) in P:
                for d in (x, y, self.L - x, self.L - y):
                    mn = d if mn is None or d < mn else mn
        return mn >= 0, mn

    # ---------------- R2 -----------------
    def check_R2(self):
        """Continuum check of sum_i chi_i(t) <= S(t) for all real t, all four
        normals.  Returns (ok, worst_nontrivial, count_limits)."""
        ok = True
        worst = None  # max of G over one-sided limits where S(limit) > 0
        nlim = 0
        for n in NORMALS:
            bps = set()
            for P in self.polys + [self.box]:
                for v in P:
                    bps.add(proj(v, n))
            bps = sorted(bps)
            sup = [support(P, n) for P in self.polys]
            aB, bB = support(self.box, n)
            for k in range(len(bps) - 1):
                t0, t1 = bps[k], bps[k + 1]
                active = [i for i in range(len(self.polys)) if sup[i][0] <= t0 and t1 <= sup[i][1]]
                inB = (aB <= t0 and t1 <= bB)
                for t in (t0, t1):
                    tot = Fr(0)
                    for i in active:
                        ch = closed_chord(self.polys[i], n, t)
                        tot += ch[1] - ch[0]
                    if inB:
                        chB = closed_chord(self.box, n, t)
                        S = chB[1] - chB[0]
                    else:
                        S = Fr(0)
                    G = tot - S
                    nlim += 1
                    if G > 0:
                        ok = False
                    if S > 0 and (worst is None or G > worst[0]):
                        worst = (G, n, t)
        return ok, worst, nlim

    # ---------------- R3 -----------------
    def check_R3(self):
        bad = []
        m = len(self.octs)
        for i in range(m):
            for j in range(i + 1, m):
                if not interiors_disjoint(self.octs[i], self.octs[j]):
                    bad.append((i, j))
        return len(bad) == 0, bad

    # ------------- packing test -----------
    def overlapping_pairs(self, polys=None, first_only=False):
        polys = polys or self.polys
        bad = []
        m = len(polys)
        for i in range(m):
            for j in range(i + 1, m):
                if not interiors_disjoint(polys[i], polys[j]):
                    bad.append((i, j))
                    if first_only:
                        return bad
        return bad

    # ---------------- R4 -----------------
    def check_R4(self):
        """Anchored chord placement on every line of the four directions.
        Items on line t: squares whose OCTAGON interior meets the line.
        Need closed intervals with pairwise disjoint interiors inside the closed
        section, of lengths = interior chord of the square, each containing the
        closed octagon chord.  Checked on each open breakpoint interval at both
        one-sided limits (constraints affine in t there; see AUDIT.md), with the
        anchor order read at the midpoint.  Returns (ok, worst_slack)."""
        ok = True
        worst = None
        for n in NORMALS:
            bps = set()
            for P in self.polys + self.octs + [self.box]:
                for v in P:
                    bps.add(proj(v, n))
            bps = sorted(bps)
            supO = [support(O, n) for O in self.octs]
            aB, bB = support(self.box, n)
            for k in range(len(bps) - 1):
                t0, t1 = bps[k], bps[k + 1]
                if not (aB <= t0 and t1 <= bB):
                    continue
                items = [i for i in range(len(self.octs)) if supO[i][0] <= t0 and t1 <= supO[i][1]]
                if not items:
                    continue
                tm = (t0 + t1) / 2
                anch_m = {i: closed_chord(self.octs[i], n, tm) for i in items}
                items.sort(key=lambda i: anch_m[i][0])
                for a, b in zip(items, items[1:]):
                    if not (anch_m[a][1] <= anch_m[b][0]):
                        raise AssertionError("octagon anchors overlap at midpoint")
                for t in (t0, t1):
                    s0, s1 = closed_chord(self.box, n, t)
                    pos = s0
                    slack = None
                    feas = True
                    for i in items:
                        al, be = closed_chord(self.octs[i], n, t)
                        ch = closed_chord(self.polys[i], n, t)
                        ell = ch[1] - ch[0]
                        x = max(pos, be - ell)
                        m_ = al - x
                        slack = m_ if slack is None or m_ < slack else slack
                        if m_ < 0:
                            feas = False
                        pos = x + ell
                    m_ = s1 - pos
                    slack = m_ if slack is None or m_ < slack else slack
                    if m_ < 0:
                        feas = False
                    if not feas:
                        ok = False
                    if worst is None or slack < worst[0]:
                        worst = (slack, n, t)
        return ok, worst


def load_config(path, use_half_tangent=False):
    import json
    d = json.load(open(path))
    if "squares_E1V" in d:
        L = Fr(d["V"])
        sq = []
        for q in d["squares_E1V"]:
            tau = Fr(q["half_angle_tangent"])
            c = (1 - tau * tau) / (1 + tau * tau)
            s = 2 * tau / (1 + tau * tau)
            sq.append((Fr(q["cx"]), Fr(q["cy"]), c, s))
        return Config(L, sq)
    L = Fr(d["L"])
    sq = [(Fr(q["x"]), Fr(q["y"]), Fr(q["cos"]), Fr(q["sin"])) for q in d["squares"]]
    return Config(L, sq)
