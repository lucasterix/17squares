"""geo.py -- FLOAT discovery helpers (never evidence). Squares: centre (x,y), angle th (radians).
Constants of the C14 setting."""
import math
V = 11689/2500; s = 3937/4000; d = V - 4*s; gam = V - 4; iota = (1-s)/2
EPS = 1/64

def verts(x, y, th, side=1.0):
    c, sn = math.cos(th), math.sin(th); h = side/2
    return [(x + c*a - sn*b, y + sn*a + c*b) for a, b in ((h, h), (-h, h), (-h, -h), (h, -h))]

def normals(th):
    c, sn = math.cos(th), math.sin(th)
    return [(c, sn), (-sn, c)]

def proj(P, n):
    vals = [p[0]*n[0] + p[1]*n[1] for p in P]
    return min(vals), max(vals)

def pen(P, thP, Q, thQ):
    """SAT penetration depth (>0 overlap, <=0 separated: -gap along best axis)."""
    best = None
    for n in normals(thP) + normals(thQ):
        a0, a1 = proj(P, n); b0, b1 = proj(Q, n)
        ov = min(a1, b1) - max(a0, b0)
        if best is None or ov < best[0]:
            best = (ov, n)
    return best

def tilt(th):
    t = abs(th) % (math.pi/2)
    return min(t, math.pi/2 - t)

def w_of(t):
    return math.cos(t) + math.sin(t)

def f_of(t):
    w = w_of(t); return w - gam*(w*w - 1)

def bands():
    C = [(k*s + d, (k+1)*s) for k in range(4)]
    G = [(k*s, k*s + d) for k in range(5)]
    return C, G
