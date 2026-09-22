"""EXACT minimal polynomial of rho_2 by elimination (independent of PSLQ).

Unknowns a, r, c=cos t, s=sin t.
  (1) c^2 + s^2 = 1
  (2) r*c = c^2 + (1-a)*s                       contact: rho = cos t + (1-a) tan t
  (3) r^2 = a^2 + c^2                           dist(0,Q_B)^2 = a^2 + cos^2 t
  (4) stationarity dr/dt = 0.  Differentiating (3): a*a' = c*s  => a' = c*s/a.
      Differentiating (2) with r'=0, c'=-s, s'=c:  -r*s = -2*c*s - a'*s + (1-a)*c
      => c*s^2 + 2*a*c*s - a*(1-a)*c - a*r*s = 0.
"""
import sympy as sp

a, r, c, s = sp.symbols('a r c s', real=True)
e1 = c**2 + s**2 - 1
e2 = r*c - c**2 - (1-a)*s
e3 = r**2 - a**2 - c**2
e4 = c*s**2 + 2*a*c*s - a*(1-a)*c - a*r*s

G = sp.groebner([e1, e2, e3, e4], a, c, s, r, order='lex')
poly_r = None
for g in G.exprs:
    if g.free_symbols == {r}:
        poly_r = sp.Poly(g, r)
        break
print("eliminant in r:")
print(sp.factor(poly_r.as_expr()))
print()
facs = sp.factor_list(poly_r.as_expr())
for f, mult in facs[1]:
    P = sp.Poly(f, r)
    rts = sp.nroots(P, n=45)
    real_in = [x for x in rts if abs(sp.im(x)) < 1e-35 and 0.87 < sp.re(x) < 0.876]
    print(f"factor deg {P.degree()}: {sp.expand(f)}")
    print(f"   roots near rho_2: {real_in}")
print()
target = sp.Float('0.8729246069128650242527270222591646747217246099202467905', 55)
print("check: report quartic at rho_2 =",
      sp.N(154724420576*target**4 + 186818851683*target**3 + 26800729830*target**2
           - 130050390498*target - 121002681550, 20))
print("check: minimal polynomial candidates at rho_2:")
for f, mult in facs[1]:
    print("   deg", sp.Poly(f, r).degree(), "->", sp.N(f.subs(r, target), 20))
