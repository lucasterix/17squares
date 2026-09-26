"""Diagnostic (not part of the proof): compare the producer's Hessian box bounds (hess_bounds_<r>.json) with the
independent checker's own bounds, entry by entry, at r = 1/100 and 1/125."""
import json, sys, os
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'check_a2.py')).read()
ns = {'__file__': os.path.join(HERE, 'check_a2.py'), '__name__': 'check_a2_lib'}
exec(compile(src[:src.index('if __name__ == "__main__":')], 'check_a2_lib', 'exec'), ns)
for r in (Fraction(1, 100), Fraction(1, 125)):
    own = ns['own_hess_bounds'](r)
    HB = json.load(open(os.path.join(HERE, 'hess_bounds_%d_%d.json' % (r.numerator, r.denominator))))
    VI = ns['VI']
    diffs = []
    for lab, (d, Ksum) in own.items():
        prod = HB['rows'][lab]
        pent = {}
        for va, vb, bd in prod['entries']:
            a = (int(va.split(':')[0]), va.split(':')[1]); b = (int(vb.split(':')[0]), vb.split(':')[1])
            ka, kb = VI[a], VI[b]
            pent[(min(ka, kb), max(ka, kb))] = Fraction(bd)
        for key in set(d) | set(pent):
            o = d.get(key, Fraction(0)); p = pent.get(key, Fraction(0))
            diffs.append((float(o - p), lab, key, float(o), float(p)))
        diffs.append((float(Ksum - Fraction(prod['K'])), lab, 'K', float(Ksum), float(Fraction(prod['K']))))
    diffs.sort(key=lambda t: -t[0])
    print('r =', r, ': largest (checker - producer)')
    for w in diffs[:6]:
        print('   %+.3e  %s %s checker %.9f producer %.9f' % w)
    print('   most negative:')
    for w in diffs[-3:]:
        print('   %+.3e  %s %s checker %.9f producer %.9f' % w)
