"""Build the checker input: header (U_loc, reference vector) + tile records (claim flag = primary verdict)."""
import sys, json
from fractions import Fraction as F
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/experiments/e1-pocket-pilot/code')
import loc
from testloc import refvec
src, dst = sys.argv[1], sys.argv[2]
ref = refvec()
with open(dst, 'w') as fo:
    fo.write(json.dumps(dict(kind='header', uloc=str(loc.ULOC_Q), ref=[str(v) for v in ref], model='S1.6 full',
                             note='tiles: tree-coordinate boxes (degrees); rounds: primary W chain (informational)')) + '\n')
    for l in open(src):
        r = json.loads(l)
        ok = r['empty'] or (r['core'] is not None and F(r['core']) < F(3, 100) - F(1, 10**6))
        r['claim'] = bool(ok)
        fo.write(json.dumps(r) + '\n')
