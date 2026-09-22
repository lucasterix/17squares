# Negative control from RESEARCH_LEMMAS: L=467/100, s=1, two pi/4 squares.
# pi/4 is irrational in our rational SAT, so do it by exact L1 test:
# a unit square of tilt 45 deg centred at p is {P: |Px-px|+|Py-py| <= 1/sqrt2}
# point in interior  <=>  (|dx|+|dy|)^2 < 1/2  <=> 2(|dx|+|dy|)^2 < 1
from fractions import Fraction as F
L=F(467,100); s=F(1); gL=L-4*s; I=(gL,s)
print("L,s,g,I:",L,s,gL,I)
def inside(p,pt):
    dx=abs(pt[0]-p[0]); dy=abs(pt[1]-p[1]); t=dx+dy
    return 2*t*t < 1          # strict interior
P1=(F(69,50),F(69,50)); P2=(F(229,100),F(229,100))
# interior-disjointness: projection of centre difference on (1,1)/sqrt2 >= 1
d=P2[0]-P1[0]; print("d =",d,"  2*(2d)^2/4 =", 2*d*d, "need >=1:", 2*d*d>=1)
a=F(17,25); b=F(99,100)
print("a,b in I:", gL<a<s, gL<b<s)
hits=[]
for k in range(4):
    for l in range(4):
        pt=(a+k*s,b+l*s)
        for j,P in ((1,P1),(2,P2)):
            if inside(P,pt): hits.append((j,k,l))
print("hits at (a,b)=(17/25,99/100):",hits)
