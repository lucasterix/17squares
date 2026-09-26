"""compare primary (arb) and checker (C++) node bounds on the same (box, branch, basis)."""
import sys, json, subprocess, os
from fractions import Fraction as F
sys.path.insert(0, '.')
import geom, rig, bb
fn = sys.argv[1]; nmax = int(sys.argv[2]) if len(sys.argv) > 2 else 5
U = 4.675530093604551
cnt = 0
for line in open(fn):
    d = json.loads(line)
    sub = d['sub']; params = geom.SUB[sub]['params']
    lo, hi = bb.root_box(sub, d['slab'], d['orth'])
    # walk tree, collect boxes
    stack = [(lo, hi)]
    pos = 0
    def rec(lo, hi):
        global pos, cnt
        e = d['tree'][pos]; pos += 1
        for c in e[1]:
            if cnt >= nmax: return
            bi, basis = c[0], c[1]
            ok, info = rig.node_test(sub, geom.branch_of_index(sub, bi), basis, lo, hi, F(4))
            args = ['../checker/check', '--single', sub, str(bi)]
            for nm in params:
                args += [repr(float(lo[nm])), repr(float(hi[nm]))]
            args += ['--'] + basis
            p = subprocess.run(args, capture_output=True, text=True, env=dict(os.environ, S42_DEBUG='1'))
            print('slab %d orth %d node %d br %d: primary g0=%.12f loss=%.3e pen=%.3e tot-U=%.3e | checker %s %s' % (
                d['slab'], d['orth'], pos - 1, bi, info['g0'], info['loss'], info['pen'], info['tot_lo'] - U,
                p.stderr.strip().replace('debug: ', ''), p.stdout.strip()))
            cnt += 1
        if e[0] >= 0:
            nm = params[e[0]]; mid = (lo[nm] + hi[nm])/2
            hi1 = dict(hi); hi1[nm] = mid; lo2 = dict(lo); lo2[nm] = mid
            rec(lo, hi1); rec(lo2, hi)
    rec(lo, hi)
    if cnt >= nmax: break
