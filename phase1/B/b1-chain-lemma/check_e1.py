"""check_e1.py -- E1 chain: exact (sympy, rational functions in t reduced mod P_t) and
80-digit (mpmath) verification that every inequality of the E1 chain is tight.
E1 data: formulas re-typed from work/probe-local-e1/e1.py (itself from
archive/.../SOLUTION_20260922_2045.tex); the chain part only needs squares 0,2,3,6,8,14."""
import sys, json
import sympy as sp
import mpmath as mp

HERE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma'
sys.path.insert(0, HERE)
out = {}

# ---------------- exact part (sympy) ----------------
t = sp.symbols('t')
PT = [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]
Pt = sp.Poly(PT, t)
T = t**2 + 1; D = t**2 - 2*t - 1
c = (1 - t**2)/T; s = 2*t/T
L = (t + 1)*(t + 5)/(1 + 2*t - t**2)
def P(desc): return sp.Poly(desc, t).as_expr()
x3 = P([1,-12,-9,0,-13,-4,-3])/(2*T**2*D);  y3 = -P([1,12,-9,16,11,4,5])/(2*T**2*D)
x8 = -P([1,4,7,24,11,4,5])/(2*T**2*D);      y8 = P([1,-8,-13,-16,-5,-8,-7])/(2*T**2*D)
x0 = -P([3,0,-8,56,30,32,16,8,7])/(2*T**3*D); y0 = P([1,4,-36,-36,-18,-20,-20,-12,-7])/(2*T**3*D)
h = sp.Rational(1, 2)
# chain squares: 2=[0,1]^2 (centre (1/2,1/2)), 6 centre (1/2,3/2), 14 centre (L-1/2,L-1/2), all axis-parallel
u = (c, s)
dot = lambda a, b: a[0]*b[0] + a[1]*b[1]
checks = {
 'identity_L(c+s)=3+2c+3s (all t)': L*(c + s) - (3 + 2*c + 3*s),
 'link 6->3 : min_{Q3} u.x - max_{Q6} u.x = u.z3 - 1/2 - (c+2s)': dot(u, (x3, y3)) - h - (c + 2*s),
 'link 3->8 : u.(z8-z3) - 1': dot(u, (x8 - x3, y8 - y3)) - 1,
 'link 8->0 : u.(z0-z8) - 1': dot(u, (x0 - x8, y0 - y8)) - 1,
 'link 0->14: u.(L-1,L-1) - (u.z0 + 1/2)': dot(u, (L - 1, L - 1)) - (dot(u, (x0, y0)) + h),
}
exact = {}
for k, e in checks.items():
    num, den = sp.fraction(sp.together(sp.simplify(e)))
    num = sp.expand(num)
    ident = (num == 0)
    red = sp.Poly(num, t).rem(Pt) if not ident else sp.Poly(0, t)
    exact[k] = dict(identically_zero_in_Q_t=bool(ident), zero_mod_P_t=bool(red.is_zero))
    print(k, exact[k])
out['exact_sympy'] = exact

# ---------------- 80-digit part ----------------
mp.mp.dps = 80
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-local-e1')
import e1 as E  # read-only import of the 80-digit reconstruction
Lm = E.L; th = E.th; cm, sm = mp.cos(th), mp.sin(th)
SQ = E.SQ
def om(a): return abs(mp.cos(a)) + abs(mp.sin(a))
def proj(i, psi):
    x, y, ph = SQ[i]; cc, ss = mp.cos(psi), mp.sin(psi)
    return cc*x + ss*y - om(ph - psi)/2, cc*x + ss*y + om(ph - psi)/2
num = {}
num['theta_deg'] = mp.nstr(th*180/mp.pi, 25)
num['L'] = mp.nstr(Lm, 40)
num['identity_residual'] = mp.nstr(Lm*(cm + sm) - (3 + 2*cm + 3*sm), 5)
# tight inequalities of the certificate (value should be 0)
x2, y2, _ = SQ[2]; x6, y6, _ = SQ[6]; x14, y14, _ = SQ[14]
tight = {
 'wall: y_2 - 1/2 (square 2 on floor)': y2 - mp.mpf(1)/2,
 'sep_y 2->6 : y_6 - y_2 - 1': y6 - y2 - 1,
 'wall: x_6 - 1/2 (square 6 at left wall)': x6 - mp.mpf(1)/2,
 'sep_u 6->3 : min u Q3 - max u Q6': proj(3, th)[0] - proj(6, th)[1],
 'sep_u 3->8': proj(8, th)[0] - proj(3, th)[1],
 'sep_u 8->0': proj(0, th)[0] - proj(8, th)[1],
 'sep_u 0->14': proj(14, th)[0] - proj(0, th)[1],
 'wall: L - 1/2 - x_14': Lm - mp.mpf(1)/2 - x14,
 'wall: L - 1/2 - y_14': Lm - mp.mpf(1)/2 - y14,
}
num['tight'] = {k: mp.nstr(v, 5) for k, v in tight.items()}
for k, v in num['tight'].items(): print('80-digit', k, v)
# contact-point positions (the u-maximal vertex of 6 is (1,2); is it ON the face of 3, i.e. |transverse| <= 1/2?)
vperp = (-sm, cm)
num['6->3 contact transverse offset (|.|<=1/2 means vertex on face)'] = mp.nstr(vperp[0]*(1 - SQ[3][0]) + vperp[1]*(2 - SQ[3][1]), 20)
num['0<-14 contact transverse offset'] = mp.nstr(vperp[0]*(Lm - 1 - SQ[0][0]) + vperp[1]*(Lm - 1 - SQ[0][1]), 20)
num['3|8 transverse centre offset (|.|<1 means faces overlap)'] = mp.nstr(vperp[0]*(SQ[8][0]-SQ[3][0]) + vperp[1]*(SQ[8][1]-SQ[3][1]), 20)
num['8|0 transverse centre offset'] = mp.nstr(vperp[0]*(SQ[0][0]-SQ[8][0]) + vperp[1]*(SQ[0][1]-SQ[8][1]), 20)
out['mp80'] = num
# DP chain value at psi = theta with high precision
from chainlib import ChainDP
P = [(x, y, ph) for (x, y, ph) in SQ]
dp = ChainDP(P, Lm, lib=mp, tol=mp.mpf(10)**-60)
B, info = dp.bound(th)
num['DP_bound_at_theta'] = mp.nstr(B, 40); num['DP_defect L-B'] = mp.nstr(Lm - B, 5)
used = dp.explain(info)
num['DP_certificate'] = [tuple(str(v) if not isinstance(v, (int, str)) else v for v in e) if not isinstance(e[-1], mp.mpf) else tuple(list(e[:-1]) + [mp.nstr(e[-1], 3)]) for e in used]
print('DP bound', num['DP_bound_at_theta'], 'defect', num['DP_defect L-B'])
for e in num['DP_certificate']: print('  ', e)
json.dump(out, open(HERE + '/results/e1_chain_check.json', 'w'), indent=1, default=str)
