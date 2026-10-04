"""DISCOVERY ONLY (floating point).  Random test of the per-square frame
inequalities of FRAME_THEOREM.tex with generic polygon clipping (independent
of the closed forms):

  for every square Q with sin(fold tilt) >= h inside [0,L]^2 and every
  region R of the frame decomposition (both corner assignments),
      area(Q & R) <= (h/2) * length(Q & line(R))
  unless Q contains a corner point (h,h),(L-h,h),(h,L-h),(L-h,L-h) in its
  interior; for the corner square with the orientation-chosen assignment the
  total excess is <= gbound(h).
"""
import math, random
from discover_corner import square, clip, area

L = 4.6756
h = 49/80

def seg_len(Q, p0, p1):
    """length of Q & segment p0p1 (Q convex polygon, counterclockwise)."""
    t0, t1 = 0.0, 1.0
    dx, dy = p1[0]-p0[0], p1[1]-p0[1]
    n = len(Q)
    # orientation
    sgn = 1 if sum(Q[i][0]*Q[(i+1)%n][1]-Q[(i+1)%n][0]*Q[i][1] for i in range(n)) > 0 else -1
    for i in range(n):
        a, b = Q[i], Q[(i+1) % n]
        ex, ey = b[0]-a[0], b[1]-a[1]
        # inside: sgn*cross(e, p-a) >= 0
        f0 = sgn*(ex*(p0[1]-a[1]) - ey*(p0[0]-a[0]))
        fd = sgn*(ex*dy - ey*dx)
        if abs(fd) < 1e-15:
            if f0 < 0:
                return 0.0
            continue
        t = -f0/fd
        if fd > 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
    return max(0.0, t1-t0) * math.hypot(dx, dy)

def rect_area(Q, x0, x1, y0, y1):
    P = clip(clip(clip(clip(Q, 1, 0, x1), -1, 0, -x0), 0, 1, y1), 0, -1, -y0)
    return area(P) if len(P) >= 3 else 0.0

def regions(assign):
    """assign[k] in {'h','v'} for corners BL, BR, TL, TR: corner square goes
    to the horizontal ('h') or vertical ('v') strip.  Returns list of
    (rect, line segment)."""
    BL, BR, TL, TR = assign
    xb0 = 0 if BL == 'h' else h; xb1 = L if BR == 'h' else L-h
    xt0 = 0 if TL == 'h' else h; xt1 = L if TR == 'h' else L-h
    yl0 = 0 if BL == 'v' else h; yl1 = L if TL == 'v' else L-h
    yr0 = 0 if BR == 'v' else h; yr1 = L if TR == 'v' else L-h
    return [((xb0, xb1, 0, h), ((xb0, h), (xb1, h))),
            ((xt0, xt1, L-h, L), ((xt0, L-h), (xt1, L-h))),
            ((0, h, yl0, yl1), ((h, yl0), (h, yl1))),
            ((L-h, L, yr0, yr1), ((L-h, yr0), (L-h, yr1)))]

def gbound(h):
    return h/2*(1-h*math.sqrt(2))*(math.sqrt(2)-math.sqrt(1-h*h))

def inside(Q, p):
    n = len(Q)
    s = [ (Q[(i+1)%n][0]-Q[i][0])*(p[1]-Q[i][1]) - (Q[(i+1)%n][1]-Q[i][1])*(p[0]-Q[i][0]) for i in range(n)]
    return all(v > 1e-12 for v in s) or all(v < -1e-12 for v in s)

def choose(Q, th):
    """orientation rule: corner square with angle (mod 90) in [45,90) -> 'h'."""
    return 'h' if (math.degrees(th) % 90) >= 45 else 'v'

def main(trials=200000, seed=5):
    rnd = random.Random(seed)
    amin = math.asin(h)
    worst_plain, worst_corner = -1e9, -1e9
    corners = [(h, h), (L-h, h), (h, L-h), (L-h, L-h)]
    for _ in range(trials):
        a = rnd.uniform(amin, math.pi/4)
        th = a if rnd.random() < 0.5 else math.pi/2 - a
        th += (math.pi/2) * rnd.randrange(4)
        w = math.cos(a) + math.sin(a)
        # bias toward walls/corners
        def coord():
            r = rnd.random()
            if r < 0.4: return w/2 + rnd.random()**2 * 0.8
            if r < 0.8: return L - w/2 - rnd.random()**2 * 0.8
            return rnd.uniform(w/2, L-w/2)
        cx, cy = coord(), coord()
        Q = square(cx, cy, th)
        # make counterclockwise
        which = [k for k, p in enumerate(corners) if inside(Q, p)]
        assign = ['h', 'h', 'h', 'h']
        for k in which:
            # reflect the rule per corner: BL,TR use angle; BR,TL mirrored
            c = choose(Q, th)
            if k in (1, 2):
                c = 'v' if c == 'h' else 'h'
            assign[k] = c
        exc = 0.0
        for rect, (p0, p1) in regions(assign):
            A = rect_area(Q, *rect)
            ln = seg_len(Q, p0, p1)
            exc += A - h/2*ln
        if which:
            worst_corner = max(worst_corner, exc)
        else:
            worst_plain = max(worst_plain, exc)
    print("h =", h, "gbound =", gbound(h))
    print("max excess, squares containing no corner point:", worst_plain)
    print("max excess, corner squares (rule-chosen assignment):", worst_corner)

if __name__ == "__main__":
    main()
