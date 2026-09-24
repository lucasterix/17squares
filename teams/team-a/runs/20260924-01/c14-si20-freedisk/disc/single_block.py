"""DISCOVERY (floats): single-object blocking.  For P in the fundamental domain F' and T tilts (t1, t2),
g_Q(P) = max over the allowed centre box of Q of dist(P, Q) (convex in the centre -> max at a box corner).
A boxes: W+ boxes (fd_core.centre_box), squares axis-parallel and tilted +-1/64 (worst of the three).
T boxes: typing box only (B1 + B2/B3 of C14X).  Report max over P of min over Q of g_Q(P)."""
import math, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cert"))
import fd_core as C
V = float(C.V); S = float(C.S); D = float(C.D); GAM = float(C.GAM); EL = float(C.EL); ER = float(C.ER)
box, _ = C.centre_box()
fbox = {k: (float(a), float(b)) for k, (a, b) in box.items()}

def sqd(px, py, cx, cy, th):
    c, s = math.cos(th), math.sin(th); dx, dy = px - cx, py - cy
    u = c*dx + s*dy; v = -s*dx + c*dy
    return math.hypot(max(abs(u) - .5, 0), max(abs(v) - .5, 0))

def g_box(px, py, xb, yb, ths):
    return min(max(sqd(px, py, cx, cy, th) for cx in xb for cy in yb) for th in ths)  # adversary picks the
    # worst tilt for us?  No: for a FIXED unknown tilt the square blocks iff max over positions < rho for that
    # tilt; the square's tilt is unknown, so we need blocking for every tilt: take max over tilts.

def g_box_all(px, py, xb, yb, ths):
    return max(max(sqd(px, py, cx, cy, th) for cx in xb for cy in yb) for th in ths)

def tbox(t, which):
    w = math.cos(t) + math.sin(t); f = w - GAM*(w*w - 1)
    if which == 1:
        lo, hi = max(w/2, EL + f/2), min(V - w/2, 2*S + D - f/2)
    else:
        lo, hi = max(w/2, 2*S + f/2), min(V - w/2, ER - f/2)
    return (lo, hi)

def landscape(t1, t2, step=0.01):
    L = 0.992125 + 0.3686
    best = (-1, None, None)
    x = L
    zb1 = tbox(abs(t1), 1); zb2 = tbox(abs(t2), 2)
    while x <= V/2 + 1e-9:
        y = x
        while x + y <= V + 1e-9:
            gs = []
            for c in C.CELLS:
                k = C.key(*c)
                gs.append((g_box_all(x, y, fbox["X"+k], fbox["Y"+k], (0, 1/64, -1/64)), "A"+k))
            gs.append((g_box_all(x, y, zb1, zb1, (t1,)), "T1"))
            gs.append((g_box_all(x, y, zb2, zb2, (t2,)), "T2"))
            m = min(gs)
            if m[0] > best[0]:
                best = (m[0], (round(x, 3), round(y, 3)), m[1])
            y += step
        x += step
    return best

if __name__ == "__main__":
    for spec in sys.argv[1:]:
        a, b = (math.radians(float(v)) for v in spec.split(","))
        print(spec, "max_P min_Q g_Q = %.4f at %s (blocker %s)" % landscape(a, b), flush=True)
