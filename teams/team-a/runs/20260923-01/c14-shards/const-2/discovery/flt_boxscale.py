"""DISCOVERY ONLY: does a failing open box of a pair job certify when shrunk around its centre?"""
import json, sys, os, time
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import c14x_tile as TT
job, si, regs, sg = sys.argv[1], int(sys.argv[2]), [tuple(r) for r in json.loads(sys.argv[3])], json.loads(sys.argv[4])
k = int(sys.argv[5]) if len(sys.argv) > 5 else 0
u = {r['job']: r for r in json.load(open(os.path.join(os.path.dirname(__file__), '../../../c14-struct-decide/certs/pairs_summary.json')))}
st = TT.load_structures()[si]
b = u[job]['open'][k]
box = [(F(x[0]), F(x[1])) for x in b[:2]]
mid = [(a + c) / 2 for a, c in box]
print('box', [(float(a), float(c)) for a, c in box])
for sh in (1, 4, 16, 64, 256, 4096):
    hw = [(c - a) / 2 / sh for a, c in box]
    bb = [(max(mid[i] - hw[i], F(1, 128)), mid[i] + hw[i], sg[i]) for i in range(2)]
    t0 = time.time()
    res = [TT.solve_box(st, regs, bb, 20000, zd)[0] for zd in (1, 4)]
    print('shrink', sh, res, round(time.time() - t0, 1))
