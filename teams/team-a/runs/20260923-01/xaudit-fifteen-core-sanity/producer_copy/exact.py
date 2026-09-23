"""EXACT (fractions.Fraction) admissibility and class-membership checker, plus
rationalisation of float discovery configurations.

Checker semantics (PROBLEM.tex): squares Q_k = c_k + R Q with Q=[-1/2,1/2]^2,
given by exact rational centre c_k and exact rational (cos, sin) with
cos^2+sin^2 = 1 (checked exactly).  Admissible in [0,L]^2 iff
  (a) every vertex lies in [0,L]^2 (closed square convex => Q_k in [0,L]^2);
  (b) for every pair, some edge normal of either square weakly separates the
      two vertex sets (for two convex polygons, interiors are disjoint iff a
      separating line exists, and then one parallel to an edge exists: SAT).
Class membership: unsigned tilt tau_k = dist(theta_k, (pi/2)Z) <= 1/64.
Sufficient exact test used: write the orientation up to a quarter turn with
cos' >= |sin'| > ... i.e. pick the representative (c, s) of {(c,s),(-s,c),
(-c,-s),(s,-c)} with c > 0 and |s| <= c; then tau = arctan(|s|/c) and
arctan(z) <= z for z >= 0, so |s|/c <= 1/64 (exact rational test) implies
tau <= 1/64.  (It is only sufficient; a square failing it with tau <= 1/64
would be counted as not-in-class, which is the safe direction for reporting
a class counterexample.)

Replay:  /opt/homebrew/bin/python3 exact.py check <config.json>
         /opt/homebrew/bin/python3 exact.py selftest
"""
import json, math, os, sys
from fractions import Fraction as Fr

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../../")
V = Fr(11689, 2500)
DELTA = Fr(1, 64)


def verts(c, co, si):
    h = Fr(1, 2)
    ux, uy = co * h, si * h
    vx, vy = -si * h, co * h
    return [(c[0] + a * ux + b * vx, c[1] + a * uy + b * vy) for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1))]


def separated(P, Qv, axes):
    for (nx, ny) in axes:
        a = [nx * x + ny * y for x, y in P]
        b = [nx * x + ny * y for x, y in Qv]
        if max(a) <= min(b) or max(b) <= min(a):
            return True
    return False


def canonical(co, si):
    for (c, s) in ((co, si), (-si, co), (-co, -si), (si, -co)):
        if c > 0 and abs(s) <= c:
            return c, s
    raise AssertionError("no canonical rep")


def check(squares, L, want_class=True):
    """squares: list of dicts with Fraction x,y,cos,sin. Returns report dict."""
    rep = {"n": len(squares), "L": str(L), "L_float": float(L)}
    assert len(squares) == 17
    VS = []
    ncore = 0
    for k, s in enumerate(squares):
        assert s["cos"] ** 2 + s["sin"] ** 2 == 1, "not a rotation, square %d" % k
        v = verts((s["x"], s["y"]), s["cos"], s["sin"])
        for (x, y) in v:
            assert 0 <= x <= L and 0 <= y <= L, "square %d not contained" % k
        VS.append(v)
        c, t = canonical(s["cos"], s["sin"])
        if abs(t) <= DELTA * c:
            ncore += 1
    for i in range(17):
        ai = [(squares[i]["cos"], squares[i]["sin"]), (-squares[i]["sin"], squares[i]["cos"])]
        for j in range(i + 1, 17):
            aj = [(squares[j]["cos"], squares[j]["sin"]), (-squares[j]["sin"], squares[j]["cos"])]
            assert separated(VS[i], VS[j], ai + aj), "pair %d,%d interiors overlap" % (i, j)
    rep["admissible"] = True
    rep["n_tilt_le_1_64_certified"] = ncore
    rep["in_class"] = ncore >= 15
    rep["L_le_V"] = L <= V
    return rep


def rationalize(x, ncore=15, eta=Fr(1, 10 ** 6), den=10 ** 9):
    """Float config (cx,cy,phi per square; th = sin(phi)/64 for k<ncore) ->
    exact squares: rational tan(th/2) (Pythagorean cos/sin), centres rounded
    and scaled by (1+eta) about the origin, then translated so the vertex
    bounding box starts at 0; L = larger side of that box."""
    out = []
    for k in range(17):
        cx, cy, p = x[3 * k], x[3 * k + 1], x[3 * k + 2]
        th = math.sin(p) / 64.0 if k < ncore else p
        t = Fr(math.tan(th / 2)).limit_denominator(10 ** 7)
        if k < ncore and abs(t) > Fr(1, 128):
            t = Fr(1, 128) * (1 if t > 0 else -1)
        co = (1 - t * t) / (1 + t * t)
        si = 2 * t / (1 + t * t)
        c = (Fr(cx).limit_denominator(den) * (1 + eta), Fr(cy).limit_denominator(den) * (1 + eta))
        out.append({"x": c[0], "y": c[1], "cos": co, "sin": si})
    xs, ys = [], []
    for s in out:
        for (a, b) in verts((s["x"], s["y"]), s["cos"], s["sin"]):
            xs.append(a); ys.append(b)
    x0, y0 = min(xs), min(ys)
    L = max(max(xs) - x0, max(ys) - y0)
    for s in out:
        s["x"] -= x0
        s["y"] -= y0
    return out, L


def tilt_lower_bounds_deg(squares):
    """Certified LOWER bounds (degrees, rounded down to 1e-4 deg) of the unsigned
    tilts, largest first.  tau = arctan(z), z = |s|/c in [0,1] exact.  Two valid
    lower bounds, the larger is used:
      (i)  arctan(z) >= z - z^3/3            (z >= 0);
      (ii) arctan(z) = pi/4 - arctan(w) >= 0.785398 - w,  w = (1-z)/(1+z) in [0,1]
           (pi/4 > 0.785398, arctan(w) <= w).
    Then tau_deg >= 57.2957 * max(i, ii, 0) since 180/pi > 57.2957."""
    out = []
    for s in squares:
        c, t = canonical(s["cos"], s["sin"])
        z = abs(t) / c
        w = (1 - z) / (1 + z)
        A = max(z - z ** 3 / 3, Fr(785398, 10 ** 6) - w, Fr(0))
        lb = Fr(572957, 10000) * A
        out.append(Fr(int(lb * 10000), 10000))
    out.sort(reverse=True)
    return [str(float(v)) for v in out]


def dump(squares, L, path, note):
    json.dump({"note": note, "L": str(L), "L_float": float(L),
               "squares": [{k: str(v) for k, v in s.items()} for s in squares]},
              open(path, "w"), indent=1)


def load(path):
    d = json.load(open(path))
    sq = [{k: Fr(s[k]) for k in ("x", "y", "cos", "sin")} for s in d["squares"]]
    return sq, Fr(d["L"])


def selftest():
    # Negative control: Team B's exact rational E1 at L = V (copied locally by
    # `git show 49d4f23:...` into controls/e1_rational_at_V.json).
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "controls/e1_rational_at_V.json")
    sqs, L = load(p)
    r = check(sqs, L)
    print("E1@V:", r)
    assert r["admissible"] and r["L_le_V"] and not r["in_class"] and r["n_tilt_le_1_64_certified"] == 10
    # mutation: push one axis square into its neighbour -> must be rejected
    bad = [dict(s) for s in sqs]
    bad[1]["y"] -= Fr(1, 10 ** 6)
    bad[6]["y"] += Fr(1, 2)
    try:
        check(bad, L)
        raise SystemExit("mutation NOT rejected")
    except AssertionError as e:
        print("mutation rejected:", e)
    print("SELFTEST PASS")


if __name__ == "__main__":
    if sys.argv[1] == "selftest":
        selftest()
    elif sys.argv[1] == "check":
        sqs, L = load(sys.argv[2])
        print(check(sqs, L))
