"""M2 pocket sub-word S2 = {15,3,8,0,14 (chain), 4, 16, 11}: closed form F2(b, a) (hand derivation, see tex) versus the
word LP (cells off, exact pattern), and the exact-pattern profiles of F, F2 and the full-word LP (FLOAT).
a = angle of square 4 reduced to (0, pi/2) (a = 47.987 deg at M2), n = u_{a + pi/2} = (-sin a, cos a).
Derivation (hypotheses 15 <_x 3, 3 <_u 8 <_u 0 <_u 14, 11 <_y 16, 16 <_n 4 <_n 3; containment):
  L (c + s + s tan a) >= 5/2 + c + s + (c + s tan a)(1 + (c+s)/2)
                          + (s / cos a) ( sin a / 2 + 3 cos a / 2 + (sin a + cos a)/2 + 1 + om(b - a)/2 ).
Writes runs/m2_pocket.json."""
import sys, json, math
import numpy as np
import sympy as sp
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/code')
from m2word import *

A_M2 = (A4M2 + math.pi / 2)   # 47.987 deg


def F2(b, a):
    c, s = math.cos(b), math.sin(b)
    ta = math.tan(a)
    num = 2.5 + c + s + (c + s * ta) * (1 + (c + s) / 2) + (s / math.cos(a)) * (
        math.sin(a) / 2 + 1.5 * math.cos(a) + (math.sin(a) + math.cos(a)) / 2 + 1 + om(b - a) / 2)
    return num / (c + s + s * ta)


S2_LINKS = LINKS_H[:4] + [l for l in LINKS_P if l[0] in ('P1', 'P4', 'P5')]
S2_SQ = [15, 3, 8, 0, 14, 4, 16, 11]

if __name__ == '__main__':
    out = dict(check=[], profile=[])
    for (bd, ad) in ((40.5007603, 47.9874650), (39.0, 47.9874650), (42.0, 45.0), (37.0, 50.0), (40.5007603, 44.0)):
        b, a = bd * D2R, ad * D2R
        ang = m2_angles(b, a - math.pi / 2)
        lp = G(ang, S2_LINKS, S2_SQ, cells=False)
        out['check'].append(dict(b=bd, a=ad, F2=F2(b, a), LP=lp))
        print('b=%.4f a=%.4f  F2=%.12f  LP=%.12f  diff=%.1e' % (bd, ad, F2(b, a), lp, F2(b, a) - lp))
    # derivatives at M2
    b0, a0 = BM2, A_M2
    e = 1e-6
    dFb = (F_chain(b0 + e) - F_chain(b0 - e)) / (2 * e)
    d2b = (F2(b0 + e, a0) - F2(b0 - e, a0)) / (2 * e)
    d2a = (F2(b0, a0 + e) - F2(b0, a0 - e)) / (2 * e)
    print('at M2: F=%.12f F2=%.12f  dF/db=%+.5f  dF2/db=%+.5f  dF2/da=%+.5f (per rad)' % (F_chain(b0), F2(b0, a0), dFb, d2b, d2a))
    out.update(dFdb=dFb, dF2db=d2b, dF2da=d2a)
    # sympy simplification of F2
    bb, aa = sp.symbols('b a', positive=True)
    c, s = sp.cos(bb), sp.sin(bb)
    omx = sp.cos(bb - aa) + sp.sin(aa - bb)   # om(b-a) = |cos(b-a)| + |sin(b-a)| with b < a < b + pi/2
    num = sp.Rational(5, 2) + c + s + (c + s * sp.tan(aa)) * (1 + (c + s) / 2) + (s / sp.cos(aa)) * (
        sp.sin(aa) / 2 + sp.Rational(3, 2) * sp.cos(aa) + (sp.sin(aa) + sp.cos(aa)) / 2 + 1 + omx / 2)
    F2s = sp.simplify(sp.trigsimp(num * sp.cos(aa)) / sp.simplify((c + s + s * sp.tan(aa)) * sp.cos(aa)))
    print('F2 (b < a < b + pi/2) =', F2s)
    out['F2_sympy'] = str(F2s)
    json.dump(out, open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/runs/m2_pocket.json', 'w'), indent=1)
