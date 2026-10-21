"""Self-tests of r14_check.py (checker validation, not a certificate).

1. exact chord of Sq vs a brute-force float membership scan (random squares);
2. cover_ok on hand-made cases;
3. positive instance: one square of tilt ~10 deg in the bottom-left corner
   cell with K = Lambda = {0,3} passes the line checks and the hole check;
4. negative instances: the same square shifted onto a full band fails.

Replay: /opt/homebrew/bin/python3 r14_selftest.py   -> R14_SELFTEST PASS
"""
import os
import random
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r14_check as R  # noqa: E402


def rat_frame(t):
    t = F(t)
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)


def test_chords():
    rng = random.Random(5)
    for _ in range(40):
        c, sn = rat_frame(F(rng.randint(1, 400), 1000))
        T = R.Sq(F(rng.randint(800, 3800), 1000), F(rng.randint(800, 3800), 1000), c, sn)
        for _ in range(10):
            X = F(rng.randint(0, 4675), 1000)
            ch = T.chord(X)
            # float scan
            ys = [k / 2000 for k in range(0, 9400)]
            inside = [y for y in ys if abs(float(T.u[0]) * (float(X) - float(T.cx)) + float(T.u[1]) * (y - float(T.cy))) < 0.5
                      and abs(float(T.v[0]) * (float(X) - float(T.cx)) + float(T.v[1]) * (y - float(T.cy))) < 0.5]
            if ch is None:
                assert len(inside) <= 1
            else:
                assert inside, (X, ch)
                assert abs(min(inside) - float(ch[0])) < 1e-3 and abs(max(inside) - float(ch[1])) < 1e-3


def test_cover():
    w = F(1689, 2500)
    # constant chord [1.1, 1.5] inside window [1, 1+w]
    assert R.cover_ok(None, (F(11, 10), F(11, 10)), (F(3, 2), F(3, 2)), w, 4)
    # chord [0.9, 1.3] fits no window of width w (it straddles 1)
    assert not R.cover_ok(None, (F(9, 10), F(9, 10)), (F(13, 10), F(13, 10)), w, 4)
    # chord moving from [0.1,0.5] to [1.1,1.5]: crosses the forbidden zone -> fail
    assert not R.cover_ok(None, (F(1, 10), F(11, 10)), (F(1, 2), F(3, 2)), w, 4)
    # 3-core windows overlap: [0.9,1.3] fits [0, 1+ (1+w)]
    assert R.cover_ok(None, (F(9, 10), F(9, 10)), (F(13, 10), F(13, 10)), 1 + w, 3)


def test_instances():
    c, sn = rat_frame(F(875, 10000))   # tan(t/2) = 0.0875 -> t ~ 10 deg
    T = R.Sq(F(3, 5), F(3, 5), c, sn)
    e = R.check_lines([T], (0, 3), "columns")
    assert e is None, e
    e = R.check_lines([T.transposed()], (0, 3), "rows")
    assert e is None, e
    err, regions = R.check_holes([T], (0, 3), (0, 3))
    assert err is None and sorted(regions) == [(0, 0)], (err, sorted(regions))
    # shifted so that the square's fat part covers the full band C_1 (n = 4): must fail
    T2 = R.Sq(F(17, 10), F(3, 5), c, sn)
    e = R.check_lines([T2], (0, 3), "columns")
    assert e is not None
    # certification of an incompatible cell: square at cell (1,1) with K = Lambda = {0,3}
    T3 = R.Sq(F(185, 100), F(185, 100), c, sn)
    err, _ = R.check_holes([T3], (0, 3), (0, 3))
    assert err is not None


if __name__ == "__main__":
    test_chords()
    test_cover()
    test_instances()
    print("R14_SELFTEST PASS")
