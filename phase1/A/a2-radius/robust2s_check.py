"""Robustness diagnostic for the TWO-SIDED certificates (uses the independent checker's code): replay every class with
the checker's own signed Hessian enclosures WIDENED by 1% of max(|lo|,|hi|) on both sides (still valid enclosures).
Exit 0 iff all 32 classes succeed."""
import json, os, sys, math
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'check_a2.py')).read()
ns = {'__file__': os.path.join(HERE, 'check_a2.py'), '__name__': 'check_a2_lib'}
exec(compile(src[:src.index('if __name__ == "__main__":')], 'check_a2_lib', 'exec'), ns)
allok_all = True
for fn in ('bootstrap_2s_eps6741_1000000_d1_125.json', 'bootstrap_2s_eps6_1000_d1_100.json'):
    d = json.load(open(os.path.join(HERE, fn)))
    r = Fraction(d['r_cap'])
    ns['_HS'].pop(r, None)
    HS = ns['own_signed_bounds'](r)
    W = Fraction(1, 100)
    for lab, dd in HS.items():
        for key, (lo, hi) in list(dd.items()):
            m = max(abs(lo), abs(hi)) * W
            dd[key] = (lo - m, hi + m)
    worst, allok = 0.0, True
    for C in d['classes']:
        ok, mb, sw = ns['replay_class2'](C, Fraction(d['delta_max']), Fraction(d['eps']), r)
        worst = max(worst, mb); allok &= ok
        print('%s class %2d: %s max beta %.6f sweeps %d' % (fn, C['index'], ok, mb, sw), flush=True)
    print('%s: signed Hessian enclosures widened by 1%%: all ok %s, worst max beta %.6f' % (fn, allok, worst), flush=True)
    allok_all &= allok
sys.exit(0 if allok_all else 1)
