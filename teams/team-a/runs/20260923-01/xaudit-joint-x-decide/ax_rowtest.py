"""ax_rowtest.py -- exact randomised tests of the auditor's row functions (ax_verify.py) against
exact polygon geometry (vertices z +- u/2 +- v/2, exact chords), independent of the row formulas.

Tests (all Fraction; random rational tilts m = tan(t/2) biased to 0 and to sqrt2-1):
  (W) side rows: for a random square satisfying 'fat' at a boundary line X (both axes, both sides),
      with the exact open chord of the square on the line:
        strict poke  <=>  pe holds and np fails (up to equality cases),
        for every m in 0..4:  chord subset [m, m+gamma]  <=>  pw:lo and pw:hi hold   (equivalence),
      and the poke bound p <= gamma K < min(a, c) (so the chord is bounded by the two edges at the
      extreme vertex and has length p/K).
  (P) psum rows: two squares at a shared boundary line, both satisfying fat: if both pokes are strict
      and the exact chord lengths sum to <= gamma, the psum row holds; if some poke is <= 0 it holds.
  (S) separating axis: exact disjointness of interiors (strict separation or touching, by an exact
      convex-polygon test over all 4 edge normals) <=> some of the 8 sat rows holds.
  (E) enclosures: for a random tilt box containing the exact tilt, with the box's centre z_c, every
      exact row coefficient and right-hand side (point box, same z_c) lies inside the interval row.
Replay: /opt/homebrew/bin/python3 ax_rowtest.py [N]   (expected last line: AX-ROWTEST PASS)
"""
import sys, random, json, os
from fractions import Fraction as F
import ax_verify as AV

V, GAM, MMAX = AV.V, AV.GAM, AV.MMAX
HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(20260923)


def rfrac(lo, hi, den=10 ** 5):
    return lo + (hi - lo) * F(random.randint(0, den), den)


def rtilt():
    r = random.random()
    if r < 0.25:
        m = rfrac(F(0), F(1, 200))
    elif r < 0.5:
        m = rfrac(F(4140, 10000), MMAX)
    else:
        m = rfrac(F(0), MMAX)
    return random.choice((1, -1)), m


def frame(sig, m):
    c = (1 - m * m) / (1 + m * m)
    a = 2 * m / (1 + m * m)
    return (c, sig * a), (-sig * a, c)


def verts(z, sig, m):
    u, v = frame(sig, m)
    return [(z[0] + eu * u[0] / 2 + ev * v[0] / 2, z[1] + eu * u[1] / 2 + ev * v[1] / 2)
            for eu, ev in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def chord(P, ax, t):
    o = 1 - ax
    lo, hi = min(p[ax] for p in P), max(p[ax] for p in P)
    if not (lo < t < hi):
        return None
    ys = []
    for i in range(4):
        A, B = P[i], P[(i + 1) % 4]
        if A[ax] == B[ax]:
            continue
        if min(A[ax], B[ax]) <= t <= max(A[ax], B[ax]):
            ys.append(A[o] + (t - A[ax]) * (B[o] - A[o]) / (B[ax] - A[ax]))
    return (min(ys), max(ys))


def wf(m):
    return (1 + 2 * m - m * m) / (1 + m * m)


class P1(AV.Leafsys):
    """point system with custom sides, centre zc and optional box."""
    def __init__(self, sides, s, T, zc, b=None):
        self.sides, self.d, self.s, self.T = sides, V - 4 * s, s, T
        self.hasb = b is not None
        self.nv = 5 if self.hasb else 4
        self.zc = list(zc) + ([b] if self.hasb else [])
        self.bc = b
        self.symm = False
        self.cache = {}


def row_holds(sy, name, z, b=None):
    co, rho = sy.row(name)
    dl = [z[i] - sy.zc[i] for i in range(4)] + ([b - sy.bc] if sy.hasb else [])
    for c in co:
        assert c[0] == c[1]
    return sum(c[0] * x for c, x in zip(co, dl)) <= rho[1]


def test_side(stats):
    s = random.choice((F(3937, 4000), F(12303, 12500)))
    sig, m = rtilt()
    T = AV.enclose(sig, m, m)
    w, f = wf(m), T["f"][0]
    S = random.choice("LRBT")
    ax, e = AV.AXIS[S], AV.OUT[S]
    X = rfrac(F(1), F(37, 10))
    # centre: fat holds: e*z + f/2 <= e*X ; choose poke p in [-0.2, gamma K]
    K = T["K"][0]
    p = rfrac(F(-1, 5), GAM * K) if random.random() < 0.8 else rfrac(GAM * K * F(9, 10), GAM * K)
    zax = e * (e * X - w / 2 + p)          # e z + w/2 - e X = p
    zo = rfrac(F(1), F(37, 10))
    z = (zax, zo) if ax == 0 else (zo, zax)
    assert e * zax + f / 2 <= e * X        # fat
    sides = [{k: ("wall",) for k in "LRBT"}, {k: ("wall",) for k in "LRBT"}]
    zz = (z[0], z[1], F(9), F(9))
    b = None
    if random.random() < 0.5:                  # variable boundary X = off + b, centre bc != b
        d = V - 4 * s
        b = rfrac(d, s)
        bc = rfrac(d, s)
        sides[0][S] = ("var", X - b)
        sy = P1(sides, s, [T, T], zz, bc)
        stats["varside"] += 1
    else:
        sides[0][S] = ("fixed", X)
        sy = P1(sides, s, [T, T], zz)
    P = verts(z, sig, m)
    ch = chord(P, ax, X)
    strict = p > 0
    stats["side"] += 1
    if strict != (ch is not None):
        stats["fail"].append(("poke/chord mismatch", str(m), S))
        return
    # poke bound
    if strict:
        a, c = T["a"][0], T["c"][0]
        if not (p <= GAM * K < min(a, c)):
            stats["fail"].append(("poke bound", str(m)))
        if ch[1] - ch[0] != p / K:
            stats["fail"].append(("chord length != p/K", str(m)))
    npv = row_holds(sy, f"np:0:{S}", zz, b)
    pev = row_holds(sy, f"pe:0:{S}:0", zz, b)
    if npv != (p <= 0) or pev != (p >= 0):
        stats["fail"].append(("np/pe", str(m), S))
    for mm in range(5):
        lo = row_holds(sy, f"pw:0:{S}:{mm}:lo", zz, b)
        hi = row_holds(sy, f"pw:0:{S}:{mm}:hi", zz, b)
        if strict:
            inwin = mm <= ch[0] and ch[1] <= mm + GAM
            if (lo and hi) != inwin:
                stats["fail"].append(("pw equivalence", str(m), S, mm))
            stats["pw"] += 1
            stats["inwin"] += int(inwin)


def test_psum(stats):
    s = F(3937, 4000)
    S = random.choice("LRBT")
    ax, e = AV.AXIS[S], AV.OUT[S]
    X = rfrac(F(1), F(37, 10))
    Ts, zs, ps, Ks, chs = [], [], [], [], []
    for j in (0, 1):
        sig, m = rtilt()
        T = AV.enclose(sig, m, m)
        w, K = wf(m), T["K"][0]
        p = rfrac(F(-1, 10), GAM * K)
        zax = e * (e * X - w / 2 + p)
        zo = F(j * 2) + rfrac(F(1), F(2))
        z = (zax, zo) if ax == 0 else (zo, zax)
        Ts.append(T); zs.append(z); ps.append(p); Ks.append(K)
        chs.append(chord(verts(z, sig, m), ax, X))
    sides = [{k: ("wall",) for k in "LRBT"}, {k: ("wall",) for k in "LRBT"}]
    zz = (zs[0][0], zs[0][1], zs[1][0], zs[1][1])
    b = None
    if random.random() < 0.5:
        d = V - 4 * s
        b, bc = rfrac(d, s), rfrac(d, s)
        sides[0][S] = sides[1][S] = ("var", X - b)
        sy = P1(sides, s, Ts, zz, bc)
    else:
        sides[0][S] = sides[1][S] = ("fixed", X)
        sy = P1(sides, s, Ts, zz)
    held = row_holds(sy, f"psum:{S}", zz, b)
    both = ps[0] > 0 and ps[1] > 0
    stats["psum"] += 1
    if both:
        tot = (chs[0][1] - chs[0][0]) + (chs[1][1] - chs[1][0])
        if tot <= GAM and not held:
            stats["fail"].append(("psum strict", S))
        stats["psum_both"] += 1
        stats["psum_both_budget"] += int(tot <= GAM)
        # exact identity: row lhs - rhs = K1 K2 (sum of lengths - gamma)
    else:
        if not held:
            stats["fail"].append(("psum nonpositive", S))


def sep(P, Q):
    """exact: interiors disjoint iff some edge normal of P or Q separates (closed contact allowed)."""
    for A in (P, Q):
        for i in range(2):
            n = (A[(i + 1) % 4][1] - A[i][1], -(A[(i + 1) % 4][0] - A[i][0]))
            p1 = [x * n[0] + y * n[1] for x, y in P]
            p2 = [x * n[0] + y * n[1] for x, y in Q]
            if max(p1) <= min(p2) or max(p2) <= min(p1):
                return True
    return False


def test_sat(stats):
    s = F(3937, 4000)
    Ts, zs, V4 = [], [], []
    for j in (0, 1):
        sig, m = rtilt()
        Ts.append(AV.enclose(sig, m, m))
        zs.append((rfrac(F(1), F(3)), rfrac(F(1), F(3))))
        V4.append(verts(zs[-1], sig, m))
    zz = (zs[0][0], zs[0][1], zs[1][0], zs[1][1])
    sides = [{k: ("wall",) for k in "LRBT"}, {k: ("wall",) for k in "LRBT"}]
    sy = P1(sides, s, Ts, zz)
    anyrow = any(row_holds(sy, "sat:" + l, zz) for l in AV.SATL)
    dis = sep(V4[0], V4[1])
    stats["sat"] += 1
    stats["sat_disjoint"] += int(dis)
    if dis != anyrow:
        stats["fail"].append(("sat equivalence", [str(x) for x in zz]))


def test_enclosure(stats):
    """interval rows on a random box contain the exact rows (same centre)."""
    s = random.choice((F(3937, 4000), F(12303, 12500)))
    mode = random.choice("XR")
    ct = random.choice(["C0", "C1c", "C2c", "C3", "C1i", "C1f", "C2i", "C2f", "SW"])
    r = random.randrange(4)
    T, Tp = [], []
    for j in (0, 1):
        sig, m = rtilt()
        wd = MMAX / random.choice((8, 64, 512, 4096))
        m0 = max(F(0), m - rfrac(F(0), wd))
        m1 = min(MMAX, m0 + wd)
        if m > m1:
            m = m1
        T.append(AV.enclose(sig, m0, m1))
        Tp.append(AV.enclose(sig, m, m))
        for key in ("c", "a", "w", "K", "f"):
            if not (T[-1][key][0] <= Tp[-1][key][0] <= T[-1][key][1]):
                stats["fail"].append(("tilt enclosure", key, str(m0), str(m1), str(m)))
    sy = AV.Leafsys(ct, r, s, mode, T)
    if sy.empty:
        return
    sp = AV.Leafsys(ct, r, s, mode, Tp)
    sp.zc, sp.db, sp.bc = sy.zc, sy.db, sy.bc
    names = set(sy.always())
    for opts in sy.disjunctions().values():
        for rows in opts:
            names |= set(rows)
    for nm in names:
        co, rho = sy.row(nm)
        cp, rp = sp.row(nm)
        stats["encl"] += 1
        for (a, b), (x, y) in zip(co, cp):
            if not (a <= x == y <= b):
                stats["fail"].append(("coef enclosure", nm))
        if not (rp[1] <= rho[1]):
            stats["fail"].append(("rhs enclosure", nm, float(rp[1] - rho[1])))


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    stats = {"varside": 0, "side": 0, "pw": 0, "inwin": 0, "psum": 0, "psum_both": 0, "psum_both_budget": 0,
             "sat": 0, "sat_disjoint": 0, "encl": 0, "fail": []}
    for _ in range(N):
        test_side(stats)
        test_psum(stats)
        test_sat(stats)
        if _ % 3 == 0:
            test_enclosure(stats)
    stats["n_fail"] = len(stats["fail"])
    stats["fail"] = stats["fail"][:20]
    json.dump(stats, open(os.path.join(HERE, "ax_rowtest.json"), "w"), indent=1)
    print({k: v for k, v in stats.items() if k != "fail"})
    print("first failures:", stats["fail"][:5])
    print("AX-ROWTEST", "PASS" if stats["n_fail"] == 0 else "FAIL")


if __name__ == "__main__":
    main()
