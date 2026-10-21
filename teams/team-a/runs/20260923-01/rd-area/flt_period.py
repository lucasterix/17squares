"""HEURISTIC float discovery only.  Band grids of general period sp in (V/5, 1]:
d' = V - 4 sp, h' = sp - d'.  mu'(t) = min_c |Q_t(c) cap G'_per| / h'^2."""
import math, sys
V = 11689/2500

def square(t_deg, cx, cy):
    t = math.radians(t_deg); c, q = math.cos(t), math.sin(t)
    return [(cx + c*u - q*v, cy + q*u + c*v) for (u, v) in ((0.5,0.5),(-0.5,0.5),(-0.5,-0.5),(0.5,-0.5))]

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

def band_area(t_deg, cx, cy, sp, wx=None):
    """wx: list of (lo, hi, weight) sub-intervals of the band (relative to band start), default [(0,h,1)]"""
    d = V - 4*sp; h = sp - d
    wx = wx or [(0.0, h, 1.0)]
    poly = square(t_deg, cx, cy)
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    tot = 0.0
    for k in range(math.floor(min(xs)/sp)-1, math.floor(max(xs)/sp)+1):
        for (a0, a1, wa) in wx:
            x0, x1 = k*sp + d + a0, k*sp + d + a1
            if x1 <= min(xs) or x0 >= max(xs): continue
            p1 = clip(clip(poly, 0, x0, True), 0, x1, False)
            if len(p1) < 3: continue
            for l in range(math.floor(min(ys)/sp)-1, math.floor(max(ys)/sp)+1):
                for (b0, b1, wb) in wx:
                    y0, y1 = l*sp + d + b0, l*sp + d + b1
                    if y1 <= min(ys) or y0 >= max(ys): continue
                    p2 = clip(clip(p1, 1, y0, True), 1, y1, False)
                    if len(p2) >= 3: tot += wa*wb*parea(p2)
    return tot

def mu_min(t, sp, wx=None, n=24):
    d = V - 4*sp; h = sp - d
    best = (9, None)
    for i in range(n):
        for j in range(n):
            c = (sp*i/n, sp*j/n)
            a = band_area(t, c[0], c[1], sp, wx)
            if a < best[0]: best = (a, c)
    a0, c = best; step = sp/n
    while step > 1e-6:
        imp = False
        for dx, dy in ((step,0),(-step,0),(0,step),(0,-step),(step,step),(-step,-step),(step,-step),(-step,step)):
            nc = (c[0]+dx, c[1]+dy); a = band_area(t, nc[0], nc[1], sp, wx)
            if a < a0: a0, c, imp = a, nc, True
        if not imp: step /= 2
    return a0/(h*h), c

if __name__ == "__main__":
    for sp in [0.94, 0.95, 0.96, 0.97, 3937/4000, 0.99, 1.0]:
        d = V-4*sp; h = sp-d
        row = []
        for t in [0.8952, 2, 3.5, 5, 6, 7, 7.5, 8, 8.28]:
            m, c = mu_min(t, sp)
            row.append(f"{m:.4f}")
        print(f"sp={sp:.5f} h={h:.4f}: " + " ".join(row))
