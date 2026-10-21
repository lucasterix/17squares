"""xa_exact_tests.py -- exact adversarial tests of Lemma Z, of the symmetry reduction, and of the
kernel (xaudit-rd-area).  Own code; imports only xa_kernel and the standard library.

 T1  kernel self-check: Green-theorem integral == brute-force clipping integral (exact equality)
     on random rational squares and random NON-symmetric weights.
 T2  Lemma Z counterexample search (exact): random non-symmetric weights (sizes 1..10, zeros,
     single-hot sub-cell, single hot column/row), exact rational unit squares of unsigned tilt up to
     12.7 deg (both orientations), centre x (or y) coordinate OUTSIDE the zone (including both zone
     endpoints exactly and the gap/band edges): I_W >= 1 must hold exactly.
 T3  sharpness (non-vacuity): with centre coordinates INSIDE the zone, deficits I_W < 1 occur.
 T4  symmetry reduction (exact): for the two certified weights, I_W of a random square equals I_W of
     its reduced representative (orientation +t, centre in o + [0, s/2]^2), exactly; and the same
     test on a non-D4 weight detects the asymmetry (negative control of the test).
Replay:  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 xa_exact_tests.py   (-> xa_exact_tests.json)
"""
import json, random, os, hashlib
from fractions import Fraction as Fr
from xa_kernel import S, D, H, O, V, Weight, green_integral, brute_integral, load_weight_json

HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(97531)
out = {}

def rot_from_u(u):
    """exact unit vector (c, sn) = ((1-u^2)/(1+u^2), 2u/(1+u^2)); unsigned tilt 2 atan|u|."""
    return (1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)

def square(z, c, sn, half=Fr(1, 2)):
    x0, y0 = z
    return [(x0 + half * (x * c - y * sn), y0 + half * (x * sn + y * c))
            for (x, y) in ((1, -1), (1, 1), (-1, 1), (-1, -1))]

def rand_weight(m, kind):
    if kind == "random":
        X = [[Fr(random.choice([0, 0, 1, 2, 5, 9, 30])) for _ in range(m)] for _ in range(m)]
    elif kind == "hot":
        X = [[Fr(0)] * m for _ in range(m)]
        X[random.randrange(m)][random.randrange(m)] = Fr(1)
    elif kind == "col":
        X = [[Fr(0)] * m for _ in range(m)]
        a = random.randrange(m)
        for b in range(m):
            X[a][b] = Fr(random.randint(0, 3))
        X[a][0] += 1
    else:  # row
        X = [[Fr(0)] * m for _ in range(m)]
        b = random.randrange(m)
        for a in range(m):
            X[a][b] = Fr(random.randint(0, 3))
        X[0][b] += 1
    tot = sum(sum(r) for r in X)
    if tot == 0:
        X[0][0] = Fr(1); tot = Fr(1)
    return [[v * m * m / tot for v in r] for r in X]

# ---------------------------------------------------------------- T1
t1 = True
for trial in range(10):
    m = random.choice([1, 3, 8, 10])
    X = rand_weight(m, "random")
    W = Weight(X)
    u = Fr(random.randint(-120, 120), 1000)
    c, sn = rot_from_u(u)
    z = (Fr(random.randint(0, 50000), 10000), Fr(random.randint(0, 50000), 10000))
    P = square(z, c, sn)
    t1 &= (green_integral(P, W) == brute_integral(P, X))
out["T1_green_equals_bruteforce_10_cases"] = t1
print("T1 Green integral == brute-force clipping (exact, 10 random non-symmetric cases):", t1)

# ---------------------------------------------------------------- T2 / T3
def zone_data(c, sn):
    w = abs(c) + abs(sn)
    l = w - S * (w * w - 1)
    return w, l, l / 2 - H, S - l / 2      # zone (mod s) = (zlo, zhi)

def outside_coord(zlo, zhi):
    """a coordinate whose residue mod s is outside (zlo, zhi); includes exact endpoints."""
    k = random.randint(-1, 5)
    choice = random.random()
    if choice < 0.15:
        r = zlo
    elif choice < 0.30:
        r = zhi
    elif choice < 0.40:
        r = Fr(0)
    elif choice < 0.50:
        r = D                       # start of the band
    elif choice < 0.70:
        r = zlo * Fr(random.randint(0, 1000), 1000)
    else:
        r = zhi + (S - zhi) * Fr(random.randint(0, 999), 1000)
    return k * S + r

def inside_coord(zlo, zhi):
    k = random.randint(1, 3)
    return k * S + zlo + (zhi - zlo) * Fr(random.randint(1, 999), 1000)

t2_tests = 0; t2_min = None; t2_ok = True; t3_min = None; t3_def = 0
for trial in range(60):
    m = random.choice([1, 2, 3, 5, 8, 10])
    kind = random.choice(["random", "random", "hot", "col", "row"])
    X = rand_weight(m, kind)
    W = Weight(X)
    for rep in range(6):
        u = Fr(random.randint(-111, 111), 1000)           # |tilt| <= 2 atan(0.111) < 12.67 deg
        c, sn = rot_from_u(u)
        w, l, zlo, zhi = zone_data(c, sn)
        assert l >= 2 * H
        which = random.choice("xy")
        a = outside_coord(zlo, zhi)
        b = Fr(random.randint(-20000, 60000), 10000)
        z = (a, b) if which == "x" else (b, a)
        val = green_integral(square(z, c, sn), W)
        t2_tests += 1
        t2_ok &= (val >= 1)
        t2_min = val if t2_min is None or val < t2_min else t2_min
        # T3: both coordinates inside the zone
        z3 = (inside_coord(zlo, zhi), inside_coord(zlo, zhi))
        v3 = green_integral(square(z3, c, sn), W)
        t3_min = v3 if t3_min is None or v3 < t3_min else t3_min
        t3_def += (v3 < 1)
out["T2_lemmaZ"] = {"tests": t2_tests, "all_ge_1": t2_ok, "min_value": str(t2_min), "min_float": float(t2_min)}
out["T3_inside_zone"] = {"tests": t2_tests, "deficit_count": t3_def, "min_float": float(t3_min)}
print(f"T2 Lemma Z (exact, {t2_tests} squares outside the zone, non-symmetric weights): all I_W >= 1: {t2_ok};"
      f" min = {float(t2_min):.15f}")
print(f"T3 inside the zone: {t3_def} of {t2_tests} squares have I_W < 1 (min {float(t3_min):.4f}); lemma is not vacuous")

# ---------------------------------------------------------------- T4 symmetry reduction
def reduce(z, c, sn):
    """own implementation of the reduction: returns (z', c', sn') with sn' >= 0 and
    z' in o + [0, s/2]^2 such that the squares are images under a symmetry of a D4 weight."""
    x, y = z
    if sn < 0:                       # reflection y -> 2o - y maps orientation -t to +t
        y = 2 * O - y
        sn = -sn
    # translate into o + [-s/2, s/2)^2
    import math
    kx = math.floor((x - O + S / 2) / S); ky = math.floor((y - O + S / 2) / S)
    p, q = x - kx * S - O, y - ky * S - O
    assert -S / 2 <= p < S / 2 and -S / 2 <= q < S / 2
    # rotate by rho^k about o: rho(p, q) = (-q, p)
    for _ in range(4):
        if p >= 0 and q >= 0:
            break
        p, q = -q, p
    assert 0 <= p <= S / 2 and 0 <= q <= S / 2
    return (O + p, O + q), c, sn

wfiles = ["../rd-area/weights/W_T8.28.json", "../rd-area/weights/W10_T9.0.json"]
t4 = {}
for wf in wfiles:
    X = load_weight_json(json.load(open(os.path.join(HERE, wf))))
    W = Weight(X)
    eq = True
    for trial in range(25):
        u = Fr(random.randint(-90, 90), 1000)
        c, sn = rot_from_u(u)
        z = (Fr(random.randint(-30000, 60000), 10000), Fr(random.randint(-30000, 60000), 10000))
        z2, c2, sn2 = reduce(z, c, sn)
        eq &= (green_integral(square(z, c, sn), W) == green_integral(square(z2, c2, sn2), W))
    t4[wf] = eq
# negative control of the test: a non-D4 weight
Xn = rand_weight(8, "random")
Wn = Weight(Xn)
neq = 0
for trial in range(25):
    u = Fr(random.randint(-90, 90), 1000)
    c, sn = rot_from_u(u)
    z = (Fr(random.randint(-30000, 60000), 10000), Fr(random.randint(-30000, 60000), 10000))
    z2, c2, sn2 = reduce(z, c, sn)
    neq += (green_integral(square(z, c, sn), Wn) != green_integral(square(z2, c2, sn2), Wn))
out["T4_symmetry_reduction_exact_equal"] = t4
out["T4_negative_control_nonD4_mismatches_of_25"] = neq
print("T4 symmetry reduction, exact equality on 25 random squares per weight:", t4)
print(f"T4 negative control (non-D4 weight): {neq} of 25 reductions change the value (must be > 0)")
ok = t1 and t2_ok and t3_def > 0 and all(t4.values()) and neq > 0
out["ALL_OK"] = ok
json.dump(out, open(os.path.join(HERE, "xa_exact_tests.json"), "w"), indent=1)
print("XA_EXACT_TESTS:", "ALL OK" if ok else "FAILURE")
