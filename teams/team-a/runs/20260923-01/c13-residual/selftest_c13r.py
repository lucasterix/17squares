"""selftest_c13r.py -- exact self-tests of the kernels (information; the proofs are in C13_RESIDUAL.md).

T1  TiltSet envelope equals the direct minimum over sub-intervals (exact, random rational U).
T2  chord lower bound <= exact chord: random rational half-angle tangents inside the tilt box
    (exact rational cos/sin), random rational offsets; exact chord from the square's vertices.
T3  the RS refutation never refutes a cell tuple containing an exact feasible point: the exact
    witnesses of rs_witness.py (tilt 2 atan(1/10) in [11.18, 12]) with tiny cells around them.
T4  inner bodies of c2d_gen are inside the squares: random exact centres in the cell and random
    exact rotations in the tilt interval, every vertex of K inside the closed square (exact).
T5  the area-Hall relaxation is feasible for an exact constant-pattern configuration
    (squares covering hole boxes), i.e. AH does not exclude an obviously consistent demand.
usage: python3 selftest_c13r.py  -> SELFTEST_C13R PASS
"""
from fractions import Fraction as Fr
import random, json
from c13r_kernel import V, s, d, h, gamma, TiltSet, TiltBox, chord_lb, tan_half_deg, trig_from_tau
from rslp_cert import RSInstance
from c2d_gen import Gen

rnd = random.Random(20260923)

def exact_chord(tau, U):
    c, sn = trig_from_tau(tau)
    P = [(c * a - sn * b, sn * a + c * b) for (a, b) in ((Fr(-1, 2), Fr(-1, 2)), (Fr(1, 2), Fr(-1, 2)), (Fr(1, 2), Fr(1, 2)), (Fr(-1, 2), Fr(1, 2)))]
    xs = []
    for i in range(4):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % 4]
        if (y1 - U) * (y2 - U) < 0:
            xs.append(x1 + (U - y1) * (x2 - x1) / (y2 - y1))
    return (max(xs) - min(xs)) if len(xs) == 2 else Fr(0)

def t1_t2():
    for (a, b) in ((Fr(89, 100), Fr(12)), (Fr(559, 50), Fr(12)), (Fr(31, 5), Fr(12)), (Fr(28), Fr(45))):
        ts = TiltSet(a, b)
        tl = tan_half_deg(a)[1]; th = tan_half_deg(b)[0]
        for _ in range(200):
            U = Fr(rnd.randrange(0, 760), 1000)
            assert ts.chord_lb(U) == min(chord_lb(tb, U) for tb in ts.subs)
            tau = tl + (th - tl) * Fr(rnd.randrange(0, 1001), 1000)
            assert ts.chord_lb(U) <= exact_chord(tau, U), (a, b, U, tau)
    return True

def t3():
    W = json.load(open('rs_witnesses.json'))
    for key, w in W.items():
        m = tuple(int(c) for c in key)
        inst = RSInstance(m, [(Fr(559, 50), Fr(12))] * 4, 48)
        ys = sorted(Fr(y) for y in w['heights'])
        eps = Fr(1, 10 ** 6)
        cells = tuple((y - eps, y + eps) for y in ys)
        assert not inst.refuted(cells), key
    return True

def inside(K, P):
    # P convex counter-clockwise; closed containment
    for (x, y) in K:
        for i in range(4):
            (x1, y1), (x2, y2) = P[i], P[(i + 1) % 4]
            if (x2 - x1) * (y - y1) - (y2 - y1) * (x - x1) < 0:
                return False
    return True

def t4():
    G = Gen([(1, 1), (1, 2), (2, 2)], [(Fr(559, 50), Fr(12)), (Fr(87, 10), Fr(12)), (Fr(31, 5), Fr(12)), (Fr(89, 100), Fr(12))])
    n = 0
    for i in range(4):
        a, b = G.boxes[i]
        tl = tan_half_deg(a)[1]; th = tan_half_deg(b)[0]
        for _ in range(60):
            x0 = Fr(rnd.randrange(1300, 3300), 1000); y0 = Fr(rnd.randrange(1300, 3300), 1000)
            r = Fr(1, 2 ** rnd.randrange(3, 7))
            xc = (x0, x0 + r); yc = (y0, y0 + r)
            for sg in (1, -1):
                K = G.K(i, xc, yc, sg)
                if K is None: continue
                for _ in range(4):
                    tau = tl + (th - tl) * Fr(rnd.randrange(0, 1001), 1000)
                    c, sn = trig_from_tau(tau); sn = sg * sn
                    zx = x0 + r * Fr(rnd.randrange(0, 1001), 1000); zy = y0 + r * Fr(rnd.randrange(0, 1001), 1000)
                    P = [(zx + c * u - sn * v, zy + sn * u + c * v) for (u, v) in ((Fr(-1, 2), Fr(-1, 2)), (Fr(1, 2), Fr(-1, 2)), (Fr(1, 2), Fr(1, 2)), (Fr(-1, 2), Fr(1, 2)))]
                    assert inside(K, P), (i, xc, yc, sg, tau)
                    n += 1
    return n

def t5():
    from hall_const import ah_feasible
    # three near-axis squares exactly covering three hole boxes and a fourth large-tilt square:
    # the demands (603/10000 each in its own box, none for tilt > 28) satisfy Hall
    f, ch = ah_feasible(((0, 0), (1, 1), (2, 2)), [(Fr(30), Fr(45)), (Fr(1), Fr(5)), (Fr(1), Fr(5)), (Fr(1), Fr(5))])
    assert f
    return True

if __name__ == '__main__':
    print('T1/T2 envelope and chord bounds', t1_t2())
    print('T3 witnesses not refuted', t3())
    print('T4 inner bodies inside squares, exact checks:', t4())
    print('T5 AH feasible on a consistent configuration', t5())
    print('SELFTEST_C13R PASS')
