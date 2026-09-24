"""xa_lemmas.py -- auditor's exact checks of the constants and randomized/adversarial EXACT tests of the lemmas
CL (clearance cases), circle cones, SAT (with the S2 bound W), ROT (box realisation), the frame bounds and the
S2 lower bound W, all against actual geometry with rational rotations (cos, sin) = ((1-m^2), 2m)/(1+m^2).
Uses only xa_geom (own code).  Prints 'XA LEMMAS PASS'.  Tests are evidence against a wrong formula, not proofs;
the proofs are in REPORT.md s.2."""
import random, sys, os
from fractions import Fraction as Fr

if not __debug__:
    raise SystemExit("refusing to run with python -O")
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xa_geom as G

rnd = random.Random(20260924)
H = Fr(1, 2)


def rq(a, b, den=10 ** 6):
    return Fr(rnd.randint(int(a * den), int(b * den)), den)


def cs(m):
    return G.cosm(m), G.sinm(m)


# ------------------------------------------------------------------ constants
def constants():
    e = G.eps
    ell_lb = 1 - e - e * e / 2 - e ** 3 / 6
    assert ell_lb > G.s, "core side"
    er = Fr(1843, 5000)
    assert (2 * er) ** 2 <= 1 - G.gam ** 2, "SL constant"
    marg = (1 - G.gam ** 2) - (2 * er) ** 2
    assert G.LAM == G.EL + er
    assert G.V - (2 * G.s + G.d) == 2 * G.s and G.V - G.EL == G.ER, "half-turn typing identities"
    for k in range(4):
        assert G.V - k * G.s - G.s - G.d == (3 - k) * G.s and G.V - k * G.s - G.s == (3 - k) * G.s + G.d
    assert G.RR ** 2 + 2 * G.RR < 1 and G.width(G.RR) < G.W0, "rank cut"
    assert 1 + Fr(1, 64) < G.W0
    assert G.MMAX ** 2 + 2 * G.MMAX > 1, "MMAX > tan(pi/8)"
    assert (G.d + G.gam) ** 2 < 2, "sqrt2 - gamma > d (dead wall gaps)"
    assert G.ER - 3 * G.s < G.d and 2 * G.s + G.d - G.EL > G.d, "label pieces"
    # every point of F' has distance >= LAM - 1/2 from the walls; LAM > 1/2 + ... (SL used with p_x >= 1/2)
    assert G.d - Fr(3687, 10000) < H, "d - e* < 1/2 (e* > 0.3686)"
    print("constants OK; SL margin (1-g^2)-(2e_r)^2 = %.3e" % float(marg))


# ------------------------------------------------------------------ exact geometry helpers
def sq_dist2(P, c, co, si):
    dx, dy = P[0] - c[0], P[1] - c[1]
    a = co * dx + si * dy; b = -si * dx + co * dy
    ea = max(abs(a) - H, Fr(0)); eb = max(abs(b) - H, Fr(0))
    return ea * ea + eb * eb


def spec_true(spec, theta_cs, vals):
    """evaluate the spec condition (R_theta n0).(pt - ce) >= c0 at the TRUE orientation (cos, sin)."""
    _, n0, fr, c0, pt, ce, name = spec
    co, si = theta_cs
    n = (co * n0[0] - si * n0[1], si * n0[0] + co * n0[1])
    p = [vals[v] if isinstance(v, str) else v for v in pt]
    q = [vals[v] for v in ce]
    return n[0] * (p[0] - q[0]) + n[1] * (p[1] - q[1]) >= c0


def row_true(co, rhs, vals):
    return sum(c * vals[v] for v, c in co.items()) <= rhs


def verts(c, co, si):
    out = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            out.append((c[0] + H * (sx * co - sy * si), c[1] + H * (sx * si + sy * co)))
    return out


def disjoint_interiors(c1, r1, c2, r2):
    """exact: two closed unit squares have disjoint interiors iff some edge normal separates (projections overlap
    in at most one point)."""
    V1, V2 = verts(c1, *r1), verts(c2, *r2)
    for co, si in (r1, r2):
        for n in ((co, si), (-si, co)):
            p1 = [n[0] * v[0] + n[1] * v[1] for v in V1]
            p2 = [n[0] * v[0] + n[1] * v[1] for v in V2]
            if max(p1) <= min(p2) or max(p2) <= min(p1):
                return True
    return False


# ------------------------------------------------------------------ tests
def test_clear(N=4000):
    bad = 0
    for it in range(N):
        m = rq(-Fr(1, 2), Fr(1, 2))
        co, si = cs(m)
        c = (rq(1, 3), rq(1, 3))
        rho = rq(Fr(1, 100), Fr(49, 100))
        if it % 3 == 0:      # adversarial: point near a vertex or on the boundary of the clearance region
            v = verts(c, co, si)[rnd.randrange(4)]
            P = (v[0] + rq(-1, 1, 1000) * rho, v[1] + rq(-1, 1, 1000) * rho)
        elif it % 3 == 1:    # on an edge line extension, |beta| = 1/2 exactly
            a = rq(-2, 2); b = H * rnd.choice((1, -1))
            P = (c[0] + co * a - si * b, c[1] + si * a + co * b)
        else:
            P = (rq(0, 4), rq(0, 4))
        if sq_dist2(P, c, co, si) < rho * rho:
            continue
        opts = G.clear_opts(P, rho, (co, si, Fr(0), Fr(0)), ("X", "Y"), "t")
        vals = {"X": c[0], "Y": c[1]}
        if not any(all(spec_true(sp, (co, si), vals) for sp in opt) for opt in opts):
            bad += 1
    assert bad == 0, "CL counterexample"
    print("CL: %d cases, no counterexample" % N)


def test_circle(N=3000):
    for it in range(N):
        z = (rq(1, 3), rq(1, 3)); r = rq(Fr(1, 10), 1)
        if it % 2:
            ang = rq(0, 1); u = G.unitv(ang); k = rnd.choice(range(4))
            u = G.r90(u, k)
            P = (z[0] + r * u[0], z[1] + r * u[1])      # exactly on the circle
        else:
            P = (rq(0, 4), rq(0, 4))
        dd = (P[0] - z[0]) ** 2 + (P[1] - z[1]) ** 2
        if dd < r * r:
            continue
        opts = G.circle_opts(P, ("X", "Y"), r, "c")
        vals = {"X": z[0], "Y": z[1]}
        assert any(all(spec_true(sp, (Fr(1), Fr(0)), vals) for sp in opt) for opt in opts), "circle"
    print("circle cones: %d cases, no counterexample" % N)


def test_W_and_frames(N=3000):
    for it in range(N):
        m0 = rq(G.MMIN, G.MMAX); m1 = rq(m0, min(G.MMAX, m0 + rnd.choice((Fr(1, 1000), Fr(1, 50), Fr(1, 5)))))
        sg = rnd.choice((1, -1))
        tb = G.TiltBox(m0, m1, sg)
        fr = G.frame_T(tb)
        cc, sc, smax, omc = fr
        for _ in range(4):
            m = rnd.choice((m0, m1, rq(m0, m1, 10 ** 9)))
            ct, st = cs(m)
            th = (ct, sg * st)
            # phi = theta - theta_c
            sphi = th[1] * cc - th[0] * sc; cphi = th[0] * cc + th[1] * sc
            assert abs(sphi) <= smax and 1 - cphi <= omc, "frame bound"
            assert G.width(m) >= tb.wlo and G.width(m) <= tb.whi and G.fat(G.width(m)) >= tb.flo
            # psi with |psi| <= 1/64: m_psi = tan(psi/2), |m_psi| <= 1/128 gives |psi| < 1/64
            for mp in (Fr(1, 128), -Fr(1, 128), Fr(0), rq(-Fr(1, 128), Fr(1, 128), 10 ** 9)):
                cp, sp = cs(mp)
                cD = th[0] * cp + th[1] * sp; sD = th[1] * cp - th[0] * sp
                assert abs(cD) + abs(sD) >= tb.W, "S2 bound W"
    print("W (S2) and frame bounds: %d tilt boxes, no counterexample" % N)


def test_W_tight():
    """W is only a lower bound; check its slack at the binding end (psi = +-1/64 exactly is not rational, so use
    |psi| = 2 atan(1/128) < 1/64 and report the gap to W)."""
    worst = None
    for m0 in (G.MMIN, Fr(1, 100), Fr(1, 50), Fr(1, 20), Fr(1, 8), Fr(3, 10), Fr(2, 5)):
        tb = G.TiltBox(m0, min(G.MMAX, m0 + Fr(1, 100)), 1)
        c0, a0 = cs(tb.m0)
        cp, sp = cs(Fr(1, 128))
        cD = c0 * cp + a0 * sp; sD = a0 * cp - c0 * sp
        gap = abs(cD) + abs(sD) - tb.W
        assert gap >= 0
        worst = gap if worst is None else min(worst, gap)
    print("W slack at psi = 2 atan(1/128): min %.3e (>= 0)" % float(worst))


def test_sat(N=2500):
    cnt = 0
    for it in range(N):
        m0 = rq(G.MMIN, G.MMAX); m1 = rq(m0, min(G.MMAX, m0 + Fr(1, 20)))
        sg = rnd.choice((1, -1)); tb = G.TiltBox(m0, m1, sg)
        m = rq(m0, m1, 10 ** 9); ct, st = cs(m); rT = (ct, sg * st)
        mp = rq(-Fr(1, 128), Fr(1, 128), 10 ** 9); rA = cs(mp)
        z = (rq(1, 3), rq(1, 3))
        # place A near T: random direction, distance around the contact distance
        u = G.r90(G.unitv(rq(0, 1)), rnd.randrange(4))
        dist = rq(Fr(9, 10), Fr(3, 2))
        cA = (z[0] + dist * u[0], z[1] + dist * u[1])
        if not disjoint_interiors(z, rT, cA, rA):
            continue
        cnt += 1
        K = (1 + tb.W) / 2
        opts = G.sat_opts(("x", "y"), G.frame_T(tb), ("X", "Y"), G.FR_A, K, "t")
        vals = {"x": z[0], "y": z[1], "X": cA[0], "Y": cA[1]}
        ok = False
        for opt in opts:
            sp = opt[0]
            th = rT if sp[2] is not G.FR_A else rA
            if spec_true(sp, th, vals):
                ok = True; break
        assert ok, "SAT counterexample"
    print("SAT (T vs A, K=(1+W)/2): %d disjoint pairs, no counterexample" % cnt)


def test_rot(N=3000):
    for it in range(N):
        # variables: point (x,y) and centre (X,Y) in a random box
        box = {}
        for v in ("x", "y", "X", "Y"):
            a = rq(0, 4); b = a + rq(0, Fr(1, 2))
            box[v] = (a, b)
        if it % 2:
            m0 = rq(G.MMIN, G.MMAX); m1 = rq(m0, min(G.MMAX, m0 + Fr(1, 10)))
            sg = rnd.choice((1, -1)); tb = G.TiltBox(m0, m1, sg); fr = G.frame_T(tb)
            m = rq(m0, m1, 10 ** 9); ct, st = cs(m); th = (ct, sg * st)
        else:
            fr = G.FR_A; mp = rq(-Fr(1, 128), Fr(1, 128), 10 ** 9); th = cs(mp)
        n0 = G.unitv(rq(-1, 1)) if it % 3 else (Fr(rnd.choice((1, -1))), Fr(0))
        vals = {v: rq(box[v][0], box[v][1], 10 ** 7) for v in box}
        # choose c0 so that the true condition holds with small or zero slack
        n = (th[0] * n0[0] - th[1] * n0[1], th[1] * n0[0] + th[0] * n0[1])
        val = n[0] * (vals["x"] - vals["X"]) + n[1] * (vals["y"] - vals["Y"])
        c0 = val - rq(0, Fr(1, 100)) * (it % 2)
        spec = G.R(n0, fr, c0, ("x", "y"), ("X", "Y"), "r")
        assert spec_true(spec, th, vals)
        pre = G.prep(spec)
        co, rhs = G.realise(pre, box)
        assert row_true(co, rhs, vals), "ROT realisation violated by a true configuration"
        assert not G.dead_row(pre, box), "dead test excluded a true configuration"
    print("ROT realisation + dead test: %d cases, no counterexample" % N)


if __name__ == "__main__":
    constants()
    test_clear()
    test_circle()
    test_W_and_frames()
    test_W_tight()
    test_sat()
    test_rot()
    print("XA LEMMAS PASS")
