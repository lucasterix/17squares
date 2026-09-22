"""Exact rational certificates for the corollary thresholds (fractions only)."""
from fractions import Fraction as Fr
V=Fr(11689,2500); s=Fr(3937,4000); d=V-4*s; gam=V-4; D=s+d
def f(w): return w-gam*(w*w-1)
q2=Fr(141421356,100000000); assert q2*q2<2          # q2 < sqrt2
q2u=Fr(141421357,100000000); assert q2u*q2u>2       # q2u > sqrt2
# f decreasing in w on [1,sqrt2]: f'(w)=1-2 gam w <= 1-2gam < 0
assert 2*gam>1
# (A) both remaining widths w_j > W1 := 1041/1000, i.e. tilt > arcsin(W1/sqrt2)-pi/4 (about 2.41 deg):
W1=Fr(1041,1000)
# if w_1 <= W1 then f_1 >= f(W1); f_2 >= sqrt2-gam > q2-gam; so F > f(W1)+q2-gam, and
A_margin = f(W1)+q2-gam-D
print("A: f(W1)+q2-gam-D =",A_margin,float(A_margin),">0:",A_margin>0)
# (B) at least one width > W2 := 6311/5000 (tilt > about 18.17 deg): if both <= W2, F >= 2 f(W2) > D:
W2=Fr(6311,5000)
B_margin = 2*f(W2)-D
print("B: 2f(W2)-D =",B_margin,float(B_margin),">0:",B_margin>0)
# (C) improvement over cor:thirteen (W=121/100): 6311/5000 > 121/100
print("C: W2 > 121/100:", W2>Fr(121,100))
# angle conversions (floats, eye only)
import math
for W in (W1,W2):
    print("  width",W,"-> tilt deg (eye)",math.degrees(math.asin(float(W)/math.sqrt(2))-math.pi/4))
# sharpness (eye): exact thresholds
g=float(gam); Df=float(D); sq2=math.sqrt(2)
w1=(1+math.sqrt(1-4*g*(Df-sq2)))/(2*g); w2=(1+math.sqrt(1-4*g*(Df/2-g)))/(2*g)
print("  exact thresholds (eye): w*=",w1,"tilt",math.degrees(math.asin(w1/sq2)-math.pi/4),"; w**=",w2,"tilt",math.degrees(math.asin(w2/sq2)-math.pi/4))
