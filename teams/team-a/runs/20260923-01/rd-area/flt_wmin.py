"""HEURISTIC float discovery only.  Weighted band area with a piecewise-constant weight on an
n x n grid of the band cell (d,s)^2 (periodic with period s); weight normalised so the cell
integral is 1.  m_W(t) = min over centres of integral of W over Q_t(c)."""
import math, sys, json
from flt_area import square, clip, parea
V = 11689/2500; s = 3937/4000; d = V - 4*s; h = s - d

def wint(t_deg, cx, cy, Wg):
    n = len(Wg); poly = square(t_deg, cx, cy)
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    tot = 0.0
    for k in range(math.floor(min(xs)/s)-1, math.floor(max(xs)/s)+1):
        bx = k*s + d
        if bx + h <= min(xs) or bx >= max(xs): continue
        for i in range(n):
            x0, x1 = bx + h*i/n, bx + h*(i+1)/n
            if x1 <= min(xs) or x0 >= max(xs): continue
            p1 = clip(clip(poly, 0, x0, True), 0, x1, False)
            if len(p1) < 3: continue
            for l in range(math.floor(min(ys)/s)-1, math.floor(max(ys)/s)+1):
                by = l*s + d
                if by + h <= min(ys) or by >= max(ys): continue
                for j in range(n):
                    if Wg[i][j] == 0: continue
                    y0, y1 = by + h*j/n, by + h*(j+1)/n
                    if y1 <= min(ys) or y0 >= max(ys): continue
                    p2 = clip(clip(p1, 1, y0, True), 1, y1, False)
                    if len(p2) >= 3: tot += Wg[i][j]*parea(p2)
    return tot

def normalise(Wg):
    n = len(Wg); tot = sum(map(sum, Wg)) * (h/n)**2
    return [[x/tot for x in row] for row in Wg]

def wmin(t, Wg, n=40, keep=6):
    vals = []
    for sg in (1, -1):
        for i in range(n):
            for j in range(n):
                c = (s*i/n, s*j/n); vals.append((wint(sg*t, c[0], c[1], Wg), sg, c))
    vals.sort()
    best = (9, None)
    for a0, sg, c in vals[:keep]:
        step = s/n
        while step > 1e-5:
            imp = False
            for dx, dy in ((step,0),(-step,0),(0,step),(0,-step),(step,step),(-step,-step),(step,-step),(-step,step)):
                nc = (c[0]+dx, c[1]+dy); a = wint(sg*t, nc[0], nc[1], Wg)
                if a < a0: a0, c, imp = a, nc, True
            if not imp: step /= 2
        if a0 < best[0]: best = (a0, (sg, c))
    return best
