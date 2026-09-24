"""HEURISTIC (floats): adversarial search for a counterexample to UG1 (a unit square in [0,V]^2 with NO corner-phase
probe of period s' in its interior).  UG1 is proved analytically; this only tries to break it numerically."""
import math, sys
V = 11689 / 2500
sp = float(sys.argv[1]); N = int(sys.argv[2])
dp = V - 4 * sp
X = sorted([k * sp for k in range(1, 5)] + [dp + k * sp for k in range(0, 4)])
pts = [(x, y) for x in X for y in X]
best = (99, None)
for it in range(0, 46):
    t = math.radians(it)
    c, s = math.cos(t), math.sin(t); hw = (c + s) / 2
    for i in range(N + 1):
        for j in range(N + 1):
            cx = hw + (V - 2 * hw) * i / N; cy = hw + (V - 2 * hw) * j / N
            n = sum(1 for (x, y) in pts if abs((x - cx) * c + (y - cy) * s) < 0.5 and abs(-(x - cx) * s + (y - cy) * c) < 0.5)
            if n < best[0]:
                best = (n, (it, round(cx, 5), round(cy, 5)))
print("s'=%s: minimum corner count over tilts 0..45 deg (1 deg steps) and a %dx%d centre grid: %s" % (sp, N + 1, N + 1, best))
