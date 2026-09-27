"""BRANCH-FREE PRIMARY (attempt 3): geometry s42l3bf/geom.py (bisector rows, no branches); orthant pre-split ONLY over the
five frame tilts (2^5 = 32 roots per slab pair), relative block angles r0,r1,r4,r3,r2 in the full [-w, w].
Original: PRIMARY branch and bound for the L3 pocket-network open type (g4b-l3-cantrell), node test of S4.2 (verbatim copy).
Domain: hub angle t = phi_6 in [T_LO, T_LO + S], pocket angle g = phi_5 in [G_LO, G_LO + S] (one slab pair),
deviations (r0, r1, r4, r3, r2, d8, d11, d13, d14, d16) in [-w, w], orthant pre-split (bit (9-k) = sign of param k).
Target U_HI + 2e-5.  Certificate line: {"sub","t0","g0","slab","orth","w","target","status","stats","tree"}.
Usage: bb_l3prod.py out.jsonl T_LO G_LO SLAB [--orths list]"""
import sys, json, time, argparse
from fractions import Fraction as F
sys.path.insert(0, '.')
import geom, flp, rig
from bb_s42_orig import certify_root, U_HI, MU_P
DEV = geom.SUB['l3h']['params'][2:]


REL = ('r0', 'r1', 'r4', 'r3', 'r2')
FRM = ('d8', 'd11', 'd13', 'd14', 'd16')
assert tuple(DEV) == REL + FRM


def root_box(t0, g0, s, o, w):
    lo = {'t': t0, 'g': g0}; hi = {'t': t0 + s, 'g': g0 + s}
    for nm in REL:
        lo[nm], hi[nm] = -w, w
    for k, nm in enumerate(FRM):
        bit = (o >> (len(FRM) - 1 - k)) & 1
        lo[nm], hi[nm] = (F(0), w) if bit else (-w, F(0))
    return lo, hi


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out'); ap.add_argument('t0'); ap.add_argument('g0'); ap.add_argument('slab')
    ap.add_argument('--orths', default=None)
    ap.add_argument('--maxnodes', type=int, default=20000)
    a = ap.parse_args()
    t0, g0, s = F(a.t0), F(a.g0), F(a.slab)
    w = geom.W_DEG
    target = U_HI + MU_P
    orths = [int(x) for x in a.orths.split(',')] if a.orths else list(range(2 ** len(FRM)))
    done = set()
    try:
        for line in open(a.out):
            dd = json.loads(line); done.add((dd['t0'], dd['g0'], dd['orth']))
    except FileNotFoundError:
        pass
    c0 = time.process_time()
    tot = dict(roots=0, nodes=0, leaves=0, tests=0, lps=0, fail=0)
    with open(a.out, 'a') as fo:
        for o in orths:
            if (str(t0), str(g0), o) in done:
                continue
            lo, hi = root_box(t0, g0, s, o, w)
            c1 = time.process_time()
            status, tree, st = certify_root('l3h', lo, hi, target, a.maxnodes)
            st['cpu_s'] = time.process_time() - c1
            fo.write(json.dumps(dict(sub='l3h', variant='bisector', t0=str(t0), g0=str(g0), slab=str(s), orth=o, w=str(w), target=str(target),
                                     status=status, stats=st, tree=tree)) + '\n'); fo.flush()
            tot['roots'] += 1
            for k in ('nodes', 'leaves', 'tests', 'lps'):
                tot[k] += st[k]
            if status != 'ok':
                tot['fail'] += 1
                print('ROOT FAIL', o, status, flush=True)
            if tot['roots'] % 8 == 0:
                print('roots %d nodes %d leaves %d fail %d cpu %.0f s' % (tot['roots'], tot['nodes'], tot['leaves'], tot['fail'],
                                                                          time.process_time() - c0), flush=True)
    print('TOTAL', json.dumps(tot), 'cpu %.1f' % (time.process_time() - c0), flush=True)


if __name__ == '__main__':
    main()
