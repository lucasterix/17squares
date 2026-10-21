"""Team A exact checks for the DTL-DRAFT audit and TEAM-B-R01-DTLCOMMON.

Own code; imports only rperp_kernel.py (this directory).  Fractions only in
decisions; floats appear only in printed labels.

Replay (from the worktree root):
  /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/xaudit-b-dtl/check_dtl.py
Expected last line: DTL-CHECKS: ALL EXPECTATIONS MET
"""
import json
import os
import random
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rperp_kernel import load_config, square_vertices  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
V = Fr(11689, 2500)
fails = []


def expect(name, cond):
    print(("  ok   " if cond else "  FAIL ") + name)
    if not cond:
        fails.append(name)


def pyth(tau):
    """cos, sin of 2*atan(tau), exact."""
    d = 1 + tau * tau
    return (1 - tau * tau) / d, 2 * tau / d


def rot_sub(c1, s1, c2, s2):
    """cos, sin of (t1 - t2)."""
    return c1 * c2 + s1 * s2, s1 * c2 - c1 * s2


def fold_cs(c, s):
    """(cos a, sin a) of a = fold(t), given cos t, sin t."""
    x, y = abs(c), abs(s)
    return (x, y) if x >= y else (y, x)


def chord_poly_unit(poly, uc, us, cval):
    """Exact closed chord length of poly on {<x,u> = cval}, u = (uc, us) unit rational."""
    d = (-us, uc)
    pts = []
    m = len(poly)
    for i in range(m):
        a, b = poly[i], poly[(i + 1) % m]
        ta = a[0] * uc + a[1] * us
        tb = b[0] * uc + b[1] * us
        if ta == cval:
            pts.append(a[0] * d[0] + a[1] * d[1])
        if (ta < cval < tb) or (tb < cval < ta):
            lam = (cval - ta) / (tb - ta)
            p = (a[0] + lam * (b[0] - a[0]), a[1] + lam * (b[1] - a[1]))
            pts.append(p[0] * d[0] + p[1] * d[1])
    return (max(pts) - min(pts)) if pts else Fr(0)


def interior_chord(poly, uc, us, cval):
    ts = [v[0] * uc + v[1] * us for v in poly]
    if not (min(ts) < cval < max(ts)):
        return Fr(0)
    return chord_poly_unit(poly, uc, us, cval)


def fact1_formula(ca, sa, t):
    """Interior chord from the repaired Fact 1 (t = c - m_Q)."""
    w = ca + sa
    if sa == 0:
        return Fr(1) if 0 < t < 1 else Fr(0)
    if not (0 < t < w):
        return Fr(0)
    return min(t / (sa * ca), 1 / ca, (w - t) / (sa * ca))


# ---------------------------------------------------------------- Part 1
def part1_fact1():
    print("== Part 1: Fact 1 with SIGNED relative angle and window shift (exact, own polygon chords)")
    rng = random.Random(20260923)
    taus = [Fr(0), Fr(1, 10), Fr(-1, 10), Fr(3, 7), Fr(-3, 7), Fr(37, 79), Fr(-43, 130), Fr(41, 99), Fr(1, 1)]
    ncheck = 0
    bad = 0
    mism_unsigned = 0
    for tt in taus:
        c, s = pyth(tt) if tt != 1 else (Fr(0), Fr(1))
        for tp in taus:
            uc, us = pyth(tp) if tp != 1 else (Fr(0), Fr(1))
            cx, cy = Fr(rng.randint(0, 100), 37), Fr(rng.randint(0, 100), 41)
            poly = square_vertices(cx, cy, c, s)
            ca, sa = fold_cs(*rot_sub(c, s, uc, us))  # signed relative angle
            cau, sau = fold_cs(*rot_sub(*fold_cs(c, s), uc, us))  # unsigned reading
            mQ = min(v[0] * uc + v[1] * us for v in poly)
            w = ca + sa
            samples = [Fr(0), sa, ca, w, w / 2] + [w * Fr(rng.randint(-50, 1050), 1000) for _ in range(40)]
            for t in samples:
                got = interior_chord(poly, uc, us, mQ + t)
                want = fact1_formula(ca, sa, t)
                ncheck += 1
                if got != want:
                    bad += 1
                if fact1_formula(cau, sau, t) != got:
                    mism_unsigned += 1
            # window: {c : chi >= h} = m_Q + [h sa ca, w - h sa ca] for 0<h<=1/ca (sa>0)
            if sa > 0:
                for h in (Fr(1, 2), Fr(9, 10), Fr(1), 1 / ca):
                    lo, hi = mQ + h * sa * ca, mQ + w - h * sa * ca
                    e = Fr(1, 10 ** 9)
                    okw = (interior_chord(poly, uc, us, lo) >= h and interior_chord(poly, uc, us, hi) >= h
                           and interior_chord(poly, uc, us, lo - e) < h and interior_chord(poly, uc, us, hi + e) < h)
                    ncheck += 1
                    if not okw:
                        bad += 1
    print("  %d exact comparisons, %d mismatches (signed); unsigned-reading formula mismatches: %d" % (ncheck, bad, mism_unsigned))
    expect("Fact 1 + shifted window agree with exact polygon chords (signed reading)", bad == 0)
    expect("unsigned reading of Fact 1 disagrees somewhere (so signs matter)", mism_unsigned > 0)


# ---------------------------------------------------------------- Part 2
def part2_C3():
    print("== Part 2: exact counterexample C3 to the unsigned admissibility reading")
    a_c, a_s = pyth(Fr(1, 10))            # a = 2 atan(1/10)
    c, s = a_c, -a_s                      # square of signed angle -a
    uc, us = a_c, a_s                     # line normal at +a
    ca_u, sa_u = fold_cs(*rot_sub(*fold_cs(c, s), uc, us))
    expect("unsigned reading gives relative fold 0", sa_u == 0)
    lam_u = ca_u + sa_u - 2 * sa_u * ca_u
    rho = Fr(99, 100)
    expect("unsigned reading: rho=99/100 < lambda=1 'admissible' with h=1", rho < lam_u and Fr(1) <= 1 / ca_u)
    ca, sa = fold_cs(*rot_sub(c, s, uc, us))  # true alpha = 2a
    lam = ca + sa - 2 * sa * ca
    expect("true lambda(2a,1) = 61839641/104060401 < rho", lam == Fr(61839641, 104060401) and lam < rho)
    poly = square_vertices(Fr(5), Fr(5), c, s)
    mQ = min(v[0] * uc + v[1] * us for v in poly)
    c0 = mQ + sa * ca - Fr(1, 1000)
    best = Fr(0)
    for k in range(-5, 6):
        best = max(best, interior_chord(poly, uc, us, c0 + k * rho))
    print("  max interior chord of the square on the lattice c0 + rho Z: %.6f (< h = 1)" % float(best))
    expect("covering step fails: no lattice line has chord >= h = 1", best < 1)
    # the conclusion is not refuted for n = 1 (see AUDIT.md): the mirror symmetry of the container gives
    # Phi(Theta) = Phi(-Theta), so one-sign angle sets cannot give a counterexample to the bound itself.


# ---------------------------------------------------------------- Part 3
class Q2:
    """a + b sqrt2 with rational a, b (exact)."""
    def __init__(self, a, b=0):
        self.a, self.b = Fr(a), Fr(b)

    def __add__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(self.a + o.a, self.b + o.b)
    __radd__ = __add__

    def __sub__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(self.a - o.a, self.b - o.b)

    def __rsub__(self, o):
        return Q2(o) - self

    def __mul__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(self.a * o.a + 2 * self.b * o.b, self.a * o.b + self.b * o.a)
    __rmul__ = __mul__

    def inv(self):
        n = self.a * self.a - 2 * self.b * self.b
        return Q2(self.a / n, -self.b / n)

    def __truediv__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return self * o.inv()

    def __eq__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return self.a == o.a and self.b == o.b


def part3_nogo():
    print("== Part 3: single-direction no-go (closed-form proof, see AUDIT.md section 1.4)")
    R2 = Q2(0, 1)
    rng = random.Random(7)
    ok_id = True
    for _ in range(200):
        L = Fr(rng.randint(3000, 6000), 1000)
        h = Fr(rng.randint(1, 999), 1000)
        k = Fr(rng.randint(900, 1000), 1000)
        # universal: r = sqrt2 - h
        g = (Q2(L * L) / h - R2 * L) / (R2 - h) - R2 * L / h - 1
        lhs = Q2(h) * (R2 - h) * (g - 16)
        rhs = Q2(17 * h * h + L * L - 2 * L) - R2 * (17 * h)
        ok_id &= (lhs == rhs)
        # spread: r = sqrt2 - h k
        g2 = (Q2(L * L) / h - R2 * L) / (R2 - h * k) - R2 * L / h - 1
        lhs2 = Q2(h) * (R2 - h * k) * (g2 - 16)
        rhs2 = Q2(17 * k * h * h + L * L - 2 * L) - R2 * (h * (17 + L * (1 - k)))
        ok_id &= (lhs2 == rhs2)
    expect("identities h(r2-h)(g-16)=17h^2-17r2 h+L^2-2L and the k-version hold exactly (Q(sqrt2), 200 pts)", ok_id)
    Lu = Fr(40823, 10000)
    expect("universal: L=40823/10000 has L^2-2L >= 17/2 (so N >= 17 for all universally admissible params)",
           Lu * Lu - 2 * Lu >= Fr(17, 2))
    Lb = Fr(40822, 10000)
    expect("universal threshold is 1+sqrt(19/2): L=4.0822 has L^2-2L < 17/2", Lb * Lb - 2 * Lb < Fr(17, 2))
    # spread set: delta = pi/68 <= 22/476 (pi < 22/7); k = cos 2delta >= 1 - 2 delta^2
    du = Fr(22, 476)
    klo = 1 - 2 * du * du
    for Ls in (Fr(41, 10), Fr(4091, 1000)):
        Delta = 2 * (17 + Ls * (1 - klo)) ** 2 - 68 * klo * (Ls * Ls - 2 * Ls)
        expect("spread: Delta(k_lo) <= 0 at L=%s (Delta=%.4g)" % (Ls, float(Delta)), Delta <= 0)
        expect("spread: regime-1 monotonicity L > sqrt2 (1+delta_up) at L=%s" % Ls, Ls * Ls > 2 * (1 + du) ** 2)
    # 1/cos(delta) < sqrt2 needed for sqrt2 - h k > 0: cos delta >= 1 - delta^2/2
    cdl = 1 - du * du / 2
    expect("spread: h <= 1/cos(delta) < sqrt2/k so sqrt2 - h k > 0", 2 * cdl * cdl > 1)


# ---------------------------------------------------------------- Part 4
def part4_common():
    print("== Part 4: TEAM-B-R01-DTLCOMMON certified pairs (own arithmetic)")
    pairs = [(Fr(131, 2000), Fr(3, 2500)), (Fr(42, 625), Fr(1, 2000)),
             (Fr(681, 10000), Fr(1, 10000)), (Fr(343, 5000), Fr(0))]
    import math
    for tb, te in pairs:
        cb, sb = pyth(tb)
        ce, se = pyth(te)
        F = V * (cb + sb) - 2 * sb * cb
        lam = ce + se - 2 * se * ce
        margin = 5 * lam - F
        cond = F < 5 * lam and V < 5 * cb and cb >= sb and ce >= se
        fc1_not = 3 < (V - 2) * (cb + sb)  # FC1 bound 2+3/w(beta2) < V
        print("  (tau_b,tau_e)=(%s,%s) ~ (%.4f deg, %.4f deg): 5lam-F = %.3e, V<5cos: %s, FC1 bound at beta2 below V: %s"
              % (tb, te, math.degrees(2 * math.atan(tb)), math.degrees(2 * math.atan(te)), float(margin),
                 V < 5 * cb, fc1_not))
        expect("pair (%s,%s) satisfies F(beta2) < 5 lambda(eps,1), V/cos(beta2) < 5" % (tb, te), cond)
        expect("pair (%s,%s): FC1 does not already exclude common tilt beta2" % (tb, te), fc1_not)
    # E1 controls: some pair of E1 squares has fold(theta_i-theta_j) > 2 eps_max, via |sin 2(ti-tj)| > sin(4 eps)
    ce, se = pyth(Fr(3, 2500))
    c2, s2 = ce * ce - se * se, 2 * se * ce
    sin4e = 2 * s2 * c2
    d = json.load(open(os.path.join(ROOT, "archive/legacy_workspace/candidate_data.json")))
    E1 = [(Fr(q["cos"]), Fr(q["sin"])) for q in d["squares"]]
    for tag, cs in (("E1 (60-digit data as rationals)", E1),
                    ("E1 rational packing at V", [(q[2], q[3]) for q in load_config(os.path.join(HERE, "inputs", "e1_rational_at_V.json")).sq]),
                    ("E1V certificate packing at V", [(q[2], q[3]) for q in load_config(os.path.join(HERE, "inputs", "e1v_certificate.json")).sq])):
        best = Fr(0)
        for i in range(len(cs)):
            for j in range(i + 1, len(cs)):
                cd, sd = rot_sub(cs[i][0], cs[i][1], cs[j][0], cs[j][1])
                best = max(best, abs(2 * sd * cd))
        print("  %s: max |sin 2(ti-tj)| = %.5f vs sin(4 eps_max) = %.5f" % (tag, float(best), float(sin4e)))
        expect("%s lies outside every DTLCOMMON domain" % tag, best > sin4e)
    # sanity of the proof's construction (sampled, labelled): explicit rho, t0 and exact N(V) <= 16
    print("  proof-construction sanity (sample of beta values, exact N(V) on the explicit lattice):")
    worstN = 0
    for tb, te in pairs:
        ce, se = pyth(te)
        lam = ce + se - 2 * se * ce
        for num in range(0, 21):
            tbeta = tb * num / 20
            cb, sb = pyth(tbeta)
            sig = sb * cb
            E = V * (cb + sb)
            F = E - 2 * sig
            rho = (F / 5 + lam) / 2 if tbeta > 0 else (V / 5 + lam) / 2
            assert F / 5 < rho < lam or (tbeta == 0 and V / 5 <= rho < lam)
            if tbeta > 0:
                lo = max(Fr(0), E - sig - 5 * rho)
                t0 = (lo + sig) / 2
            else:
                t0 = V - 4 * rho
            box = [(Fr(0), Fr(0)), (V, Fr(0)), (V, V), (Fr(0), V)]
            # normal u = (cos beta, sin beta); m_B = 0 for 0 <= beta <= pi/4
            N = 0
            for k in range(-3, 12):
                S = interior_chord(box, cb, sb, t0 + k * rho)
                N += int(S // 1)
            worstN = max(worstN, N)
    expect("explicit lattice of the proof gives N(V) <= 16 on all 84 sampled (pair, beta) cases (max %d)" % worstN,
           worstN <= 16)


def main():
    part1_fact1()
    part2_C3()
    part3_nogo()
    part4_common()
    if fails:
        print("DTL-CHECKS: FAILURES: %s" % fails)
        sys.exit(1)
    print("DTL-CHECKS: ALL EXPECTATIONS MET")


if __name__ == "__main__":
    main()
