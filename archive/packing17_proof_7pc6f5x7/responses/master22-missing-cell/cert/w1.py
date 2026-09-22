from mc import *
from fractions import Fraction as F

# WITNESS: 3-4-5 square, edge dir (C,S)=(3/5,4/5) -> tilt t with cos t=4/5,sin t=3/5, w=7/5
C,S = F(3,5),F(4,5)
c1 = s + g/2          # centre of x-gap G_1 (= centre of y-gap G_1)
c2 = 2*s + g/2
Q1 = (c1,c1,C,S)
Q2 = (c2,c2,C,S)
print("centres:", c1, c2, float(c1), float(c2))
print("Q1 verts:", verts(Q1))
print("Q2 verts:", verts(Q2))
print("in container:", in_container(Q1), in_container(Q2))
print("interiors disjoint:", sat_disjoint_sq(Q1,Q2))
# separation value on axis (C,S)
d=(c2-c1, c2-c1); print("sep on n1:", C*d[0]+S*d[1], float(C*d[0]+S*d[1]))
print("grid hits Q1:", grid_hits(Q1))
print("grid hits Q2:", grid_hits(Q2))
