# DISCOVERY ONLY (floats): tail-squeeze margin for the master's F-rows
import json, math
d = json.load(open('../../../../../../research/master/reflected-probes-20260922/four_tilted_certificate.json'))
V = 4.6756
for r in d['certificates']:
    H = float(eval(r['H'])); R = V - 4*H; S = float(eval(r['S'])); b = float(eval(r['b']))
    cmin = float(eval(r['cmin'])); cmax = float(eval(r['cmax']))
    beta = math.radians(float(eval(r['beta_degrees']))); cb, sb = math.cos(beta), math.sin(beta); wb = cb+sb
    r3max = V - cmin - 3*S; dmin = V - 2*cmax - 3*S
    phi = (wb - r3max)/(cb*sb)
    Ymin = min(1, phi, R + dmin/(cb*sb))
    rho = V - 3*H - Ymin
    if 3*H + 1 + Ymin <= V: print(r['name'], 'no squeeze (P chord can be >=1)'); continue
    ustar = wb/2 - rho*cb*sb
    span = 2*cmax + 6*S - V
    print(r['name'], 'delta', r['delta'], r['delta_unit'], 'beta', r['beta_degrees'], 'H', H,
          'r3max %.5f Ymin %.5f u* %.5f  margin 2b-(span-2u*) = %.5f' % (r3max, Ymin, ustar, 2*b - (span - 2*ustar)))
