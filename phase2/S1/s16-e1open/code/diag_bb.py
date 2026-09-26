"""diagnose: root node of a pocket box: per branch, full vs sub-model test details."""
import math, sys
from fractions import Fraction as F
import numpy as np
import word, flp, rig, bb, e1data
th0 = F(501950410202322, 10**13); p70 = F(366237863834466, 10**13)
T = bb.U_HI + F(1, 10**5)
w = F(sys.argv[1]) if len(sys.argv) > 1 else F(1, 10)
dth = F(sys.argv[2]) if len(sys.argv) > 2 else F(1, 2)
lo, hi = bb.box('full', (th0-F(5,2), th0-F(5,2)+dth), (p70-F(1,2), p70-F(1,2)+dth), w, {'r313':1,'r48':1})
M = rig.spec('full')
p0 = {k: 0.0 for k in word.PARAMS}
for nm in M['params']: p0[nm] = math.radians(float((lo[nm]+hi[nm])/2))
for bi, br in enumerate(bb.branch_list('full')[:2]):
    res = flp.lp_at(br, p0, links=M['links'], squares=M['squares'], merge=M['merge'])
    qs = bb.support_squares(res, M)
    sub = rig.submodel(M, qs)
    rs = flp.lp_at(br, p0, links=sub['links'], squares=sub['squares'], merge=sub['merge'])
    print('branch', bi, 'full LP-U %.6f sub LP-U %.6f  sub squares %s' % (res['value']-e1data.U, rs['value']-e1data.U, sorted(qs)))
    for used, r in ((M, res), (sub, rs)):
        rows = flp.pick_basis(r['A'], r['r'], r)
        basis = [r['names'][i] for i in rows]
        zero = [basis[t] for t, i in enumerate(rows) if abs(r['lam'][i]) < 1e-9]
        ok, info = rig.node_test(used, br, basis, lo, hi, T)
        print('  %s n=%d ok=%s gs0-T %.2e loss %.2e vpart %.2e pen %.2e' % ('full' if used is M else 'sub', len(basis), ok,
              info['gs0']-float(T), info['loss'], info['vpart'], info['pen']))
        lk = sorted(zip(M['params'], info['loss_k']), key=lambda t: -t[1])[:6]
        print('    loss_k:', ' '.join('%s:%.1e' % t for t in lk))
        print('    neg rows:', ' '.join('%s:%.1e' % t for t in info['negrows'][:10]))
        print('    zero-dual basis rows:', zero)
print('--- per-parameter score (loss + penalty share) for sub-model, branch 0, and effect of shrinking th/p7 box')
br = bb.branch_list('full')[0]
for dth in [F(1,2), F(1,8), F(1,32)]:
    lo, hi = bb.box('full', (th0-F(5,2), th0-F(5,2)+dth), (p70-F(1,2), p70-F(1,2)+dth), w, {'r313':1,'r48':1})
    p0 = {k: 0.0 for k in word.PARAMS}
    for nm in M['params']: p0[nm] = math.radians(float((lo[nm]+hi[nm])/2))
    res = flp.lp_at(br, p0, links=M['links'], squares=M['squares'], merge=M['merge'])
    sub = rig.submodel(M, bb.support_squares(res, M))
    rs = flp.lp_at(br, p0, links=sub['links'], squares=sub['squares'], merge=sub['merge'])
    rows = flp.pick_basis(rs['A'], rs['r'], rs); basis = [rs['names'][i] for i in rows]
    ok, info = rig.node_test(sub, br, basis, lo, hi, T)
    sc = sorted(zip(M['params'], info['score']), key=lambda t: -t[1])
    print('dth %s: ok=%s gs0-T %.2e loss %.2e pen %.2e | score %s' % (dth, ok, info['gs0']-float(T), info['loss'], info['pen'], ' '.join('%s:%.1e' % t for t in sc[:8])))
