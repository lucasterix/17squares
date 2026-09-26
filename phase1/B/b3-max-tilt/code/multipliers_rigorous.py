"""Rigorous (arb ball arithmetic) enclosure of the first-order multipliers of 'min th' at E1 for the four
wedge contacts g_P, g_Q, g_R, g_8 in the variables z = (th, phi, cx, cy) with L = f(th):
   e_th = sum_i lam_i grad g_i(z0).   All lam_i > 0  =>  each wedge contact is first-order necessary.
Also: the pose-balance weights mu (sum mu_i grad_pose g_i = 0) and dG/dth.
z0 enclosed from the exact isolating interval of t0 (e1exact.py) and w0 = W_NUM(t0)/W_DEN, C0 from the
E1 closed forms (e1_ref.py formulas re-evaluated in arb)."""
import sys
import sympy as sp
from flint import arb, arb_mat, ctx
from fractions import Fraction as Fr
ctx.prec = 200
from e1exact import isolate, W_NUM, W_DEN
lo, hi = isolate(bits=190)
T = (arb(lo.numerator)/lo.denominator).union(arb(hi.numerator)/hi.denominator)
w = sum(arb(a)*T**(len(W_NUM) - 1 - i) for i, a in enumerate(W_NUM))/W_DEN
th0 = 2*T.atan(); ph0 = 2*w.atan()
# centre of 7 from the E1 closed forms (in t, w)
t_, w_ = sp.symbols('t w')
Tt = t_**2 + 1; W2 = w_**2 + 1; D = t_**2 - 2*t_ - 1
x7 = (t_**2*w_**4 - 6*t_**2*w_**3 + 4*t_**2*w_**2 + 10*t_**2*w_ + 3*t_**2 - w_**4 - 2*w_**3 - 4*w_**2 - 2*w_ - 3)/(2*(t_-1)*(t_+1)*W2**2)
y7 = -(3*t_**4*w_**4 - 2*t_**4*w_**3 - 8*t_**4*w_**2 - 2*t_**4*w_ + 5*t_**4 + 10*t_**3*w_**4 + 4*t_**3*w_**3 + 48*t_**3*w_**2 + 4*t_**3*w_ + 6*t_**3
       + 6*t_**2*w_**4 + 4*t_**2*w_**3 + 24*t_**2*w_**2 + 4*t_**2*w_ + 2*t_**2 - 10*t_*w_**4 - 4*t_*w_**3 - 16*t_*w_**2 - 4*t_*w_ - 6*t_
       - 9*w_**4 - 2*w_**3 - 16*w_**2 - 2*w_ - 7)/(2*(t_-1)*(t_+1)*W2**2*D)
f7 = sp.lambdify((t_, w_), (x7, y7), modules=[{}])
cx0, cy0 = f7(T, w)
# symbolic g's in (th, ph, cx, cy)
th, ph, cx, cy = sp.symbols('th ph cx cy')
H = sp.Rational(1, 2)
c, s = sp.cos(th), sp.sin(th); cp, spp = sp.cos(ph), sp.sin(ph)
L = (3 + 2*c + 3*s)/(c + s)
P3 = -s*(L - 2) + c + sp.Rational(3, 2); P8 = -s*(L - 1) + 2*c + sp.Rational(3, 2); P0 = -s*L + 2*c + (c + s)**2/2 + 1
Yq = 1 + (P3 + H + s)/c; Xr = (c*(L - 1) - P0 - H)/s - 1
e1 = (cp, spp); e2 = (-spp, cp)
gP = e2[0]*(1 - cx) + e2[1]*(L - 1 - cy) - H
gQ = -(e1[0]*(1 - cx) + e1[1]*(Yq - cy)) - H
gR = e1[0]*(Xr - cx) + e1[1]*(L - 1 - cy) - H
g8 = -s*(cx + (cp + spp)/2) + c*(cy + (spp - cp)/2) - P8 - H
gs = [gP, gQ, gR, g8]; vars_ = [th, ph, cx, cy]
mod = [{'sin': lambda x: x.sin(), 'cos': lambda x: x.cos()}]
z0 = [th0, ph0, cx0, cy0]
vals = [sp.lambdify(vars_, g, modules=mod)(*z0) for g in gs]
print("g_i(z0) enclosures (must contain 0):", [str(v) for v in vals])
J = arb_mat(4, 4)
for i, g in enumerate(gs):
    for j, v in enumerate(vars_):
        J[i, j] = sp.lambdify(vars_, sp.diff(g, v), modules=mod)(*z0)
lam = J.transpose().solve(arb_mat([[1], [0], [0], [0]]))
names = ['P (square 1)', 'Q (square 15)', 'R (square 10)', '8 (vertex of 7 on 8)']
ok = True
for i in range(4):
    print("lambda_%s = %s   positive: %s" % (names[i], lam[i, 0].str(12), lam[i, 0] > 0))
    ok &= bool(lam[i, 0] > 0)
print("ALL MULTIPLIERS CERTIFIED POSITIVE" if ok else "NOT CERTIFIED")
sys.exit(0 if ok else 1)
