"""HEURISTIC (float discovery only): minimum over centre positions of the 4-corner-phase count for a square of tilt t
at the unit-type period s' (container V). Not evidence."""
import math, sys
V = 11689 / 2500
def run(sp, tdeg, n=300):
    dp = V - 4 * sp
    X = sorted([dp + k * sp for k in range(4)] + [sp + k * sp for k in range(4)])
    pts = [(x, y) for x in X for y in X]
    t = math.radians(tdeg); c, s = math.cos(t), math.sin(t)
    best = (99, None); hist = {}
    for i in range(n):
        for j in range(n):
            cx = 1.5 + sp * i / n; cy = 1.5 + sp * j / n
            k = 0
            for (x, y) in pts:
                dx, dy = x - cx, y - cy
                if abs(dx * c + dy * s) < 0.5 and abs(-dx * s + dy * c) < 0.5: k += 1
            hist[k] = hist.get(k, 0) + 1
            if k < best[0]: best = (k, (cx, cy))
    return best, dict(sorted(hist.items()))
if __name__ == '__main__':
    sp = float(sys.argv[1]); n = int(sys.argv[3]) if len(sys.argv) > 3 else 300
    for td in [float(x) for x in sys.argv[2].split(',')]:
        b, h = run(sp, td, n)
        print(f"s'={sp} t={td}: min count {b[0]} at {b[1]}; histogram {h}", flush=True)
