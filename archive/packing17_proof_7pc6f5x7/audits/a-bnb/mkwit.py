#!/usr/bin/env python
"""AUDIT: independent adversarial witnesses for the bnb-scope engine.

Every witness is built from EXACTLY f64-representable coordinates, verified
exactly (fractions.Fraction + exact polygon-intersection area oracle), and
written in the engine's variable order.  If the engine ever prunes a box
containing one of these, or narrows a box away from one, it is unsound.

The sharp ones (not present in the target's own test set):
  A6  n=5  at L = the FIRST f64 above the exact s_5 = 2 + 1/w(t0)  with the
          centre square at t0 = f64(sqrt2-1), i.e. the true s_5 optimum with no
          1e-9 slack on L and no 1e-7 back-off on the angle;
  A7  n=2  both squares at t0 = f64(sqrt2-1) (w = sqrt2, the maximum of w, where
          the containment narrowing is tightest) with a tight u-axis contact;
  A8  n=9  L=4 3x3 grid, every contact and every wall tight (they never tested 9);
  A10 mixed-angle pair whose separation holds on EXACTLY ONE of the 8 branches
          (this drives the nalive==1 half-plane propagation, the code path where
          a disjunction-as-conjunction slip would live);
  A11 the same pair but with the tight branch owned by the TILTED square.
"""
from fractions import Fraction as F
import math, os, sys, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exactcheck import sep_criterion, overlap_area, contained, verts

def nxup(x):
    """next f64 above x"""
    if x == 0.0: return struct.unpack('<d', struct.pack('<Q', 1))[0]
    b = struct.unpack('<Q', struct.pack('<d', x))[0]
    return struct.unpack('<d', struct.pack('<Q', b+1 if x > 0 else b-1))[0]

def w_of(t):
    return (1 + 2*t - t*t)/(1 + t*t)

def check(name, sqs, L, expect=True):
    """exact admissibility at container side L (Fraction)."""
    ok, why = True, "ok"
    for k, s in enumerate(sqs):
        if not contained(s, L): ok, why = False, "containment %d" % k; break
    if ok:
        for i in range(len(sqs)):
            for j in range(i+1, len(sqs)):
                if overlap_area(sqs[i], sqs[j]) > 0:
                    ok, why = False, "overlap %d %d" % (i, j); break
                # cross-check: the 8-inequality criterion must agree
                if not sep_criterion(sqs[i], sqs[j]):
                    ok, why = False, "criterion disagrees with area oracle %d %d" % (i, j); break
            if not ok: break
    tag = "ADMISSIBLE" if ok else "NOT-ADMISSIBLE(%s)" % why
    print("%-8s n=%2d L=%.17g  %s" % (name, len(sqs), float(L), tag))
    return ok

def write(name, sqs, L):
    with open(name + ".wit", "w") as f:
        f.write(" ".join(repr(float(s[0])) for s in sqs) + "\n")
        f.write(" ".join(repr(float(s[1])) for s in sqs) + "\n")
        f.write(" ".join(repr(float(s[2])) for s in sqs) + "\n")
    with open(name + ".L", "w") as f:
        f.write(repr(float(L)))

def ff(x):
    return F(float(x))

cases = []

# ---- A1 n=2 L=2 touching axis-parallel
cases.append(("A1", [(F(1,2),F(1,2),F(0)), (F(3,2),F(1,2),F(0))], F(2)))
# ---- A2 n=4 L=2 grid, every contact and wall tight
cases.append(("A2", [(F(1,2),F(1,2),F(0)),(F(3,2),F(1,2),F(0)),
                     (F(1,2),F(3,2),F(0)),(F(3,2),F(3,2),F(0))], F(2)))
# ---- A8 n=9 L=3 grid, every contact and wall tight
g9 = [(F(2*i+1,2), F(2*j+1,2), F(0)) for i in range(3) for j in range(3)]
cases.append(("A8", g9, F(3)))
# ---- A3 n=16 L=4 grid
g16 = [(F(2*i+1,2), F(2*j+1,2), F(0)) for i in range(4) for j in range(4)]
cases.append(("A3", g16, F(4)))
# ---- A4 n=17 L=5
cases.append(("A4", g16 + [(F(9,2),F(1,2),F(0))], F(5)))

# ---- A6 the exact s_5 optimum, L = first f64 above the exact threshold
t0 = ff(math.sqrt(2) - 1)
w0 = w_of(t0)
Lmin = 2 + 1/w0                      # exact rational threshold
L5 = nxup(float(Lmin))
assert F(L5) > Lmin, "f64 L is not above the exact threshold"
L5f = F(L5)
h = F(1,2)
a6 = [(h,h,F(0)), (L5f-h,h,F(0)), (h,L5f-h,F(0)), (L5f-h,L5f-h,F(0)),
      (F(float(L5/2)), F(float(L5/2)), t0)]
cases.append(("A6", a6, L5f))

# ---- A7 two squares at t0 (w = sqrt2, the max of w), tight u-axis contact,
#         container tight in y at both ends.
c0 = (1 - t0*t0)/(1 + t0*t0)          # cos theta, exact rational
d7 = F(nxup(float(1/c0)))             # dx just above 1/cos theta -> u-contact tight
Ly = F(nxup(float(w0)))               # container side (y) just above w
L7 = F(nxup(float(w0/2 + d7 + w0/2)))
y7 = F(nxup(float(w0/2)))
x7 = F(nxup(float(w0/2)))
a7 = [(x7, y7, t0), (F(float(x7+d7)), y7, t0)]
L7 = F(max(float(L7), nxup(float(x7 + d7 + w0/2)), nxup(float(y7 + w0/2))))
cases.append(("A7", a7, L7))

# ---- A10 mixed-angle pair, separation on EXACTLY ONE branch (owner = axis square)
t1 = F(3,8)
w1 = w_of(t1)
dx10 = F(nxup(float((1 + w1)/2)))
a10 = [(F(2), F(2), F(0)), (F(2)+dx10, F(2), t1)]
cases.append(("A10", a10, F(5)))

# ---- A11 same, tight branch owned by the TILTED square (normal u_theta)
#      need u_theta . (a0 - a1) >= (1+w)/2 with a1 = a0 + s*u_theta
c1 = (1 - t1*t1)/(1 + t1*t1); s1 = 2*t1/(1 + t1*t1)
# place along the x axis but measure along u_theta: dx*c1 >= (1+w1)/2
dx11 = F(nxup(float((1 + w1)/(2*c1))))
a11 = [(F(2), F(2), t1), (F(2)+dx11, F(2), F(0))]
cases.append(("A11", a11, F(6)))

# ---- A12 n=17 at L = 4.68 : 4x4 grid of pitch 1.17 (>1) + one extra in the strip
#      trivially feasible, just below the 4x4+1 regime, exercises 17 squares at
#      a side close to U.
p = F(117,100)
g = [(p*(2*i+1)/2, p*(2*j+1)/2, F(0)) for i in range(4) for j in range(4)]
# g occupies [0, 4.68]^2 ; no room for a 17th -> use L = 5.69 strip instead
cases.append(("A12", g, F(468,100)))

ok_all = True
for name, sqs, L in cases:
    if check(name, sqs, L):
        write(name, sqs, L)
    else:
        ok_all = False
print("ALL-ADMISSIBLE:", ok_all)
