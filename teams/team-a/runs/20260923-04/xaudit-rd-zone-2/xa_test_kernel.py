"""xa_test_kernel.py -- validation of xa_kernel (Green's-theorem integral) against the brute-force clipping
reference, invariances and simple closed forms.  Exact comparisons (Fraction ==).
Usage: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 xa_test_kernel.py WEIGHT.json [N]"""
import sys, random, time
from fractions import Fraction as Fr
from xa_kernel import *

def main():
    X, sha = load_weight(sys.argv[1])
    N = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    B = Band(X)
    rnd = random.Random(12345)
    # 1. a full band cell and a full period square
    cell = [(D, D), (S, D), (S, S), (D, S)]
    assert B.integral(cell) == 1 == brute_integral(cell, X)
    per = [(Fr(1, 3), Fr(1, 7)), (Fr(1, 3) + S, Fr(1, 7)), (Fr(1, 3) + S, Fr(1, 7) + S), (Fr(1, 3), Fr(1, 7) + S)]
    assert B.integral(per) == 1, B.integral(per)
    print('band cell = 1, period square = 1: OK')
    # 2. random rational squares: Green == brute force, exactly
    t0 = time.time(); tg = 0.0; tb = 0.0; maxfl = 0.0
    for k in range(N):
        u = Fr(rnd.randint(0, 2000), rnd.randint(2001, 9000))
        c, sn = rot_u(u)
        if rnd.random() < 0.5: sn = -sn
        cx = Fr(rnd.randint(0, 10 ** 6), 10 ** 6) * 3 + Fr(1, 2)
        cy = Fr(rnd.randint(0, 10 ** 6), 10 ** 6) * 3 + Fr(1, 2)
        a = Fr(rnd.randint(300, 500), 1000)
        P = square_ccw(cx, cy, c, sn, a)
        t1 = time.time(); g = B.integral(P); tg += time.time() - t1
        t1 = time.time(); b = brute_integral(P, X); tb += time.time() - t1
        assert g == b, (k, float(g), float(b))
        f = B.integralf([(float(x), float(y)) for x, y in P])
        maxfl = max(maxfl, abs(f - float(g)))
        # invariances: s-translation, reflection y -> 2o - y, quarter turn about (o,o)
        Pt = [(x + S, y - 2 * S) for x, y in P]
        assert B.integral(Pt) == g
        Pr = [(x, 2 * O - y) for x, y in reversed(P)]
        assert B.integral(Pr) == g
        Pq = [(2 * O - y, x) for x, y in P]
        assert B.integral(Pq) == g
    print(f'{N} random squares: Green == brute force exactly; s-translation, reflection, quarter-turn '
          f'invariance exact; max |float - exact| = {maxfl:.2e}; time Green {tg:.2f}s brute {tb:.2f}s')
    # 3. random convex polygons (triangles) with a vertical edge
    for k in range(10):
        x0 = Fr(rnd.randint(0, 10 ** 5), 10 ** 5) * 2
        y0 = Fr(rnd.randint(0, 10 ** 5), 10 ** 5) * 2
        P = [(x0, y0), (x0 + Fr(7, 10), y0 + Fr(1, 5)), (x0, y0 + Fr(9, 10))]
        assert B.integral(P) == brute_integral(P, X)
    print('10 triangles with a vertical edge: OK')
    print('KERNEL TESTS PASS', sha[:16])

if __name__ == '__main__':
    main()
