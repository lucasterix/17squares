"""xaudit-family-F: probe (Fraction): is the single-frame BOX relaxation feasible for 14 A (side 1)
+ 3 T (side bmin=1/w(8deg) upper bound) at L0?  If yes, F1's exclusion cannot come from boxes alone
(consistent with FC4's limitation statement) and its extra ingredient (T chord > room) is load-bearing.
Construction: columns x = 1/2, 3/2, 5/2 each with 4 A's (y = 1/2 + r), column x = 7/2 with
A (y=1/2), T, T, T (y = 1 + b/2 + j b), A (y = 2 + 3b + 1/2)."""
from fractions import Fraction as Fr
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from my_kernel import w_enc
L0 = Fr(11689, 2500)
wlo, whi = w_enc(Fr(8), 'deg')
b = 1 / wlo  # upper bound of 1/w(8 deg): the LARGEST box side a tilt-8deg square could have
pts = []
for cx in (Fr(1,2), Fr(3,2), Fr(5,2)):
    for r in range(4): pts.append((cx, Fr(1,2) + r, Fr(1)))
cx = Fr(7,2)
pts.append((cx, Fr(1,2), Fr(1)))
for j in range(3): pts.append((cx, 1 + b/2 + j*b, b))
pts.append((cx, 1 + 3*b + Fr(1,2), Fr(1)))
assert len(pts) == 17
ok = True
for (x, y, s) in pts:
    if not (x - s/2 >= 0 and x + s/2 <= L0 and y - s/2 >= 0 and y + s/2 <= L0): ok = False
npairs = 0; good = 0
for i in range(17):
    for j in range(i+1, 17):
        (x1,y1,s1),(x2,y2,s2) = pts[i], pts[j]
        npairs += 1
        if abs(x1-x2) >= (s1+s2)/2 or abs(y1-y2) >= (s1+s2)/2: good += 1
print("14A+3T box relaxation at L0, b = 1/w(8deg) (upper bd) = %.6f: containment %s, pairs %d/%d disjoint; top of column 4 = %.6f <= L0 = %.6f"
      % (float(b), ok, good, npairs, float(2 + 3*b), float(L0)))
print("=> box relaxation FEASIBLE for 14A+3T" if ok and good == npairs else "=> not feasible")
