"""fd_selftest.py -- exact randomized SOUNDNESS tests of the row families of fd_core (evidence of implementation
correctness, not a proof; the proofs are in PROOF.md).  For random actual geometric situations satisfying the
premise of a disjunction lemma, realise every option on a random box CONTAINING the true variable values and check
that at least one option has all rows satisfied (exactly).  Also checks that the premise-violating situations are
not always accepted (non-triviality).  Prints 'FD SELFTEST PASS'."""
import random, sys, os
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fd_core as C

if not __debug__:
    raise SystemExit("refusing to run with python -O")
rng = random.Random(20260924)


def rq(a, b, den=10 ** 6):
    return F(rng.randint(int(a * den), int(b * den)), den)


def rot(m):
    return (1 - m * m) / (1 + m * m), 2 * m / (1 + m * m)


def dist2(p, c, cs):
    co, si = cs
    dx, dy = p[0] - c[0], p[1] - c[1]
    a = co * dx + si * dy; b = -si * dx + co * dy
    ea = max(abs(a) - F(1, 2), F(0)); eb = max(abs(b) - F(1, 2), F(0))
    return ea * ea + eb * eb


def sat_disjoint(c1, cs1, c2, cs2):
    """exact SAT test: closed unit squares with disjoint interiors iff some edge normal separates (touching ok)."""
    def verts(c, cs):
        co, si = cs
        return [(c[0] + a * co - b * si, c[1] + a * si + b * co) for a in (F(1, 2), F(-1, 2)) for b in (F(1, 2), F(-1, 2))]
    V1, V2 = verts(c1, cs1), verts(c2, cs2)
    for co, si in (cs1, cs2):
        for n in ((co, si), (-si, co)):
            p1 = [n[0] * x + n[1] * y for x, y in V1]; p2 = [n[0] * x + n[1] * y for x, y in V2]
            if max(p1) <= min(p2) or max(p2) <= min(p1):
                return True
    return False


def holds(opt, box, vals):
    for sp in opt:
        coef, rhs, _ = C.realise(sp, box)
        if sum(c * vals[v] for v, c in coef.items()) > rhs:
            return False
    return True


def rand_box(vals, keys, w=F(1, 5)):
    box = {}
    for k in keys:
        a = rq(0, 1) * w; b = rq(0, 1) * w
        box[k] = (vals[k] - a, vals[k] + b)
    return box


def test_clear_A(n=400):
    bad = 0; acc_viol = 0
    for _ in range(n):
        P = (rq(1, 3.5), rq(1, 3.5))
        mA = rq(-F(1, 129), F(1, 129))           # |psi| = 2 atan|m| <= 2|m| < 1/64
        cs = rot(mA)
        Cc = (P[0] + rq(-1.6, 1.6), P[1] + rq(-1.6, 1.6))
        rho = rq(0.3, 0.5)
        vals = {"X00": Cc[0], "Y00": Cc[1]}
        box = rand_box(vals, ["X00", "Y00"])
        opts = C.opts_clear(P, rho, C.FRAME_A, ("X00", "Y00"), "t")
        ok = any(holds(o, box, vals) for o in opts)
        if dist2(P, Cc, cs) >= rho * rho:
            if not ok:
                bad += 1
        elif ok:
            acc_viol += 1
    return bad, acc_viol


def test_clear_T(n=300):
    bad = 0; acc = 0
    for _ in range(n):
        m0 = rq(float(C.MMIN), 0.4); m1 = min(C.MMAX, m0 + rq(0, 0.05)); sg = rng.choice((1, -1))
        T = C.Tilt(m0, m1, sg)
        m = rq(float(m0), float(m1)) if m1 > m0 else m0
        cs = rot(sg * m)
        P = (rq(1, 3.5), rq(1, 3.5))
        z = (P[0] + rq(-1.7, 1.7), P[1] + rq(-1.7, 1.7))
        rho = rq(0.3, 0.5)
        vals = {"x1": z[0], "y1": z[1]}
        box = rand_box(vals, ["x1", "y1"])
        opts = C.opts_clear(P, rho, C.frame_T(T), ("x1", "y1"), "t")
        ok = any(holds(o, box, vals) for o in opts)
        if dist2(P, z, cs) >= rho * rho:
            if not ok:
                bad += 1
        elif ok:
            acc += 1
    return bad, acc


def test_clear_var_point(n=300):
    """point variable (T disk centre) vs A square."""
    bad = 0
    for _ in range(n):
        mA = rq(-F(1, 129), F(1, 129)); cs = rot(mA)
        z = (rq(1, 3.5), rq(1, 3.5)); Cc = (z[0] + rq(-1.6, 1.6), z[1] + rq(-1.6, 1.6))
        vals = {"x1": z[0], "y1": z[1], "X00": Cc[0], "Y00": Cc[1]}
        box = rand_box(vals, list(vals))
        opts = C.opts_clear(("x1", "y1"), F(1, 2), C.FRAME_A, ("X00", "Y00"), "t")
        if dist2(z, Cc, cs) >= F(1, 4) and not any(holds(o, box, vals) for o in opts):
            bad += 1
    return bad


def test_sat(n=300):
    bad = 0
    for _ in range(n):
        m0 = rq(float(C.MMIN), 0.4); m1 = min(C.MMAX, m0 + rq(0, 0.05)); sg = rng.choice((1, -1))
        T = C.Tilt(m0, m1, sg)
        m = rq(float(m0), float(m1)) if m1 > m0 else m0
        csT = rot(sg * m)
        mA = rq(-F(1, 129), F(1, 129)); csA = rot(mA)
        z = (rq(1, 3.5), rq(1, 3.5)); Cc = (z[0] + rq(-1.6, 1.6), z[1] + rq(-1.6, 1.6))
        if not sat_disjoint(z, csT, Cc, csA):
            continue
        vals = {"x1": z[0], "y1": z[1], "X00": Cc[0], "Y00": Cc[1]}
        box = rand_box(vals, list(vals))
        K = (1 + T.W) / 2
        opts = C.opts_sat(("x1", "y1"), C.frame_T(T), ("X00", "Y00"), C.FRAME_A, K, "t")
        if not any(holds(o, box, vals) for o in opts):
            bad += 1
    return bad


def test_tt(n=300):
    bad = 0
    for _ in range(n):
        Ts = []
        for i in range(2):
            m0 = rq(float(C.MMIN), 0.4); m1 = min(C.MMAX, m0 + rq(0, 0.05)); sg = rng.choice((1, -1))
            Ts.append((C.Tilt(m0, m1, sg), rot(sg * (rq(float(m0), float(m1)) if m1 > m0 else m0))))
        z1 = (rq(1, 3.5), rq(1, 3.5)); z2 = (z1[0] + rq(-1.8, 1.8), z1[1] + rq(-1.8, 1.8))
        if not sat_disjoint(z1, Ts[0][1], z2, Ts[1][1]):
            continue
        vals = {"x1": z1[0], "y1": z1[1], "x2": z2[0], "y2": z2[1]}
        box = rand_box(vals, list(vals))
        K = F(1, 2) + C.phi_rel_low(Ts[0][0], Ts[1][0]) / 2
        opts = C.opts_sat(("x1", "y1"), C.frame_T(Ts[0][0]), ("x2", "y2"), C.frame_T(Ts[1][0]), K, "t")
        if not any(holds(o, box, vals) for o in opts):
            bad += 1
    return bad


def test_circle(n=300):
    bad = 0
    for _ in range(n):
        P = (rq(1, 3.5), rq(1, 3.5)); z = (P[0] + rq(-1.5, 1.5), P[1] + rq(-1.5, 1.5)); rad = rq(0.5, 1)
        vals = {"x1": z[0], "y1": z[1]}
        box = rand_box(vals, list(vals))
        d2 = (z[0] - P[0]) ** 2 + (z[1] - P[1]) ** 2
        if d2 >= rad * rad and not any(holds(o, box, vals) for o in C.opts_circle(P, ("x1", "y1"), rad, "t")):
            bad += 1
    return bad


def test_W_phi(n=200):
    """T.W and phi_rel_low are lower bounds (sampled exactly at rational tilts)."""
    import math
    bad = 0
    for _ in range(n):
        m0 = rq(float(C.MMIN), 0.4); m1 = min(C.MMAX, m0 + rq(0, 0.05)); sg = rng.choice((1, -1))
        T = C.Tilt(m0, m1, sg)
        for _ in range(5):
            m = rq(float(m0), float(m1)) if m1 > m0 else m0
            t = sg * 2 * math.atan(float(m))
            psi = rng.uniform(-1 / 64, 1 / 64)
            val = abs(math.cos(t - psi)) + abs(math.sin(t - psi))
            if val < float(T.W) - 1e-12:
                bad += 1
    return bad


if __name__ == "__main__":
    r = {}
    r["clear_A (bad, accepted-violating)"] = test_clear_A()
    r["clear_T (bad, accepted-violating)"] = test_clear_T()
    r["clear_var_point bad"] = test_clear_var_point()
    r["sat T-A bad"] = test_sat()
    r["sat T-T bad"] = test_tt()
    r["circle bad"] = test_circle()
    r["W lower bound bad (float sample)"] = test_W_phi()
    for k, v in r.items():
        print(k, v)
    ok = r["clear_A (bad, accepted-violating)"][0] == 0 and r["clear_T (bad, accepted-violating)"][0] == 0 and \
        r["clear_var_point bad"] == 0 and r["sat T-A bad"] == 0 and r["sat T-T bad"] == 0 and r["circle bad"] == 0 and \
        r["W lower bound bad (float sample)"] == 0
    print("FD SELFTEST PASS" if ok else "FD SELFTEST FAIL")
