"""FLOAT DISCOVERY ONLY (not evidence).  Worker large-band-adv.

1. Continuous maximisation of the corner excess E(phi,u,t) of Lemma 6 (H assignment,
   phi in [45 deg, 90 deg - arcsin h]) by independent float polygon clipping over a fine
   grid, restricted to admissible placements (P_BL interior, square in x,y >= 0).
2. Profile of G(A)(c) = (c-h)/(2c) (h(c+s) - sc) on [h, 1/sqrt2] (is the sup at 45 deg?).
3. Maximal excess with the WRONG assignment (to show the orientation rule matters).
Replay: python teams/team-b/runs/20260922-01/large-band-adv/discovery_corner_float.py
"""
import math

h = 49 / 80


def clip(poly, a, b, c):
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        fp = a * p[0] + b * p[1] - c
        fq = a * q[0] + b * q[1] - c
        if fp <= 0:
            out.append(p)
        if fp * fq < 0:
            t = fp / (fp - fq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def area(p):
    if len(p) < 3:
        return 0.0
    return abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1]
                   for i in range(len(p)))) / 2


def rect(p, x0, x1, y0, y1):
    return clip(clip(clip(clip(p, -1, 0, -x0), 1, 0, x1), 0, -1, -y0), 0, 1, y1)


def chord(p, axis, val, lo, hi):
    o = 1 - axis
    pts = []
    for i in range(len(p)):
        A, B = p[i], p[(i + 1) % len(p)]
        da, db = A[axis] - val, B[axis] - val
        if da == 0:
            pts.append(A[o])
        if da * db < 0:
            t = da / (da - db)
            pts.append(A[o] + t * (B[o] - A[o]))
    if not pts:
        return 0.0
    a, b = max(min(pts), lo), min(max(pts), hi)
    return max(0.0, b - a)


def inside(p, P):
    for i in range(len(p)):
        A, B = p[i], p[(i + 1) % len(p)]
        if (B[0] - A[0]) * (P[1] - A[1]) - (B[1] - A[1]) * (P[0] - A[0]) <= 0:
            return False
    return True


def E(phi, u, t, assign="H"):
    c, s = math.cos(phi), math.sin(phi)
    yB, xL = h - u, h - t
    xB = xL + s
    Q = [(xB, yB), (xB + c, yB + s), (xB + c - s, yB + s + c), (xB - s, yB + c)]
    if min(q[0] for q in Q) < -1e-12 or min(q[1] for q in Q) < -1e-12 or not inside(Q, (h, h)):
        return None
    if assign == "H":
        A = area(rect(Q, 0, 9, 0, h)) + area(rect(Q, 0, h, h, 9))
        l = chord(Q, 1, h, 0, 9) + chord(Q, 0, h, h, 9)
    else:
        A = area(rect(Q, h, 9, 0, h)) + area(rect(Q, 0, h, 0, 9))
        l = chord(Q, 1, h, h, 9) + chord(Q, 0, h, 0, 9)
    return A - h / 2 * l


gamma = h / 2 * (1 - h * math.sqrt(2)) * (math.sqrt(2) - math.sqrt(1 - h * h))
lo = math.pi / 4
hi = math.pi / 2 - math.asin(h)
best = (-1, None)
bestw = (-1, None)
N = 60
for i in range(N + 1):
    phi = lo + (hi - lo) * i / N
    for j in range(1, N + 1):
        u = h * j / N
        for k in range(1, N + 1):
            t = h * k / N
            e = E(phi, u, t)
            if e is not None and e > best[0]:
                best = (e, (math.degrees(phi), u / h, t / h))
            w = E(phi, u, t, "V")
            if w is not None and w > bestw[0]:
                bestw = (w, (math.degrees(phi), u / h, t / h))
print("gamma(49/80)                = %.6f" % gamma)
print("max E (rule, H, phi>=45)    = %.6f at phi=%.2f deg, u/h=%.3f, t/h=%.3f" % (best[0], *best[1]))
print("max E (wrong, V, phi>=45)   = %.6f at phi=%.2f deg, u/h=%.3f, t/h=%.3f" % (bestw[0], *bestw[1]))
prev = None
mono = True
for i in range(2001):
    c = h + (1 / math.sqrt(2) - h) * i / 2000
    s = math.sqrt(1 - c * c)
    g = (c - h) / (2 * c) * (h * (c + s) - s * c)
    if prev is not None and g < prev - 1e-15:
        mono = False
    prev = g
print("G(A)(c) increasing on [h, 1/sqrt2]: %s ; G(A)(1/sqrt2) = %.6f" % (mono, prev))
print("sharper corner constant gamma* = (1-h sqrt2)(h sqrt2 - 1/2)/2 = %.6f (vs gamma %.6f)"
      % ((1 - h * math.sqrt(2)) * (h * math.sqrt(2) - 0.5) / 2, gamma))
