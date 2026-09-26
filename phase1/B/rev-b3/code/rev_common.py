"""rev-b3 (adversarial referee): own re-derivation of the relaxed pocket, independent of b3's model.py/check_tree.py.
Derivations (from pocket_theorem.tex Def. type, re-derived by hand in the referee notes):
  u=(c,s), v=(-s,c), c=cos th, s=sin th; tight chain u3=u.(1,2)+1/2, u8=u3+1, u0=u3+2, L=f(th).
  P3 = v.(L-2,1)+3/2 ; P8 = v.(L-1,2)+3/2 ; P0 = 1 + min p5,  p5 >= -s(L-(c+s)/2)+c(2+(c+s)/2).
  Yq : point of the line v.z=P3+1/2 at x=1 has y*=(P3+1/2+s)/c ; Yq=y*+1   (face-point version)
  Xr : point of the line v.z=P0+1/2 at y=L-1 has x*=(c(L-1)-P0-1/2)/s ; Xr=x*-1
"""
import mpmath as mp
from fractions import Fraction as Fr

PT = [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]  # descending, E1 t-polynomial

def hor(coef, x):
    r = 0
    for a in coef:
        r = r*x + a
    return r

def t0_isolating(eps=Fr(1, 10**30)):
    """rigorous rational isolating interval for t0 (sign change of PT with exact rationals)."""
    mp.mp.dps = 60
    t = mp.findroot(lambda x: hor(PT, x), mp.mpf('0.46838145952353194'))
    tq = Fr(int(t*10**40), 10**40)
    a, b = tq - eps, tq + eps
    fa, fb = hor(PT, a), hor(PT, b)
    assert fa*fb < 0, "no sign change"
    return a, b

def U_of_t(T):
    return (T + 1)*(T + 5)/(1 + 2*T - T*T)
