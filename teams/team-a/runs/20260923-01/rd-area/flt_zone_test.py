"""HEURISTIC float sanity test (information only) of the zone lemma: a square of tilt t <= 11.9
deg whose centre coordinate (mod s) lies OUTSIDE (l/2 - h, s - l/2), l = w - s(w^2-1), has weighted
band integral >= 1 for every weight; inside the zone it can be < 1."""
import math, random, json, sys
from fractions import Fraction as Fr
from rd_kernel import weight_from_orbits, to_float_weight, rect, weighted_integral, S, D, H
s, d, h = float(S), float(D), float(H)
random.seed(7)
Ws = {"uniform": [[1.0]*8 for _ in range(8)]}
for fn in sys.argv[1:]:
    J = json.load(open(fn))
    Ws[fn] = to_float_weight(weight_from_orbits(J["m"], {tuple(k): Fr(v) for k, v in zip(J["keys"], J["orbit_values"])}))
for name, Xf in Ws.items():
    worst_out = 9; worst_in = 9; n = 0
    for trial in range(6000):
        t = random.uniform(0, 11.9); tr = math.radians(t)
        w = math.cos(tr) + math.sin(tr); l = w - s*(w*w - 1)
        lo, hi = l/2 - h, s - l/2
        cx = random.uniform(0, 5*s); cy = random.uniform(0, 5*s)
        sg = random.choice((1, -1))
        v = weighted_integral(rect((cx, cy), math.cos(sg*tr), math.sin(sg*tr), 0.5), Xf, s, d, h)
        inx = lo < (cx % s) < hi; iny = lo < (cy % s) < hi
        if inx and iny: worst_in = min(worst_in, v)
        else: worst_out = min(worst_out, v); n += 1
    print(f"{name}: min over {n} centres outside zone = {worst_out:.6f} (must be >= 1 - rounding); min inside zone = {worst_in:.4f}")

# random ARBITRARY (non-symmetric) weights, tilts up to 12.7 deg, squares outside the zone
random.seed(99)
worst = 9
for trial in range(40):
    m = random.choice([3, 5, 8])
    Xr = [[random.random() ** 3 for _ in range(m)] for _ in range(m)]
    tot = sum(map(sum, Xr)); Xr = [[v * m * m / tot for v in r] for r in Xr]
    for k in range(60):
        t = random.uniform(0, 12.7); tr = math.radians(t) * random.choice((1, -1))
        w = math.cos(abs(tr)) + math.sin(abs(tr)); l = w - s * (w * w - 1)
        lo, hi = l / 2 - h, s - l / 2
        while True:
            cx, cy = random.uniform(0, 5 * s), random.uniform(0, 5 * s)
            if not (lo < cx % s < hi and lo < cy % s < hi):
                break
        v = weighted_integral(rect((cx, cy), math.cos(tr), math.sin(tr), 0.5), Xr, s, d, h)
        worst = min(worst, v)
print(f"random arbitrary weights (2400 cases, tilts <= 12.7): min I_W outside zone = {worst:.12f} (>= 1 up to rounding)")
