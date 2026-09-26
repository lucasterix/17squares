"""Burns pocket (in Burns's own frame, chain from single corner square 3 at BL to the 2-stack 6/8 at TR):
chain-tight: L = f(b) with f = (3+2c+3s)/(c+s)  (b = chain direction angle, c=cos b, s=sin b)
pocket: 10 is stacked face-to-face on 4 (+v side), 4 rests on the corner K9=(L-1,2) of 9 (strut),
        and 10's top vertex lies below the bottom face y = L-1 of the top-row square 16:
        C10_y + (c+s)/2 <= L-1,  C10 = u4*u + v10*v, u4 = u.(L-1,L-2) - 1/2, v10 = v.K9 + 3/2
   <=>  L*c^2 >= 1 + 2c + 2(c^2 - s^2)     =: g(b)*c^2.
EXACT: f = g gives Burns's quintic; checks against the catalogue value and the data."""
import sympy as sp, mpmath as mp, json
from fractions import Fraction as F
mp.mp.dps = 40
t, Lsym = sp.symbols('t L')
c = (1 - t**2)/(1 + t**2); s = 2*t/(1 + t**2)
f = (t + 1)*(t + 5)/(1 + 2*t - t**2)
g = (1 + 2*c + 2*(c**2 - s**2))/c**2
num = sp.factor(sp.together(f - g))
print("f - g =", num)
N = sp.numer(sp.together(f - g))
Np = sp.Poly(sp.expand(N), t)
print("numerator factors:", sp.factor_list(Np.as_expr()))
# eliminate t: L - f(t) = 0 and N(t) = 0 -> polynomial in L
R = sp.resultant(sp.numer(sp.together(Lsym - f)), Np.as_expr(), t)
print("Res_t(L - f, N) factors:", sp.factor_list(R))
Wq = sp.Poly([1, -11, 41, -37, -81, 19], Lsym)
print("Burns quintic (catalogue):", Wq.as_expr(), " roots:", [sp.N(r, 15) for r in sp.real_roots(Wq)])
d = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-local-e1/burns_F2_exact.json'))
print("L_F2 (dilated data) =", float(F(d['L'])))
# numeric crossing
ff = lambda b: (3 + 2*mp.cos(b) + 3*mp.sin(b))/(mp.cos(b) + mp.sin(b))
gg = lambda b: (1 + 2*mp.cos(b) + 2*mp.cos(2*b))/mp.cos(b)**2
bB = mp.findroot(lambda b: ff(b) - gg(b), mp.radians(50.37))
print("crossing b_B =", mp.nstr(mp.degrees(bB), 15), "deg; L =", mp.nstr(ff(bB), 20))
print("g'(b_B) per rad =", mp.nstr(mp.diff(gg, bB), 8), "  f'(b_B) =", mp.nstr(mp.diff(ff, bB), 8))
for db in [-0.5, -0.2, 0, 0.2, 0.5]:
    b = bB + mp.radians(db)
    print(f"  b={float(mp.degrees(b)):.3f}  f={float(ff(b)):.6f}  g={float(gg(b)):.6f}  max={float(max(ff(b), gg(b))):.6f}")
