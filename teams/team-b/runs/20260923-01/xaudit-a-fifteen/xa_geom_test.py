"""xa_geom_test.py -- exact rational tests of the geometric facts behind the Route I rows
(Team B, xaudit-a-fifteen).  Rational m gives exact c = (1-m^2)/(1+m^2), a = 2m/(1+m^2), so a
square's vertices are exact rationals.  Checks, for seeded random (m, sigma, centre):
  G1 the edge-normal table of xa_check.Tilt.normals (extreme vertex, lower/upper, left/right);
  G2 the fat-interval length f = w - gamma(w^2-1): chord(x_c +- f/2) == gamma exactly and
     chord > gamma strictly inside, < gamma outside (tested at sample offsets);
  G3 a poke of depth p in (0, gamma K] crosses exactly the two edges at the extreme vertex; chord
     endpoints lie on the two edge lines of the table normals; chord length == p/K;
  G4 the SAT half-width of the other square along n equals (|n.u_o| + |n.v_o|)/2 (vertex max);
  G5 the core lemma: the centred axis-parallel open square of side s lies in the square and every
     axis-parallel line through it has chord >= 1, at tilts <= 1/64 (rational m with 2 atan m <= 1/64).
Exact Fractions; the tests are necessary-condition sanity checks, not proofs.
Usage: python xa_geom_test.py [N]
"""
import sys, os, random
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xa_check as X

GAM = X.GAM


def square(m, sigma, z):
    c = (1 - m * m) / (1 + m * m)
    a = 2 * m / (1 + m * m)
    u = (c, sigma * a)
    v = (-sigma * a, c)
    verts = []
    for al, be in ((1, 1), (-1, 1), (-1, -1), (1, -1)):          # counterclockwise order
        verts.append((z[0] + (al * u[0] + be * v[0]) / 2, z[1] + (al * u[1] + be * v[1]) / 2))
    return c, a, u, v, verts


def vchord(verts, x):
    """closed chord [ylo, yhi] of the polygon on the vertical line at x (None if empty)."""
    ys = []
    n = len(verts)
    for i in range(n):
        p, q = verts[i], verts[(i + 1) % n]
        if (p[0] - x) * (q[0] - x) <= 0 and p[0] != q[0]:
            t = (x - p[0]) / (q[0] - p[0])
            ys.append(p[1] + t * (q[1] - p[1]))
        elif p[0] == q[0] == x:
            ys += [p[1], q[1]]
    if not ys:
        return None
    return (min(ys), max(ys))


def hchord(verts, y):
    sw = [(p[1], p[0]) for p in verts]
    return vchord(sw, y)


def ptv(n):
    return (n[0][0], n[1][0])          # exact interval of a point box -> value


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    rng = random.Random(20260923)
    bad = 0
    cnt = {"G1": 0, "G2": 0, "G3": 0, "G4": 0, "G5": 0}
    for it in range(N):
        m = F(rng.randint(1, 41421), 100000)             # m in (0, 0.41421] < sqrt2 - 1
        sigma = rng.choice((1, -1))
        z = (F(rng.randint(1000, 3000), 1000), F(rng.randint(1000, 3000), 1000))
        c, a, u, v, verts = square(m, sigma, z)
        T = X.Tilt(sigma, m, m + F(1, 10 ** 9)) if m + F(1, 10 ** 9) <= X.MMAX else X.Tilt(sigma, m - F(1, 10 ** 9), m)
        w = c + a
        K = a * c
        f = w - GAM * (w * w - 1)
        # exact normals at this m (interval enclosures of T contain them; use the table's structure)
        nu = {"u": u, "v": v, "-u": (-u[0], -u[1]), "-v": (-v[0], -v[1])}
        tab = {1: {"L": ("-u", "v"), "R": ("-v", "u"), "B": ("-u", "-v"), "T": ("v", "u")},
               -1: {"L": ("-v", "-u"), "R": ("u", "v"), "B": ("-v", "u"), "T": ("-u", "v")}}[sigma]
        # consistency of the table with xa_check.Tilt.normals (interval signs)
        for S in "LRBT":
            n1, n2 = T.normals(S)
            e1, e2 = nu[tab[S][0]], nu[tab[S][1]]
            for nI, e in ((n1, e1), (n2, e2)):
                for k in (0, 1):
                    lo, hi = nI[k]
                    if not (lo - F(1, 10 ** 6) <= e[k] <= hi + F(1, 10 ** 6)):
                        bad += 1
                        print("table mismatch with xa_check", S, m, sigma)
        # G1: extreme vertex and adjacent edge normals
        key = {"L": lambda p: p[0], "R": lambda p: -p[0], "B": lambda p: p[1], "T": lambda p: -p[1]}
        for S in "LRBT":
            ext = min(verts, key=key[S])
            n1, n2 = nu[tab[S][0]], nu[tab[S][1]]
            # vertex lies on both edge lines: n.(P - z) = 1/2
            ok = all((n[0] * (ext[0] - z[0]) + n[1] * (ext[1] - z[1])) == F(1, 2) for n in (n1, n2))
            if S in "LR":
                ok &= n1[1] < 0 < n2[1]
                ok &= (n1[0] < 0 and n2[0] < 0) if S == "L" else (n1[0] > 0 and n2[0] > 0)
            else:
                ok &= n1[0] < 0 < n2[0]
                ok &= (n1[1] < 0 and n2[1] < 0) if S == "B" else (n1[1] > 0 and n2[1] > 0)
            cnt["G1"] += 1
            if not ok:
                bad += 1
                print("G1 fail", S, m, sigma)
        # G2: fat interval
        for sgn in (1, -1):
            xb = z[0] + sgn * f / 2
            ch = vchord(verts, xb)
            cnt["G2"] += 1
            if ch is None or ch[1] - ch[0] != GAM:
                bad += 1
                print("G2 boundary fail", m, sigma, ch and float(ch[1] - ch[0]))
            for e in (F(1, 7), F(1, 3), F(99, 100)):
                xi = z[0] + sgn * e * f / 2
                xo = z[0] + sgn * (f / 2 + e * (w - f) / 2)
                ci, co = vchord(verts, xi), vchord(verts, xo)
                if not (ci[1] - ci[0] > GAM and (co is None or co[1] - co[0] < GAM)):
                    bad += 1
                    print("G2 inside/outside fail", m, sigma, e)
        # G3: pokes on all four sides
        for S in "LRBT":
            n1, n2 = nu[tab[S][0]], nu[tab[S][1]]
            for frac in (F(1, 5), F(1, 2), F(1)):
                p = frac * GAM * K
                if S == "L":
                    X0 = z[0] - w / 2 + p; ch = vchord(verts, X0); P1 = lambda t: (X0, t)
                elif S == "R":
                    X0 = z[0] + w / 2 - p; ch = vchord(verts, X0); P1 = lambda t: (X0, t)
                elif S == "B":
                    X0 = z[1] - w / 2 + p; ch = hchord(verts, X0); P1 = lambda t: (t, X0)
                else:
                    X0 = z[1] + w / 2 - p; ch = hchord(verts, X0); P1 = lambda t: (t, X0)
                lo, hi = P1(ch[0]), P1(ch[1])
                ok = (n1[0] * (lo[0] - z[0]) + n1[1] * (lo[1] - z[1]) == F(1, 2)
                      and n2[0] * (hi[0] - z[0]) + n2[1] * (hi[1] - z[1]) == F(1, 2)
                      and ch[1] - ch[0] == p / K and p < min(a, c))
                cnt["G3"] += 1
                if not ok:
                    bad += 1
                    print("G3 fail", S, m, sigma, frac)
        # G4: SAT half-widths against a second random square
        m2 = F(rng.randint(0, 41421), 100000)
        s2 = rng.choice((1, -1))
        c2, a2, u2, v2, verts2 = square(m2, s2, (F(0), F(0)))
        for n in (u, v):
            hw = max(n[0] * p[0] + n[1] * p[1] for p in verts2)
            want = (abs(n[0] * u2[0] + n[1] * u2[1]) + abs(n[0] * v2[0] + n[1] * v2[1])) / 2
            cnt["G4"] += 1
            if hw != want:
                bad += 1
                print("G4 fail")
        # G5: core lemma at small tilt: tan(t/2) = m5 <= tan(1/128); tan(1/128) > 1/128
        m5 = F(rng.randint(0, 781), 100000)             # <= 0.00781 < 1/128 < tan(1/128)
        c5, a5, u5, v5, verts5 = square(m5, sigma, (F(0), F(0)))
        s = F(3937, 4000)
        okc = True
        for cx, cy in ((s / 2, s / 2), (-s / 2, s / 2), (s / 2, -s / 2), (-s / 2, -s / 2)):
            okc &= abs(u5[0] * cx + u5[1] * cy) <= F(1, 2) and abs(v5[0] * cx + v5[1] * cy) <= F(1, 2)
        for e in (-s / 2, -s / 4, F(0), s / 3, s / 2):
            ch = vchord(verts5, e)
            okc &= ch is not None and ch[1] - ch[0] >= 1
            ch = hchord(verts5, e)
            okc &= ch is not None and ch[1] - ch[0] >= 1
        cnt["G5"] += 1
        if not okc:
            bad += 1
            print("G5 fail", m5)
    print(cnt, "failures", bad, "GEOM", "PASS" if bad == 0 else "FAIL")


if __name__ == "__main__":
    main()
