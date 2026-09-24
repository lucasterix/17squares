"""HEURISTIC discovery (floats): minimum total corner count of a unit square of tilt t over centre positions,
period s' at L = V.  Output is only a hint; any claim is re-verified exactly elsewhere."""
import math, sys
V = 11689 / 2500
def run(sp, t, N):
    dp = V - 4 * sp
    X = sorted([k * sp for k in range(1, 5)] + [dp + k * sp for k in range(0, 4)])
    pts = [(x, y) for x in X for y in X]
    c, s = math.cos(t), math.sin(t)
    w = c + s
    best = (99, None)
    a0 = 2 * sp  # one period cell in the middle
    for i in range(N):
        for j in range(N):
            cx = a0 + sp * i / N; cy = a0 + sp * j / N
            n = 0
            for (x, y) in pts:
                dx, dy = x - cx, y - cy
                if abs(dx * c + dy * s) < 0.5 and abs(-dx * s + dy * c) < 0.5:
                    n += 1
            if n < best[0]:
                best = (n, (cx, cy))
    return best
for sp in [float(a) for a in sys.argv[1].split(',')]:
    for t in [float(eval(a)) for a in sys.argv[2].split(',')]:
        print('sp=%.6f t=%.6f rad (%.4f deg): min total %s' % (sp, t, math.degrees(t), run(sp, t, int(sys.argv[3]))), flush=True)
