"""words.py -- independent evaluator of certificate trees (rules R0-R3 of forcing_v2.tex, Def. 2.1)
and check of the closed forms F_C (Prop. 3.9) and F_L3 (Prop. 3.10).  Widths from vertices; the
coefficients alpha, beta of every turn are obtained by solving the 2x2 system, not from the tex.
Node values are affine in L: (const, coefL).  50-digit mpmath.  Then numerics: F_C at the Cantrell angle,
U-crossing, slope, monotonicity; F_L3 at the L3 angles, partials, infimum over 0 < gamma < theta < 90 deg.
"""
import sys, os, json
import mpmath as mp
mp.mp.dps = 50
U = mp.mpf('4.675530093604550951634111270483146648767')

def unit(psi): return (mp.cos(psi), mp.sin(psi))
def neg(dd): return (-dd[0], -dd[1])
def m_of(dd): return min(0, dd[0]) + min(0, dd[1])
def width(phi, dd):
    c, s = mp.cos(phi), mp.sin(phi)
    vals = []
    for e1 in (1, -1):
        for e2 in (1, -1):
            vx = (e1 * c - e2 * s) / 2; vy = (e1 * s + e2 * c) / 2
            vals.append(dd[0] * vx + dd[1] * vy)
    return max(vals) - min(vals)
def solve_ab(dd, d1, d2):
    det = d1[0] * d2[1] - d1[1] * d2[0]
    al = (dd[0] * d2[1] - dd[1] * d2[0]) / det
    be = (d1[0] * dd[1] - d1[1] * dd[0]) / det
    assert al >= -mp.mpf(10) ** -40 and be >= -mp.mpf(10) ** -40, ('negative coefficient', al, be)
    return al, be

class Tree:
    def __init__(self, phis): self.phi = phis          # square -> orientation
    def R0(self, i, dd): return (mp.mpf(0), mp.mpf(0))
    def R1(self, j, dd, child): return (child[0] + width(self.phi[j], dd), child[1])
    def R2(self, i, dd, d1, n1, d2, n2):
        al, be = solve_ab(dd, d1, d2)
        return (al * n1[0] + be * n2[0], al * n1[1] + be * n2[1] + al * m_of(d1) + be * m_of(d2) - m_of(dd))
    def R3(self, i, dd, d1, n1, d2, n2):
        al, be = solve_ab(dd, d1, d2)
        v = self.R2(i, dd, d1, n1, d2, n2)
        return (v[0] + (al * width(self.phi[i], d1) + be * width(self.phi[i], d2) - width(self.phi[i], dd)) / 2, v[1])
    def close(self, i, dd, root, root2):
        A = root[0] + root2[0] + width(self.phi[i], dd); B = root[1] + root2[1]
        assert B <= mp.mpf(10) ** -40, 'coefficient of L on the right must be <= 0'
        return A / (abs(dd[0]) + abs(dd[1]) - B)

def cantrell(varphi):
    c, s = mp.cos(varphi), mp.sin(varphi)
    e1, e2 = (mp.mpf(1), mp.mpf(0)), (mp.mpf(0), mp.mpf(1))
    u = unit(mp.pi / 4); n1 = unit(varphi); n2 = unit(varphi + mp.pi / 2)
    T = Tree({9: 0, 4: 0, 3: 0, 11: 0, 8: mp.pi / 4, 2: mp.pi / 4, 13: varphi, 15: varphi})
    p4e1 = T.R0(4, e1); p9e2 = T.R0(9, e2); p4e2 = T.R1(9, e2, p9e2)
    p4u = T.R2(4, u, e1, p4e1, e2, p4e2); p8u = T.R1(4, u, p4u); p2u = T.R1(8, u, p8u)
    p3e2 = T.R1(9, e2, p9e2); p13e2 = T.R1(3, e2, p3e2); p13me1 = T.R0(13, neg(e1))
    p13n2 = T.R3(13, n2, neg(e1), p13me1, e2, p13e2); p15n2 = T.R1(13, n2, p13n2)
    p11mn1 = T.R0(11, neg(n1)); p15mn1 = T.R1(11, neg(n1), p11mn1)
    p15me1 = T.R2(15, neg(e1), neg(n1), p15mn1, n2, p15n2)
    p15mu = T.R2(15, neg(u), neg(e1), p15me1, neg(n1), p15mn1)
    p2mu = T.R1(15, neg(u), p15mu)
    return T.close(2, u, p2u, p2mu)

def F_C(varphi):
    c, s = mp.cos(varphi), mp.sin(varphi)
    return 2 * (mp.sqrt(2) * s ** 2 * mp.sin(varphi + mp.pi / 4) + 2 * s ** 2 + 2 * s + 2 * mp.sin(2 * varphi) - c + 2 * mp.sqrt(2) + 2) / (3 - mp.sqrt(2) * mp.cos(2 * varphi + mp.pi / 4))

def l3(theta, gamma):
    e1, e2 = (mp.mpf(1), mp.mpf(0)), (mp.mpf(0), mp.mpf(1))
    u = unit(theta); p1 = unit(gamma); p2 = unit(gamma + mp.pi / 2)
    T = Tree({8: 0, 15: 0, 14: 0, 10: 0, 11: 0, 1: theta, 7: theta, 6: theta, 0: theta, 5: gamma})
    p8me1 = T.R0(8, neg(e1)); p15me1 = T.R1(8, neg(e1), p8me1); p15me2 = T.R0(15, neg(e2))
    p15mu = T.R2(15, neg(u), neg(e1), p15me1, neg(e2), p15me2)
    p1mu = T.R1(15, neg(u), p15mu); p7mu = T.R1(1, neg(u), p1mu); p5mu = T.R1(7, neg(u), p7mu)
    p14me1 = T.R0(14, neg(e1)); p8me2 = T.R0(8, neg(e2)); p14me2 = T.R1(8, neg(e2), p8me2)
    p14mu = T.R2(14, neg(u), neg(e1), p14me1, neg(e2), p14me2)
    p6mu = T.R1(14, neg(u), p14mu); p0mu = T.R1(6, neg(u), p6mu); p11mu = T.R1(0, neg(u), p0mu)
    p11e2 = T.R0(11, e2); p11me1 = T.R3(11, neg(e1), e2, p11e2, neg(u), p11mu)
    p11p2 = T.R2(11, p2, neg(e1), p11me1, e2, p11e2); p5p2 = T.R1(11, p2, p11p2)
    p10p1 = T.R0(10, p1); p5p1 = T.R1(10, p1, p10p1)
    p5e2 = T.R2(5, e2, p1, p5p1, p2, p5p2)
    p5u = T.R2(5, u, e2, p5e2, p1, p5p1)
    return T.close(5, u, p5u, p5mu)

def F_L3(theta, gamma):
    c, s = mp.cos(theta), mp.sin(theta); cg, sg = mp.cos(gamma), mp.sin(gamma)
    om = lambda a: abs(mp.cos(a)) + abs(mp.sin(a))
    num = mp.sin(theta - gamma) * ((cg + sg) ** 2 / cg + sg * (1 + 3 * mp.tan(theta) + 2 / c)) + c * (cg + sg) / cg + om(theta - gamma) + 2 * c + s + 2
    den = c + s + sg * mp.sin(theta - gamma) * (1 + mp.tan(theta))
    return num / den

out = {}
# --- closed forms vs tree evaluation on random angles in the stated domains ---
import random
rng = random.Random(3)
worstC = mp.mpf(0); worstL = mp.mpf(0)
for _ in range(300):
    vp = mp.pi / 4 + (mp.pi / 4) * mp.mpf(rng.random()) * mp.mpf('0.999')
    worstC = max(worstC, abs(cantrell(vp) - F_C(vp)))
    th = mp.radians(1 + 88 * rng.random()); ga = th * mp.mpf(rng.random()) * mp.mpf('0.999') + mp.mpf('1e-6')
    worstL = max(worstL, abs(l3(th, ga) - F_L3(th, ga)))
out['max_abs_tree_minus_closedform_C'] = mp.nstr(worstC, 5); out['max_abs_tree_minus_closedform_L3'] = mp.nstr(worstL, 5)
print('tree vs closed form: Cantrell', mp.nstr(worstC, 5), ' L3', mp.nstr(worstL, 5))
# --- Cantrell numerics ---
vp0 = mp.radians(mp.mpf('52.95411031'))
out['F_C_at_data'] = mp.nstr(F_C(vp0), 20)
print('F_C(52.95411031 deg) =', mp.nstr(F_C(vp0), 20), ' (tex: 4.6801253113)')
fc_cross = mp.findroot(lambda v: F_C(v) - U, mp.radians(52.29))
out['F_C_eq_U_deg'] = mp.nstr(mp.degrees(fc_cross), 15); out['tilt_deg'] = mp.nstr(90 - mp.degrees(fc_cross), 15)
print('F_C = U at varphi =', mp.nstr(mp.degrees(fc_cross), 12), 'deg, tilt', mp.nstr(90 - mp.degrees(fc_cross), 12))
out['dFC_dphi_at_data'] = mp.nstr(mp.diff(F_C, vp0), 10)
print('dF_C/dvarphi at data =', mp.nstr(mp.diff(F_C, vp0), 10), '(tex 0.394)')
# monotonicity of F_C on [45, 90) deg
mono = True; prev = None; fcmin = (None, None)
for k in range(0, 4500):
    v = mp.radians(45 + k * mp.mpf('0.01')); val = F_C(v)
    if fcmin[0] is None or val < fcmin[0]: fcmin = (val, 45 + k * 0.01)
    if prev is not None and val < prev - mp.mpf(10) ** -30: mono = False
    prev = val
out['F_C_monotone_on_45_90'] = mono; out['F_C_min_on_45_90'] = (mp.nstr(fcmin[0], 12), fcmin[1])
print('F_C monotone increasing on [45,90):', mono, ' min', mp.nstr(fcmin[0], 12), 'at', fcmin[1], 'deg;  F_C(45)=', mp.nstr(F_C(mp.pi / 4), 12))
# --- L3 numerics ---
th0 = mp.radians(mp.mpf('49.593710043')); ga0 = mp.radians(mp.mpf('36.138563400'))
out['F_L3_at_data'] = mp.nstr(F_L3(th0, ga0), 20)
print('F_L3(B004 angles) =', mp.nstr(F_L3(th0, ga0), 20), ' (tex 4.67857482711989)')
dth = mp.diff(lambda t: F_L3(t, ga0), th0); dga = mp.diff(lambda g: F_L3(th0, g), ga0)
out['dF_dtheta'] = mp.nstr(dth, 8); out['dF_dgamma'] = mp.nstr(dga, 8)
print('dF/dtheta =', mp.nstr(dth, 8), ' dF/dgamma =', mp.nstr(dga, 8), '(tex -0.055, -0.306)')
gcross = mp.findroot(lambda g: F_L3(th0, g) - U, ga0)
out['gamma_cross_deg'] = mp.nstr(mp.degrees(gcross), 12)
print('F_L3 = U at gamma =', mp.nstr(mp.degrees(gcross), 10), 'deg (tex 36.7057)')
# infimum over the open domain 0 < gamma < theta < 90: coarse grid, then the boundary gamma -> theta
best = (mp.mpf(100), None)
for it in range(1, 90):
    for ig in range(1, it):
        val = F_L3(mp.radians(it), mp.radians(ig))
        if val < best[0]: best = (val, (it, ig))
out['grid1deg_min'] = (mp.nstr(best[0], 10), best[1])
print('1-degree grid minimum (gamma<theta strictly):', mp.nstr(best[0], 10), 'at', best[1], '(tex: 4.5709 at (58,57))')
# limit gamma -> theta: F_L3(theta, theta) = (3 + 3c + 2s)/(c+s) = f_{3,2,3}(theta); minimise
lim = lambda t: F_L3(t, t)
tmin = mp.findroot(lambda t: mp.diff(lim, t), mp.radians(58.6))
out['limit_gamma_to_theta_min'] = (mp.nstr(lim(tmin), 15), mp.nstr(mp.degrees(tmin), 10))
print('boundary gamma=theta: min of F_L3(theta,theta) =', mp.nstr(lim(tmin), 15), 'at theta =', mp.nstr(mp.degrees(tmin), 8), 'deg;  5/2+sqrt(17)/2 =', mp.nstr(mp.mpf(5) / 2 + mp.sqrt(17) / 2, 15))
# is F_L3 increasing in (theta - gamma) near the boundary at that theta?  values at gamma = theta - eps
for eps in ('1e-1', '1e-2', '1e-3', '1e-4'):
    e = mp.mpf(eps)
    print(f'  F_L3(theta*, theta*-{eps}) =', mp.nstr(F_L3(tmin, tmin - e), 12))
# fine local search in the interior for a value below the boundary limit
bestin = (mp.mpf(100), None)
for it in range(500, 700):
    t = mp.radians(mp.mpf(it) / 10)
    for k in range(1, 60):
        g = t - mp.radians(mp.mpf(k) / 20)
        if g <= 0: continue
        val = F_L3(t, g)
        if val < bestin[0]: bestin = (val, (it / 10, mp.nstr(mp.degrees(g), 8)))
out['fine_interior_min'] = (mp.nstr(bestin[0], 12), bestin[1])
print('fine interior search (theta 50..70 by 0.1, theta-gamma 0.05..3 deg):', mp.nstr(bestin[0], 12), 'at', bestin[1])
inf_domain = min(bestin[0], lim(tmin))
out['infimum_over_domain'] = mp.nstr(inf_domain, 15)
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs'), exist_ok=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs', 'words_check.json'), 'w'), indent=1)
ok = worstC < mp.mpf(10) ** -40 and worstL < mp.mpf(10) ** -40
print('RESULT', 'OK' if ok else 'FAIL')
sys.exit(0 if ok else 1)
