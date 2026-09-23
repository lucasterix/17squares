"""HEURISTIC float discovery only (never evidence).  rd-area worker.
Band-grid area of a unit square of tilt t (deg) centred at (cx,cy):
area(Q cap G_per), G_per = union_{k,l} (ks+d,(k+1)s) x (ls+d,(l+1)s).
"""
import math
V = 11689/2500; s = 3937/4000; d = V-4*s; h = s-d; H2 = h*h

def square(t_deg, cx, cy):
    t = math.radians(t_deg); c, q = math.cos(t), math.sin(t)
    pts = []
    for (u, v) in ((0.5,0.5),(-0.5,0.5),(-0.5,-0.5),(0.5,-0.5)):
        pts.append((cx + c*u - q*v, cy + q*u + c*v))
    return pts

def clip(poly, axis, val, ge):
    out = []; n = len(poly)
    for i in range(n):
        P = poly[i]; Q = poly[(i+1) % n]
        pin = (P[axis] >= val) if ge else (P[axis] <= val)
        qin = (Q[axis] >= val) if ge else (Q[axis] <= val)
        if pin: out.append(P)
        if pin != qin:
            tt = (val - P[axis]) / (Q[axis] - P[axis])
            out.append((P[0] + tt*(Q[0]-P[0]), P[1] + tt*(Q[1]-P[1])))
    return out

def parea(poly):
    a = 0.0
    for i in range(len(poly)):
        x1, y1 = poly[i]; x2, y2 = poly[(i+1) % len(poly)]
        a += x1*y2 - x2*y1
    return abs(a)/2

def band_area(t_deg, cx, cy, bands=None):
    poly = square(t_deg, cx, cy)
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    tot = 0.0
    for k in range(math.floor(min(xs)/s)-1, math.floor(max(xs)/s)+1):
        x0, x1 = k*s + d, (k+1)*s
        if x1 <= min(xs) or x0 >= max(xs): continue
        p1 = clip(clip(poly, 0, x0, True), 0, x1, False)
        if len(p1) < 3: continue
        for l in range(math.floor(min(ys)/s)-1, math.floor(max(ys)/s)+1):
            y0, y1 = l*s + d, (l+1)*s
            if y1 <= min(ys) or y0 >= max(ys): continue
            p2 = clip(clip(p1, 1, y0, True), 1, y1, False)
            if len(p2) >= 3: tot += parea(p2)
    return tot

def mu_scan(t_deg, n=60, xr=None, yr=None):
    """min over a grid of centres; xr, yr = (lo,hi) ranges (default one period)."""
    xr = xr or (0.0, s); yr = yr or (0.0, s)
    best = (9, None)
    for i in range(n+1):
        cx = xr[0] + (xr[1]-xr[0])*i/n
        for j in range(n+1):
            cy = yr[0] + (yr[1]-yr[0])*j/n
            a = band_area(t_deg, cx, cy)
            if a < best[0]: best = (a, (cx, cy))
    return best

def refine(t_deg, c0, step=0.01, iters=60, xr=None):
    a0 = band_area(t_deg, *c0); c = list(c0)
    while step > 1e-7:
        improved = False
        for dx, dy in ((step,0),(-step,0),(0,step),(0,-step),(step,step),(-step,-step),(step,-step),(-step,step)):
            nc = (c[0]+dx, c[1]+dy)
            if xr and not (xr[0] <= nc[0] <= xr[1]): continue
            a = band_area(t_deg, *nc)
            if a < a0: a0, c, improved = a, list(nc), True
        if not improved: step /= 2
    return a0, tuple(c)

if __name__ == "__main__":
    import sys
    for t in [5, 5.5, 6, 6.5, 7, 7.25, 7.45, 7.5, 7.75, 8, 8.17, 8.25, 8.28, 8.5]:
        a, c = mu_scan(t, 40)
        a, c = refine(t, c)
        # also the reflected sign
        a2, c2 = mu_scan(-t, 40); a2, c2 = refine(-t, c2)
        print(f"t={t:6.3f} mu={a/H2:.5f} at ({c[0]:.4f},{c[1]:.4f})   mu(-t)={a2/H2:.5f}")
