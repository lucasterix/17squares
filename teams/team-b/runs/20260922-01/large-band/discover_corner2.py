"""DISCOVERY ONLY (floating point).  Tests the conjectured corner inequality
    G_b(Q) <= (h/2) * x_l(Q)
where x_l(Q) is the left end of the chord of Q on the line y = h, for unit
squares with folded tilt >= alpha, sin(alpha) >= h, inside the quadrant.
Prints the maximum of G_b - (h/2) x_l found by random search + local refine.
"""
import math, random, sys
from discover_corner import square, G, chord_h

def excess(cx, cy, th, h):
    g = G(cx, cy, th, h)
    if g is None:
        return None
    Q = square(cx, cy, th)
    ch = chord_h(Q, h)
    xl = ch[0] if ch else 0.0
    return g - h/2*xl

def run(alpha, hfrac, trials, seed=2):
    rnd = random.Random(seed)
    h = hfrac*math.sin(math.radians(alpha))
    best = (-1e9, None)
    for _ in range(trials):
        th = math.radians(rnd.uniform(alpha, 90-alpha))
        w = abs(math.cos(th)) + abs(math.sin(th))
        cx = w/2 + rnd.uniform(0, 1.2)**2
        cy = w/2 + rnd.uniform(0, 1.2)**2
        e = excess(cx, cy, th, h)
        if e is not None and e > best[0]:
            best = (e, [cx, cy, th])
    # local refine
    e0, p = best
    step = 0.01
    while step > 1e-7:
        improved = False
        for i in range(3):
            for d in (-step, step):
                q = list(p); q[i] += d
                if i == 2 and not (math.radians(alpha) <= q[2] <= math.radians(90-alpha)):
                    continue
                e = excess(q[0], q[1], q[2], h)
                if e is not None and e > e0:
                    e0, p, improved = e, q, True
        if not improved:
            step /= 2
    return e0, (p[0], p[1], math.degrees(p[2])), h

if __name__ == "__main__":
    for alpha in (33, 36, 40, 44):
        for hf in (0.8, 1.0):
            print(alpha, hf, run(alpha, hf, 30000))
