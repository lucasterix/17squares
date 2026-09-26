"""Exact interval certificate (python-flint arb) for the strict Goebel lemma with margin:
  s = S_NUM/S_DEN (default 6689/2500 = V-2), eta = 1/100.  Every closed unit square Q(c,t) contained in [0,s]^2 contains
  one of P1=(1-eta,1-eta), P2=(s-1+eta,1-eta), P3=(1-eta,s-1+eta), P4=(s-1+eta,s-1+eta) in its INTERIOR.
Method: bisection over boxes (x,y,t) in [1/2,s-1/2]^2 x [0,pi/2] (t modulo pi/2 covers all orientations; a contained
square has its centre at distance >= h(t) >= 1/2 from every wall).  A box is closed if
  (A) every pose in it violates containment: x_hi < h_min or x_lo > s - h_min (same for y), h(t)=(cos t+sin t)/2,
      h_min over [t0,t1] = min(h(t0),h(t1)) (h concave on [0,pi/2]); or
  (B) for some point P and all poses: |u.(P-c)| < 1/2 and |w.(P-c)| < 1/2, u=(cos t,sin t), w=(-sin t,cos t),
      evaluated in arb ball arithmetic (rigorous enclosures).
Output: counts of closed leaves by type, unresolved boxes (min width reached).  Exit 0 iff no unresolved box.
Usage: goebel_cert.py [s_num s_den eta_num eta_den] [--perturbP4]
"""
import sys, time
from flint import arb, fmpq

args = [a for a in sys.argv[1:] if not a.startswith('--')]
S = fmpq(int(args[0]), int(args[1])) if len(args) >= 2 else fmpq(6689, 2500)
ETA = fmpq(int(args[2]), int(args[3])) if len(args) >= 4 else fmpq(1, 100)
PERT = '--perturbP4' in sys.argv
half = arb(1) / 2
s = arb(S)
eta = arb(ETA)
P = [(1 - eta, 1 - eta), (s - 1 + eta, 1 - eta), (1 - eta, s - 1 + eta), (s - 1 + eta, s - 1 + eta)]
if PERT:
    P[3] = (P[3][0] + arb(1) / 10, P[3][1])
PI2 = arb.pi() / 2
MINW = 1e-7


def ball(lo, hi):
    """arb ball containing [lo,hi] (lo,hi are arb exact-ish endpoints)."""
    return arb.union(lo, hi)


def h_of(t):
    return (t.cos() + t.sin()) / 2


def closed(box):
    x0, x1, y0, y1, t0, t1 = box
    hmin = arb.union(h_of(t0), h_of(t1))  # enclosure of both endpoint values; min is its lower part
    hlo = min(h_of(t0).lower(), h_of(t1).lower())
    hlo = arb(hlo)
    # (A) containment impossible for all poses
    if x1 < hlo or x0 > s - hlo or y1 < hlo or y0 > s - hlo:
        return 'A'
    X = ball(x0, x1); Y = ball(y0, y1); T = ball(t0, t1)
    c, sn = T.cos(), T.sin()
    for (px, py) in P:
        dx = px - X; dy = py - Y
        a = c * dx + sn * dy
        b = -sn * dx + c * dy
        if abs(a) < half and abs(b) < half:
            return 'B'
    return None


def main():
    t_start = time.process_time()
    root = (arb(half), s - half, arb(half), s - half, arb(0), PI2)
    stack = [root]
    counts = {'A': 0, 'B': 0}
    unresolved = 0
    nodes = 0
    while stack:
        box = stack.pop()
        nodes += 1
        r = closed(box)
        if r:
            counts[r] += 1
            continue
        x0, x1, y0, y1, t0, t1 = box
        wx = float((x1 - x0).mid()); wy = float((y1 - y0).mid()); wt = float((t1 - t0).mid()) * 0.7072
        if max(wx, wy, wt) < MINW:
            unresolved += 1
            if unresolved <= 3:
                print('UNRESOLVED', [float(v.mid()) for v in box])
            if unresolved > 1000:
                break
            continue
        if wx >= wy and wx >= wt:
            m = (x0 + x1) / 2; m = arb(m.mid())
            stack += [(x0, m, y0, y1, t0, t1), (m, x1, y0, y1, t0, t1)]
        elif wy >= wt:
            m = (y0 + y1) / 2; m = arb(m.mid())
            stack += [(x0, x1, y0, m, t0, t1), (x0, x1, m, y1, t0, t1)]
        else:
            m = (t0 + t1) / 2; m = arb(m.mid())
            stack += [(x0, x1, y0, y1, t0, m), (x0, x1, y0, y1, m, t1)]
    dt = time.process_time() - t_start
    print(dict(s=str(S), eta=str(ETA), perturbP4=PERT, nodes=nodes, closed_A=counts['A'], closed_B=counts['B'],
               unresolved=unresolved, cpu_s=round(dt, 1)))
    sys.exit(0 if unresolved == 0 else 1)


if __name__ == '__main__':
    main()
