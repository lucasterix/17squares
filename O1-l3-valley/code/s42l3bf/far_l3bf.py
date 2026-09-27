"""BISECTOR (branch-free) FAR variant (attempt 3): geometry s42l3bf/geom.py; root = 1-degree cell x FULL window box (no
orthant split at all, orth = -1); certificate lines carry variant="bisector".
Original docstring: PRIMARY branch and bound for the L3 pocket-network open type, FAR/FAMILY variant (restarted attempt, 26.09. 23:30):
roots = (t, g) slab pairs of SLAB degrees x the FULL window box (no orthant pre-split; as S4.2's 'pocketfar').
Domain: t = phi_6 in [T_LO + k SLAB, T_LO + (k+1) SLAB], g = phi_5 in [G_LO + l SLAB, G_LO + (l+1) SLAB],
0 <= k < NT, 0 <= l < NG; deviations (r0, r1, r4, r3, r2, d8, d11, d13, d14, d16) in [-w, w].  Target U_HI + 2e-5.
Certificate line: {"sub","t0","g0","k","l","slab","orth":-1,"w","target","status","stats","tree"}.
Usage: far_l3.py out.jsonl T_LO G_LO SLAB NT NG [--cells k:l,...] [--maxnodes N]"""
import sys, json, time, argparse
from fractions import Fraction as F
sys.path.insert(0, '.')
import geom, flp, rig
from bb_s42_orig import certify_root, U_HI, MU_P
DEV = geom.SUB['l3h']['params'][2:]


def root_box(t0, g0, s, w):
    lo = {'t': t0, 'g': g0}; hi = {'t': t0 + s, 'g': g0 + s}
    for nm in DEV:
        lo[nm], hi[nm] = -w, w
    return lo, hi


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out'); ap.add_argument('tlo'); ap.add_argument('glo'); ap.add_argument('slab')
    ap.add_argument('nt', type=int); ap.add_argument('ng', type=int)
    ap.add_argument('--cells', default=None)
    ap.add_argument('--maxnodes', type=int, default=20000)
    a = ap.parse_args()
    tlo, glo, s = F(a.tlo), F(a.glo), F(a.slab)
    w = geom.W_DEG
    target = U_HI + MU_P
    if a.cells:
        cells = [tuple(int(x) for x in c.split(':')) for c in a.cells.split(',')]
    else:
        cells = [(k, l) for k in range(a.nt) for l in range(a.ng)]
    done = set()
    try:
        for line in open(a.out):
            d = json.loads(line)
            done.add((d['k'], d['l']))
    except FileNotFoundError:
        pass
    c0 = time.process_time()
    tot = dict(roots=0, nodes=0, leaves=0, tests=0, lps=0, fail=0)
    with open(a.out, 'a') as fo:
        for (k, l) in cells:
            if (k, l) in done:
                continue
            t0, g0 = tlo + k * s, glo + l * s
            lo, hi = root_box(t0, g0, s, w)
            c1 = time.process_time()
            status, tree, st = certify_root('l3h', lo, hi, target, a.maxnodes)
            st['cpu_s'] = time.process_time() - c1
            fo.write(json.dumps(dict(sub='l3h', variant='bisector', t0=str(t0), g0=str(g0), k=k, l=l, slab=str(s), orth=-1, w=str(w),
                                     target=str(target), status=status, stats=st, tree=tree)) + '\n'); fo.flush()
            tot['roots'] += 1
            for kk in ('nodes', 'leaves', 'tests', 'lps'):
                tot[kk] += st[kk]
            if status != 'ok':
                tot['fail'] += 1
            print('cell (%d,%d) t [%s,%s] g [%s,%s]: %s nodes %d cpu %.1f s | total roots %d nodes %d fail %d cpu %.0f s' % (
                k, l, float(t0), float(t0 + s), float(g0), float(g0 + s), status, st['nodes'], st['cpu_s'],
                tot['roots'], tot['nodes'], tot['fail'], time.process_time() - c0), flush=True)
    print('TOTAL', json.dumps(tot), 'cpu %.1f' % (time.process_time() - c0), flush=True)


if __name__ == '__main__':
    main()
