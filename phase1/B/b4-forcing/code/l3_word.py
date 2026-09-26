"""Closed form of the level-1 L3 word (read off runs/cert_trees_B006_B004.txt, basin B004) as a function of the block
angle theta (block normal u = u_theta, 49.594 deg at L3) and the pocket-square angle gamma (36.139 deg). sympy + float.
Word: TR cluster: 8 (corner), 15 left of 8 on the top wall, 14 below 8 on the right wall.
 chain A: 15 -> 1 -> 7 -> 5 along -u (1, 7 block squares), closing at the pocket square 5 in direction u;
 lower side of 5: corner square 10 -> 5 along p1 = u_gamma; floor square 11: EXACT turn (e2, -u) -> -e1 fed by chain
 B: 14 -> 6 -> 0 -> 11 along -u; corner turn at 11 (-e1, e2) -> p2 = u_{gamma+90}; 11 -> 5 along p2;
 corner turns at 5: (p1, p2) -> e2, then (e2, p1) -> u.
Bound: L (c+s) >= pi_5(u) + w_5(u) + pi_5(-u)."""
import sympy as sp, mpmath as mp, json
L, th, ga = sp.symbols('L theta gamma', positive=True)
c, s = sp.cos(th), sp.sin(th)
cg, sg = sp.cos(ga), sp.sin(ga)
omg = cg + sg                                   # omega(gamma), gamma in (0, 90)
pi14 = s                                        # corner turn at 14: c*0 + s*1
pi0 = (pi14 + (c + s)) + 1                      # 14 -> 6 (w14 = omega(theta)) -> 0
pi11_mu = pi0 + 1                               # 0 -> 11 along -u
pi11_mx = (1 / c) * pi11_mu + (s / c) * 0 - L * (s / c) + (s / c)   # exact turn (e2,-u) -> -e1: extra term tan(theta)
pi11_p2 = sg * pi11_mx + cg * 0                 # corner turn (-e1, e2) -> p2, L-term 0
pi5_p2 = pi11_p2 + omg
pi5_p1 = omg                                    # corner square 10 -> 5 along p1
pi5_e2 = sg * pi5_p1 + cg * pi5_p2 - L * sg * cg
pi5_u = (sp.sin(th - ga) / cg) * pi5_e2 + (c / cg) * pi5_p1
w5u = sp.cos(th - ga) + sp.sin(th - ga)         # omega(theta - gamma), 0 < theta-gamma < 90
pi15 = c                                        # corner turn at 15: c*1 + s*0
pi5_mu = pi15 + (c + s) + 1 + 1                 # 15 -> 1 (w15 = omega(theta)) -> 7 -> 5
Lsol = sp.solve(sp.Eq(L * (c + s), pi5_u + w5u + pi5_mu), L)[0]
f = sp.lambdify((th, ga), Lsol, 'mpmath')
mp.mp.dps = 30
t0, g0 = mp.radians(mp.mpf('49.59371004319141')), mp.radians(mp.mpf('36.13856339992357'))   # B004 data
L3 = mp.mpf('4.67857482711989')
F0 = f(t0, g0)
print('F_L3 at the B004 angles = %s ; L3 = %s ; diff %.3e' % (mp.nstr(F0, 15), mp.nstr(L3, 15), float(F0 - L3)))
dth = mp.diff(lambda t: f(t, g0), t0); dga = mp.diff(lambda g: f(t0, g), g0)
print('dF/dtheta = %.4f /rad, dF/dgamma = %.4f /rad' % (float(dth), float(dga)))
U = mp.mpf('4.675530093604550951634')
gU = mp.findroot(lambda g: f(t0, g) - U, (g0, g0 + mp.radians(2)), solver='bisect')
tab = [(float(d), float(f(t0, mp.radians(d)))) for d in (35.5, 36.0, 36.13856, 36.5, 37.0)]
print('gamma giving U at theta0: %.5f deg (pocket square tilt +%.4f deg)' % (float(mp.degrees(gU)), float(mp.degrees(gU - g0))))
print('table F(theta0, gamma):', [(d, round(v, 6)) for d, v in tab])
json.dump(dict(formula=str(sp.simplify(Lsol)), F_at_data=float(F0), L3=float(L3), dF_dtheta=float(dth), dF_dgamma=float(dga),
               gamma_at_U_deg=float(mp.degrees(gU)), table=tab), open('../runs/l3_word.json', 'w'), indent=1)
