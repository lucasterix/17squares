"""DISCOVERY ONLY (floating point). Not a certificate.

Corner functional for the frame-waste argument.  Unit square Q with angle
theta (degrees, folded tilt = min(theta mod 90, 90 - theta mod 90)), inside the
quadrant x>=0, y>=0.  Regions: S_b = {y <= h}, R_l = {x <= h, y >= h}.
  A   = area(Q & S_b) + area(Q & R_l)
  l_b = length(Q & {y = h}),  l_l = length(Q & {x = h, y >= h})
  G   = A - (h/2)(l_b + l_l)
We search for max G over placements, for tilts with sin(tilt) >= h.
"""
import math, random, sys

def square(cx, cy, th):
    c, s = math.cos(th), math.sin(th)
    pts = []
    for (u, v) in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)):
        pts.append((cx + c*u - s*v, cy + s*u + c*v))
    return pts

def clip(poly, a, b, c):
    """keep a*x + b*y <= c"""
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i+1) % n]
        fp, fq = a*p[0]+b*p[1]-c, a*q[0]+b*q[1]-c
        if fp <= 0:
            out.append(p)
        if (fp < 0 < fq) or (fq < 0 < fp):
            t = fp/(fp-fq)
            out.append((p[0]+t*(q[0]-p[0]), p[1]+t*(q[1]-p[1])))
    return out

def area(poly):
    s = 0.0
    for i in range(len(poly)):
        x1, y1 = poly[i]; x2, y2 = poly[(i+1) % len(poly)]
        s += x1*y2 - x2*y1
    return abs(s)/2

def chord_h(poly, y0):
    xs = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i+1) % n]
        if (p[1]-y0)*(q[1]-y0) <= 0 and p[1] != q[1]:
            t = (y0-p[1])/(q[1]-p[1]); xs.append(p[0]+t*(q[0]-p[0]))
    return (min(xs), max(xs)) if xs else None

def G(cx, cy, th, h):
    Q = square(cx, cy, th)
    if min(p[0] for p in Q) < 0 or min(p[1] for p in Q) < 0:
        return None
    A = area(clip(Q, 0, 1, h))
    A += area(clip(clip(Q, 1, 0, h), 0, -1, -h))
    lb = chord_h(Q, h); lb = lb[1]-lb[0] if lb else 0.0
    # vertical chord at x = h restricted to y >= h
    Qs = [(p[1], p[0]) for p in Q]
    cv = chord_h(Qs, h)
    ll = max(0.0, cv[1]-max(cv[0], h)) if cv else 0.0
    return A - h/2*(lb+ll)

def search(alpha_deg, h, trials=200000, seed=1):
    rnd = random.Random(seed)
    best = (-1e9, None)
    for _ in range(trials):
        tilt = math.radians(rnd.uniform(alpha_deg, 90-alpha_deg))
        c, s = abs(math.cos(tilt)), abs(math.sin(tilt))
        w = c + s
        cx = w/2 + rnd.uniform(0, 2.0)**2/2
        cy = w/2 + rnd.uniform(0, 2.0)**2/2
        g = G(cx, cy, tilt, h)
        if g is not None and g > best[0]:
            best = (g, (cx, cy, math.degrees(tilt)))
    return best

if __name__ == "__main__":
    for alpha in (36.0, 38.0, 40.0, 45.0):
        h = math.sin(math.radians(alpha))
        print(alpha, round(h, 4), search(alpha, h, 100000))
