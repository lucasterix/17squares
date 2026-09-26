"""Burns word, general (chain not assumed tight): chain inequality L >= f(b) and bottom-anchored pocket
inequality L >= h(b) = 1 + (sc + s^2 + 3s + 2c^2 + 2c)/(1+cs). EXACT sign analysis in t = tan(b/2)
on b in [45deg, 60deg]: f-h has a unique zero (at t_B), f-h<0 below, >0 above; hence min max(f,h) = L_B."""
import sympy as sp
t = sp.symbols('t')
c = (1 - t**2)/(1 + t**2); s = 2*t/(1 + t**2)
f = (3 + 2*c + 3*s)/(c + s)
h = 1 + (s*c + s**2 + 3*s + 2*c**2 + 2*c)/(1 + c*s)
g = (1 + 2*c + 2*(c**2 - s**2))/c**2
ok = True
for nm, other in (('h', h), ('g', g)):
    num, den = sp.fraction(sp.factor(sp.together(f - other)))
    print(f"f-{nm} = ", sp.factor(num), " / ", sp.factor(den))
    tlo, thi = sp.tan(sp.pi/8), sp.Rational(577, 1000)   # b in [45deg, ~60deg]: tan(30deg)=0.57735
    tlo = sp.Rational(41421, 100000)                        # < tan(pi/8)=0.414213...
    P = sp.Poly(num, t)
    nroots = len([r for r in sp.real_roots(P) if tlo < r < thi])
    print(f"   real roots of numerator in ({float(tlo)}, {float(thi)}):", nroots,
          [sp.N(r, 12) for r in sp.real_roots(P) if tlo < r < thi])
    for tt in (tlo, thi):
        print("   sign(f-%s) at t=%s: %s" % (nm, float(tt), sp.sign(sp.N((f - other).subs(t, tt), 30))))
    ok &= (nroots == 1)
# the root is Burns's t_B: t^5+2t^4-4t^3+4t^2+3t-2
print("ALL OK" if ok else "CHECK")
# monotonicity: dh/dt < 0 and df/dt > 0 on t in (0.41421, 0.577)  (b in [45deg, 60deg])
for nm, F in (('h', h), ('f', f)):
    dnum, dden = sp.fraction(sp.factor(sp.together(sp.diff(F, t))))
    P = sp.Poly(dnum, t)
    rr = [r for r in sp.real_roots(P) if sp.Rational(41421, 100000) < r < sp.Rational(577, 1000)]
    dd = [r for r in sp.real_roots(sp.Poly(dden, t)) if sp.Rational(41421, 100000) < r < sp.Rational(577, 1000)]
    val = sp.N(sp.diff(F, t).subs(t, sp.Rational(47, 100)), 20)
    print(f"d{nm}/dt: numerator roots in range {len(rr)}, denominator roots in range {len(dd)}, value at t=0.47: {val}")
