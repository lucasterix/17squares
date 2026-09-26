"""PRIMARY branch and bound for the Cantrell double-arch open type (g4b-l3-cantrell), reusing the node test of
phase2/S4/s42-burns (rig.py, flp.py copied verbatim; certify_root imported from the verbatim copy bb_s42_orig.py).

Domain (tex Theorem 'open Cantrell arch'): tilts tau_R = 90 - a (a = phi_13), tau_L = b (b = phi_14) in [TAU_LO, TAU_HI],
square slabs of SLAB degrees, indices i (tau_R slab) <= j (tau_L slab) only (mirror symmetry, tex Lemma 'mirror');
root box: a in [90 - (TAU_LO + (i+1) SLAB), 90 - (TAU_LO + i SLAB)], b in [TAU_LO + j SLAB, TAU_LO + (j+1) SLAB];
deviations (r15, r16, d9, d3, d1, d4, d10) in [-w, w] (w = geom.W_DEG), orthant pre-split:
orthant index o: bit (6-t) of o is the sign of deviation parameter t (1: [0, w], 0: [-w, 0]).
Target: bound > U_HI + MU_P (U_HI = 4675530093604551/10^15 >= U, MU_P = 2e-5).
Certificate: one JSON line per root {"sub","i","j","a0","b0","slab","orth","w","target","status","stats","tree"}
(tree format of S4.2's bb.py: pre-order, entry = [split parameter index or -1, [[branch, [basis rows], bound], ...]]).
Usage: bb_arch.py out.jsonl TAU_LO TAU_HI SLAB [--orths list] [--maxnodes N] [--pairs i:j,...]"""
import sys, json, math, time, argparse
from fractions import Fraction as F
sys.path.insert(0, '.')
import geom, flp, rig
from bb_s42_orig import certify_root, U_HI, MU_P

DEV = ('r15', 'r16', 'd9', 'd3', 'd1', 'd4', 'd10')


def root_box(tlo, slab, i, j, orth, w):
    lo = {'a': 90 - (tlo + (i + 1) * slab), 'b': tlo + j * slab}
    hi = {'a': 90 - (tlo + i * slab), 'b': tlo + (j + 1) * slab}
    for t, nm in enumerate(DEV):
        bit = (orth >> (len(DEV) - 1 - t)) & 1
        lo[nm], hi[nm] = (F(0), w) if bit else (-w, F(0))
    return lo, hi


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('tlo'); ap.add_argument('thi'); ap.add_argument('slab')
    ap.add_argument('--orths', default=None)
    ap.add_argument('--pairs', default=None)
    ap.add_argument('--maxnodes', type=int, default=20000)
    a = ap.parse_args()
    tlo, thi, slab = F(a.tlo), F(a.thi), F(a.slab)
    w = geom.W_DEG
    target = U_HI + MU_P
    ns = int((thi - tlo) / slab)
    if a.pairs:
        pairs = [tuple(int(x) for x in p.split(':')) for p in a.pairs.split(',')]
    else:
        pairs = [(i, j) for i in range(ns) for j in range(i, ns)]
    orths = [int(x) for x in a.orths.split(',')] if a.orths else list(range(2 ** len(DEV)))
    done = set()
    try:
        for line in open(a.out):
            d = json.loads(line)
            done.add((d['i'], d['j'], d['orth']))
    except FileNotFoundError:
        pass
    t0 = time.process_time()
    tot = dict(roots=0, nodes=0, leaves=0, tests=0, lps=0, fail=0)
    with open(a.out, 'a') as fo:
        for (i, j) in pairs:
            for o in orths:
                if (i, j, o) in done:
                    continue
                lo, hi = root_box(tlo, slab, i, j, o, w)
                t1 = time.process_time()
                status, tree, st = certify_root('arch', lo, hi, target, a.maxnodes)
                st['cpu_s'] = time.process_time() - t1
                rec = dict(sub='arch', i=i, j=j, a0=str(lo['a']), b0=str(lo['b']), slab=str(slab), orth=o, w=str(w),
                           target=str(target), status=status, stats=st, tree=tree)
                fo.write(json.dumps(rec) + '\n'); fo.flush()
                tot['roots'] += 1
                for k in ('nodes', 'leaves', 'tests', 'lps'):
                    tot[k] += st[k]
                if status != 'ok':
                    tot['fail'] += 1
                    print('ROOT FAIL', i, j, o, status, {k: v for k, v in st.items() if k != 'tree'}, flush=True)
            print('pair (%d,%d) done: roots %d nodes %d leaves %d tests %d lps %d fail %d cpu %.0f s' % (
                i, j, tot['roots'], tot['nodes'], tot['leaves'], tot['tests'], tot['lps'], tot['fail'],
                time.process_time() - t0), flush=True)
    print('TOTAL', json.dumps(tot), 'cpu %.1f' % (time.process_time() - t0), flush=True)


if __name__ == '__main__':
    main()
