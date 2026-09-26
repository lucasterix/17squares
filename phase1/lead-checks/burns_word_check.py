# Lead's independent check of B3 Theorem (Burns word): algebra only, written from the theorem statement.
import sympy as sp
t, L = sp.symbols('t L', real=True)
c = (1 - t**2)/(1 + t**2)      # cos(beta), t = tan(beta/2)
s = 2*t/(1 + t**2)             # sin(beta)
f = (3 + 2*c + 3*s)/(c + s)    # chain value
h = 1 + (s*c + s**2 + 3*s + 2*c**2 + 2*c)/(1 + c*s)
diff = sp.factor(sp.simplify(f - h))
print("f - h =", diff)
claimed = -2*t*(t**5 + 2*t**4 - 4*t**3 + 4*t**2 + 3*t - 2)/((t**2 - 2*t - 1)*(t**4 - 2*t**3 + 2*t**2 + 2*t + 1))
print("matches claimed form:", sp.simplify(f - h - claimed) == 0)
# chain closed form L = (t+1)(t+5)/(1+2t-t^2)
print("f == (t+1)(t+5)/(1+2t-t^2):", sp.simplify(f - (t+1)*(t+5)/(1+2*t-t**2)) == 0)
# resultant eliminating t between L(1+2t-t^2)-(t+1)(t+5) and the quintic numerator
q5 = t**5 + 2*t**4 - 4*t**3 + 4*t**2 + 3*t - 2
res = sp.factor(sp.resultant(L*(1 + 2*t - t**2) - (t + 1)*(t + 5), q5, t))
print("Res_t =", res)
# numeric: root of quintic in (0,1) near tan(50.368/2)
for r in sp.Poly(q5, t).nroots(n=40):
    if abs(sp.im(r)) < 1e-30 and 0 < sp.re(r) < 1:
        tr = sp.re(r)
        beta = 2*sp.atan(tr)*180/sp.pi
        print("t_B =", tr, " beta_B(deg) =", sp.N(beta, 20), " L_B =", sp.N(((tr+1)*(tr+5)/(1+2*tr-tr**2)), 25))
# monotonicity claims: sign of dh/dt numerator on (0, 0.50323)
dh = sp.factor(sp.together(sp.diff(h, t)))
print("dh/dt =", dh)
num = sp.numer(sp.together(sp.diff(h, t)))
print("roots of dh/dt numerator in (0,0.6):", [r for r in sp.Poly(num, t).nroots() if abs(sp.im(r))<1e-12 and 0<sp.re(r)<0.6])
print("dh/dt at t=0.47:", sp.N(sp.diff(h, t).subs(t, sp.Rational(47,100))))
