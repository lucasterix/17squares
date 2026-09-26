import sys, json, subprocess, os
from fractions import Fraction as F
sys.path.insert(0, '.')
import geom, rig, bb
from flint import arb, arb_mat
d = json.loads(open('../runs/test_pocket21.jsonl').readline())
sub = 'pocket'; params = geom.SUB[sub]['params']
lo, hi = bb.root_box(sub, d['slab'], d['orth'])
# node 2 = first child of root? reconstruct: root split param
e0 = d['tree'][0]; nm = params[e0[0]]; mid = (lo[nm] + hi[nm])/2
hi1 = dict(hi); hi1[nm] = mid
e1 = d['tree'][1]; print('node1 split', e1[0])
nm1 = params[e1[0]]; mid1 = (lo[nm1] + hi1[nm1])/2; hi2 = dict(hi1); hi2[nm1] = mid1
c = d['tree'][2][1][0]; bi, basis = c[0], c[1]
print('branch', bi, basis)
# instrument: copy of node_test internals
import rig as R
ok, info = R.node_test(sub, geom.branch_of_index(sub, bi), basis, lo, hi2, F(4))
print('primary tot-U', info['tot_lo'] - 4.675530093604551, 'negrows', info['negrows'])
args = ['../checker/check', '--single', sub, str(bi)]
for nm in params:
    args += [repr(float(lo[nm])), repr(float(hi2[nm]))]
args += ['--'] + basis
p = subprocess.run(args, capture_output=True, text=True, env=dict(os.environ, S42_DEBUG='2'))
print(p.stderr); print(p.stdout)
