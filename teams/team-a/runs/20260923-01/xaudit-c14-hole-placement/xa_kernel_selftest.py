"""Self-test of the auditor's kernel (exact): for random cells (tan interval, centre box) the inner body K
must lie inside every square T(t,z) of the cell.  Samples exact Pythagorean orientations (c,sn) with
sn/c inside the tan interval (including values near both ends) and rational centres in the box
(including its corners), and tests every vertex of K against |(x-z).u| <= 1/2, |(x-z).v| <= 1/2.
Also checks tan enclosures against math.tan (information) and the tilt(1/64) core containment
1/(cos+sin) > s.  usage: python3 xa_kernel_selftest.py"""
import random, math
from fractions import Fraction as Fr
import xa_kernel as K

def pyth_in(ma, mb, rnd):
    # rational u = tan(phi/2) with tan(phi) in [ma,mb]
    for _ in range(200):
        f = rnd.random() if rnd.random() < 0.8 else rnd.choice([0.0, 1.0])
        tt = float(ma) + f * float(mb - ma)
        u = Fr(math.tan(math.atan(tt) / 2)).limit_denominator(10 ** 7)
        c, s = (1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)
        if ma <= s / c <= mb:
            return c, s
    return None

def main():
    rnd = random.Random(7)
    bad = 0; tests = 0
    for it in range(400):
        a = rnd.uniform(0, 30); w = rnd.choice([0.5, 0.1, 0.01, 0.001])
        ma, mb = K.tan_range_deg(Fr(a).limit_denominator(1000), Fr(a + w).limit_denominator(1000))
        T, TD, R = K.cell_data(ma, mb)
        cx = Fr(rnd.randint(0, 5000), 1000); cy = Fr(rnd.randint(0, 5000), 1000)
        r = Fr(1, rnd.choice([64, 256, 4096]))
        P = K.inner_body(cx, cy, r, T, TD, R)
        if not P: continue
        for j in range(6):
            cs = pyth_in(ma, mb, rnd)
            if cs is None: continue
            c, s = cs
            zx = cx + r * rnd.choice([-1, 1, Fr(rnd.randint(-100, 100), 100)])
            zy = cy + r * rnd.choice([-1, 1, Fr(rnd.randint(-100, 100), 100)])
            for sign in (1,):
                for (x, y) in P:
                    dx, dy = x - zx, y - zy
                    tests += 1
                    if abs(dx * c + dy * s) > Fr(1, 2) or abs(-dx * s + dy * c) > Fr(1, 2):
                        bad += 1
    print('containment tests:', tests, 'violations:', bad)
    # tan enclosures (information)
    worst = 0
    for deg in [Fr(i, 4) for i in range(0, 181)]:
        lo, hi = K.tan_range_deg(deg, deg)
        tv = math.tan(math.radians(float(deg)))
        worst = max(worst, abs(float(lo) - tv) if deg > 0 else 0, abs(float(hi) - tv))
        assert float(lo) <= tv + 1e-15 and float(hi) >= tv - 1e-15
    print('tan enclosure width (max |bound - float tan|):', worst)
    (sl, sh), (cl, ch) = K._sin_cos(Fr(1, 64))
    print('1/(cos+sin)(1/64) >= 1/(ch+sh) =', float(1 / (ch + sh)), '> s =', float(K.S), 1 / (ch + sh) > K.S)
    print('XA_KERNEL_SELFTEST', 'PASS' if bad == 0 and 1 / (ch + sh) > K.S else 'FAIL')

if __name__ == '__main__':
    main()
