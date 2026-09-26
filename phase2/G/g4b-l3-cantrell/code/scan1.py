"""First scans (FLOAT): Cantrell G(tau) vs max(F_C, H_C); G(tR,tL); 45-group rotation. L3 G(theta,gamma) vs F_L3."""
import sys, math, json, time
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code')
from words import *
import numpy as np
from scipy.optimize import minimize_scalar

t0 = time.time()
out = {}
print('--- Cantrell: common tilt tau (13-16), 45-group at 45, axis at 0')
rows = []
for tau in [5, 10, 15, 20, 25, 28, 30, 32, 33, 34, 35, 36, 36.5, 37.046, 37.5, 38, 39, 40, 42, 44, 44.9]:
    g = C_WORD.G(c_angles(tau, tau))
    fc = F_C(90 - tau)
    hc = H_C(tau)
    rows.append((tau, g, fc, hc))
    print('tau=%7.3f G=%.9f F_C=%.9f H_C=%.9f max=%.9f G-max=%.1e' % (tau, g, fc, hc, max(fc, hc), g - max(fc, hc)))
out['c_tau'] = rows
r = minimize_scalar(lambda t: H_C(t), bounds=(0, 90), method='bounded', options=dict(xatol=1e-10))
print('min H_C on [0,90]: %.12f at tau=%.6f deg; H_C(0)=%.6f H_C(90)=%.6f' % (r.fun, r.x, H_C(0), H_C(90)))
out['HC_min'] = (r.fun, r.x)
r2 = minimize_scalar(lambda t: -F_C(90 - t) if False else F_C(90 - t), bounds=(0.001, 45), method='bounded')
print('min F_C over tau in (0,45]: %.9f at tau=%.4f; F_C=U at tau:' % (r2.fun, r2.x))
from scipy.optimize import brentq
tU = brentq(lambda t: F_C(90 - t) - U, 30, 44.9)
print('   tau_U(F_C)=%.6f deg (margin to Cantrell %.4f deg)' % (tU, tU - C_TAU))
out['FC_U'] = tU
print('--- Cantrell: tR != tL grid (G, H_C-mechanism only via full G)')
grid = []
for tR in [30, 33, 35, 37.046, 39, 41, 44]:
    line = []
    for tL in [30, 33, 35, 37.046, 39, 41, 44]:
        line.append(C_WORD.G(c_angles(tR, tL)))
    grid.append(line)
    print('tR=%6.3f ' % tR + ' '.join('%.5f' % v for v in line))
out['c_grid'] = grid
print('--- Cantrell: 45-group rotated by d45 (common), tau at data')
for d in [-3, -1, -0.3, 0, 0.3, 1, 3]:
    print('d45=%5.2f G=%.9f' % (d, C_WORD.G(c_angles(d45=d))))
print('--- L3: G(theta,gamma) vs F_L3')
rowsL = []
for th in [47, 48.5, 49.594, 50.5, 52]:
    for ga in [34, 35.5, 36.139, 37, 38.5]:
        g = L3_WORD.G(l3_angles(th, ga))
        f = F_L3(th, ga)
        rowsL.append((th, ga, g, f))
        print('th=%7.3f ga=%7.3f G=%.9f F_L3=%.9f G-F=%.1e' % (th, ga, g, f, g - f))
out['l3_grid'] = rowsL
json.dump(out, open(DIR + '/runs/scan1.json', 'w'), indent=1)
print('time %.1fs' % (time.time() - t0))
