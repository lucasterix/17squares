"""fd_stress.py -- EXACT stress test (task 2): at a FIXED exact configuration of 16 closed unit squares
(the (0101,0202) obstruction points of c14-rev5-lemmas and adversary-rks1, which are actual 16-square packings),
certify that every point p of [1/2, V-1/2]^2 is at distance < R from some square, i.e. no open disk of
radius R (in particular R = 1/2) centred in [1/2, V-1/2]^2 misses all interiors.
Method: adaptive quadtree; a closed cell is accepted with square Q if all four corners have dist(corner, Q) < R
(dist to a convex set is convex, so its max over the cell is attained at a corner).  Squares: centre + rational
rotation c = (1-m^2)/(1+m^2), s = 2m/(1+m^2); dist^2 = max(|a|-1/2,0)^2 + max(|b|-1/2,0)^2 exactly.
Also reports, for each file, the smallest R in a list for which the cover succeeds (a certified upper bound on the
largest free-disk radius).  Exact Fractions only.  Prints 'FD STRESS PASS'."""
import json, sys
from fractions import Fraction as F

if not __debug__:
    raise SystemExit("refusing to run with python -O")
V = F(11689, 2500)


def load(path):
    d = json.load(open(path))
    sq = []
    if "A" in d:
        for k, v in d["A"].items():
            sq.append(("A" + k, F(v[0]), F(v[1]), F(v[2])))
    else:
        for k, v in d["cores"].items():
            sq.append(("A" + k, F(v[0]), F(v[1]), F(0)))
    for i in range(2):
        sq.append(("T%d" % i, F(d["T"][i][0]), F(d["T"][i][1]), d["signs"][i] * F(d["m"][i])))
    out = []
    for name, x, y, m in sq:
        c = (1 - m * m) / (1 + m * m); s = 2 * m / (1 + m * m)
        out.append((name, x, y, c, s))
    return out


def d2(px, py, q):
    _, x, y, c, s = q
    dx, dy = px - x, py - y
    a = c * dx + s * dy; b = -s * dx + c * dy
    ea = abs(a) - F(1, 2); eb = abs(b) - F(1, 2)
    ea = ea if ea > 0 else 0; eb = eb if eb > 0 else 0
    return ea * ea + eb * eb


def cover(sq, R, maxdepth=14):
    R2 = R * R
    stack = [(F(1, 2), V - F(1, 2), F(1, 2), V - F(1, 2), 0)]
    cells = 0
    while stack:
        x0, x1, y0, y1, dep = stack.pop()
        corners = ((x0, y0), (x0, y1), (x1, y0), (x1, y1))
        ok = False
        for q in sq:
            if all(d2(cx, cy, q) < R2 for cx, cy in corners):
                ok = True; break
        if ok:
            cells += 1; continue
        if dep >= maxdepth:
            return False, cells, (x0, x1, y0, y1)
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        stack += [(x0, xm, y0, ym, dep + 1), (xm, x1, y0, ym, dep + 1), (x0, xm, ym, y1, dep + 1), (xm, x1, ym, y1, dep + 1)]
    return True, cells, None


if __name__ == "__main__":
    Rs = [F(x, 100) for x in (12, 15, 20, 25, 30, 35, 40, 45)]
    allok = True
    for path in sys.argv[1:]:
        sq = load(path)
        ok, cells, bad = cover(sq, F(1, 2))
        best = None
        if ok:
            for R in Rs:
                okR, _, _ = cover(sq, R, maxdepth=12)
                if okR:
                    best = R; break
        allok &= ok
        print("%s: no free disk of radius 1/2: %s (%d cells); certified max free radius < %s" % (
            path.split("/")[-1], "YES" if ok else "NO", cells, best))
    print("FD STRESS PASS" if allok else "FD STRESS FAIL")
