"""rev-b1-b4: independent evaluation of b4's Cantrell and L3 word trees (node by node, own code) vs. the printed
closed forms F_C (Prop 3.9) and F_L3 (Prop 3.10); monotonicity claims; U-crossing angles. FLOAT (mpmath 40 digits)."""
import mpmath as mp, json, os
mp.mp.dps = 40
U = mp.mpf('4.675530093604550951634')
def om(a): return abs(mp.cos(a)) + abs(mp.sin(a))
def cantrell_tree(phi):
    c, s = mp.cos(phi), mp.sin(phi)
    # node values as (const, Lcoef)
    pi4u = 1 / mp.sqrt(2); pi2u = pi4u + mp.sqrt(2) + 1
    pi13n2 = 2 * c + s * c; pi15n2 = pi13n2 + 1
    pi15mn1 = c + s
    pi15me1 = (c * (c + s) + s * pi15n2, -c * s)
    al = (1 - c / s) / mp.sqrt(2); be = 1 / (mp.sqrt(2) * s)
    lt = -al - be * (c + s) + mp.sqrt(2)
    assert abs(lt) < mp.mpf(10) ** -30
    pi15mu = (al * pi15me1[0] + be * pi15mn1, al * pi15me1[1])
    pi2mu = (pi15mu[0] + om(phi - mp.pi / 4), pi15mu[1])
    # L sqrt2 >= pi2u + 1 + pi2mu
    const = pi2u + 1 + pi2mu[0]; coef = pi2mu[1]
    return const / (mp.sqrt(2) - coef)
def F_C(phi):
    c, s = mp.cos(phi), mp.sin(phi)
    return 2 * (mp.sqrt(2) * s**2 * mp.sin(phi + mp.pi / 4) + 2 * s**2 + 2 * s + 2 * mp.sin(2 * phi) - c + 2 * mp.sqrt(2) + 2) / (3 - mp.sqrt(2) * mp.cos(2 * phi + mp.pi / 4))
def l3_tree(th, g):
    c, s, cg, sg = mp.cos(th), mp.sin(th), mp.cos(g), mp.sin(g)
    pi5mu = 2 * c + s + 2
    pi11mu = c + 2 * s + 2
    t = mp.tan(th)
    pi11me1 = (t * 0 + pi11mu / c + t, -t)       # extra term tan(theta); L-term -tan(theta)
    pi11p2 = (sg * pi11me1[0], sg * pi11me1[1])
    pi5p2 = (pi11p2[0] + om(g), pi11p2[1]); pi5p1 = (om(g), 0)
    pi5e2 = (sg * pi5p1[0] + cg * pi5p2[0], cg * pi5p2[1] - sg * cg)
    a1, a2 = mp.sin(th - g) / cg, c / cg
    pi5u = (a1 * pi5e2[0] + a2 * pi5p1[0], a1 * pi5e2[1])
    const = pi5u[0] + om(th - g) + pi5mu; coef = pi5u[1]
    return const / (c + s - coef)
def F_L3(th, g):
    c, s, cg, sg = mp.cos(th), mp.sin(th), mp.cos(g), mp.sin(g)
    num = mp.sin(th - g) * ((cg + sg)**2 / cg + sg * (1 + 3 * mp.tan(th) + 2 / c)) + c * (cg + sg) / cg + om(th - g) + 2 * c + s + 2
    return num / (c + s + sg * mp.sin(th - g) * (1 + mp.tan(th)))
out = {}
mx = 0
for k in range(41):
    phi = mp.pi / 4 + (mp.pi / 2 - mp.pi / 4) * (mp.mpf(k) + mp.mpf('0.37')) / 42
    mx = max(mx, abs(cantrell_tree(phi) - F_C(phi)))
out['cantrell_tree_vs_closed_maxdiff'] = mp.nstr(mx, 5)
phid = mp.radians(mp.mpf('52.95411031'))
out['F_C_data'] = mp.nstr(F_C(phid), 15)
out['dFC_dphi_data'] = mp.nstr(mp.diff(F_C, phid), 6)
phiU = mp.findroot(lambda p: F_C(p) - U, mp.radians(52.3))
out['phi_FC_eq_U_deg'] = mp.nstr(mp.degrees(phiU), 10)
out['tilt_at_U_deg'] = mp.nstr(90 - mp.degrees(phiU), 10)
# monotonic on [pi/4, pi/2)?
vals = [F_C(mp.pi / 4 + (mp.pi / 4 - mp.mpf('1e-6')) * k / 400) for k in range(401)]
out['F_C_monotone_increasing_on_[45,90)'] = all(vals[i + 1] > vals[i] for i in range(400))
out['F_C_min_on_grid'] = mp.nstr(min(vals), 10)
mx = 0
for k in range(30):
    th = mp.radians(20 + 60 * (k + mp.mpf('0.3')) / 30)
    g = th * (mp.mpf(k % 7) + 1) / 9
    mx = max(mx, abs(l3_tree(th, g) - F_L3(th, g)))
out['l3_tree_vs_closed_maxdiff'] = mp.nstr(mx, 5)
thd = mp.radians(mp.mpf('49.593710043')); gd = mp.radians(mp.mpf('36.138563400'))
out['F_L3_data'] = mp.nstr(F_L3(thd, gd), 15)
out['dF_dgamma'] = mp.nstr(mp.diff(lambda g: F_L3(thd, g), gd), 6)
out['dF_dtheta'] = mp.nstr(mp.diff(lambda t: F_L3(t, gd), thd), 6)
gU = mp.findroot(lambda g: F_L3(thd, g) - U, gd)
out['gamma_FL3_eq_U_deg'] = mp.nstr(mp.degrees(gU), 10)
# global minimum of F_L3 over 0<gamma<theta<pi/2 (is 'word + one-angle MAX-TILT' enough?)
best = (mp.inf, None)
for i in range(1, 90):
    for j in range(1, 90):
        th = mp.radians(i); g = mp.radians(j)
        if g < th:
            v = F_L3(th, g)
            if v < best[0]: best = (v, (i, j))
out['F_L3_grid_min_over_domain'] = (mp.nstr(best[0], 8), best[1])
bestc = min(((F_C(mp.radians(d)), d) for d in [45 + 0.25 * k for k in range(180)]), key=lambda x: x[0])
out['F_C_min_over_domain'] = (mp.nstr(bestc[0], 8), bestc[1])
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs', 'words_check.json'), 'w'), indent=1)
