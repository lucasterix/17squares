"""Independent recomputation (own kernel) of the M5 conditions (N1)-(N5) of M5_THEOREM.tex for
all rows, with the producer's stored (a, b, E, Z_H, Z_R) (re-verified in adv_kernel).
kappa = cos(beta)^+ sin(beta)^+ >= cos b sin b; w(beta)^- used where a lower bound is needed.
Usage: python adv_m5_constants.py
"""
import json
from fractions import Fraction as F
import adv_kernel as AK

V = AK.V
tex = {'F1': ('0.93823', '0.46171', '0.01152'), 'F2': ('0.93765', '0.46162', '0.01136'),
       'F3': ('0.94158', '0.46223', '0.01215'), 'F4': ('0.94680', '0.46312', '0.01266'),
       'F5': ('0.95007', '0.46363', '0.01326'), 'F6': ('0.95356', '0.46393', '0.01379'),
       'F7': ('0.95340', '0.46304', '0.01307'), 'F8': ('0.95325', '0.46221', '0.01247'),
       'F9': ('0.95299', '0.46133', '0.01175'), 'F10': ('0.95274', '0.46050', '0.01116'),
       'F11': ('0.95230', '0.45956', '0.01035'), 'F12': ('0.95196', '0.45874', '0.00975'),
       'F13': ('0.94915', '0.45607', '0.01068')}
allok = True
for nm in AK.ROWS:
    K = AK.row_constants(nm)
    H, R, S, b, cl, ch = K['H'], K['R'], K['S'], K['b'], K['c_lo'], K['c_hi']
    bcl, bch, bsl, bsh = AK.angle_enc(AK.ROW_CHOICES[nm][2], 'deg')
    kap = bch * bsh
    wbl = K['wb_lo']
    dm, dp = V - 2 * ch - 3 * S, V - 2 * cl - 3 * S
    rho3 = V - cl - 3 * S
    c = {}
    c['N1'] = 0 < dm and dp < S
    c['N2'] = 3 * S - dp >= 1
    c['N3'] = rho3 <= 1 and K['Pm'][0] > rho3 and K['Pp'][2] < cl + 3 * S and wbl > rho3
    Y = min(F(1), (wbl - rho3) / kap, R + dm / kap)
    c['N4'] = 3 * H + 1 + Y > V
    rest = V - 3 * H - Y
    c['rest>=0'] = rest >= 0
    us = wbl / 2 - rest * kap
    marg = 2 * b - (2 * ch + 6 * S - V - 2 * us)
    c['N5'] = marg > 0
    ty, tu, tm = (F(x) for x in tex[nm])
    c['tex table safe (Ymin>=, u*>=, margin>=)'] = Y >= ty and us >= tu and marg >= tm
    ok = all(c.values()); allok &= ok
    print(nm, 'OK' if ok else 'FAIL %s' % [k for k, v in c.items() if not v],
          'Ymin %.6f u* %.6f margin %.6f d in (%.5f, %.5f)' % (Y, us, marg, dm, dp))
print('M5 CONSTANTS', 'OK' if allok else 'FAIL')
