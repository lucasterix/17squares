"""Closed form of the level-1 Cantrell word (read off runs/cert_trees_B006_B004.txt) and its value as a function of
the tilt phi of the -37 deg squares (phi = 90 - 37.046 = 52.954 deg at Cantrell).  sympy derivation + float check.
Word (d = u_45): BL: square 4 on the left wall at height >= 1 (above a floor square), corner turn e1,e2 -> u45,
 45-deg squares 8, 2 along u45.  TR: axis corner square 11 -> square 15 along n1+pi (n1 = u_phi);
 square 13 (angle phi) on the right wall with lowest point >= 2 (column of two axis squares), EXACT turn (-e1, e2) -> n2 = u_{phi+90};
 13 -> 15 along n2; corner turns at 15: (n1+pi, n2) -> -e1, then (-e1, n1+pi) -> -u45; 15 -> 2 along -u45.
Bound: L sqrt2 >= pi_2(u45) + 1 + pi_2(-u45)."""
import sympy as sp, math, json
L, ph = sp.symbols('L phi', positive=True)
c, s = sp.cos(ph), sp.sin(ph)
r2 = sp.sqrt(2)
om = lambda a: sp.Abs(sp.cos(a)) + sp.Abs(sp.sin(a))
pi2_up = 1 / r2 + r2 + 1                      # pi_2(u45)
pi13 = 2 * c + s * c                          # exact turn at 13: sin*0 + cos*2 + sin*cos
pi15_n2 = pi13 + 1
pi15_n1m = c + s                              # from corner square 11: omega(phi)
pi15_mx = c * pi15_n1m + s * pi15_n2 - L * c * s
al = (1 - c / s) / r2; be = 1 / (r2 * s)
pi15_m45 = al * pi15_mx + be * pi15_n1m       # L-term vanishes (third quadrant)
pi2_down = pi15_m45 + (sp.cos(ph - sp.pi / 4) + sp.sin(ph - sp.pi / 4))   # omega(phi-45), phi in (45,90)
Lsol = sp.solve(sp.Eq(L * r2, pi2_up + 1 + pi2_down), L)[0]
Lsol = sp.simplify(Lsol)
print('F_C(phi) =', Lsol)
phC = math.radians(90 - 37.046)
f = sp.lambdify(ph, Lsol, 'mpmath')
import mpmath as mp
mp.mp.dps = 30
print('F_C at 52.954 deg:', f(mp.radians(52.954)))
# locate phi with F_C = Cantrell's L, and derivative
Lc = mp.mpf('4.680125311')
root = mp.findroot(lambda x: f(x) - Lc, mp.radians(52.95))
print('phi with F_C = L_Cantrell: %.10f deg' % float(mp.degrees(root)))
print('dF/dphi there (per rad): %.5f' % float(mp.diff(f, root)))
vals = [(d, float(f(mp.radians(d)))) for d in (46, 48, 50, 52, 52.954, 54, 56, 58, 60)]
print('F_C table:', [(d, round(v, 6)) for d, v in vals])
json.dump(dict(formula=str(Lsol), phi_at_LC_deg=float(mp.degrees(root)), dFdphi=float(mp.diff(f, root)), table=vals),
          open('../runs/cantrell_word.json', 'w'), indent=1)
U = mp.mpf('4.675530093604550951634')
rU = mp.findroot(lambda x: f(x) - U, mp.radians(52.5))
print('phi with F_C = U: %.10f deg (tilt %.6f deg)' % (float(mp.degrees(rU)), 90 - float(mp.degrees(rU))))
d = json.load(open('../runs/cantrell_word.json')); d['phi_at_U_deg'] = float(mp.degrees(rU))
json.dump(d, open('../runs/cantrell_word.json', 'w'), indent=1)
