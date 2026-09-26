"""PRIMARY branch and bound (Route C) for S4.2, writing the certificate.

Domain (hard-coded here AND independently in the second checker):
  window  w_rel = w_fr = 1/10 degree;
  pocket: b in [45, 101/2] degrees, slabs of 1/4 degree, orthants of (r6, r7, r8, d3, d9, d13, d16);
  chain:  b in [101/2, 58] degrees, slabs of 1/4 degree, orthants of (r2, r3, d3, d6, d8).
  orthant index o: bit (K-2-t) of o is the sign of parameter t+1 (1: [0, w], 0: [-w, 0]).
Target: bound > U_HI + MU_P  (U_HI = 4675530093604551/10^15 >= U, MU_P = 2e-5).
Certificate: one JSON line per root: {"sub","slab","orth","status","tree"}, tree in pre-order,
  entry = [split parameter index or -1, [[branch index, [basis row names], primary bound (float, info)], ...]];
  the children of a split entry follow (lower half first); a branch certified at a node is
  certified for its whole subtree.
Usage: bb.py <pocket|chain> <out.jsonl> [slab_from slab_to] [--w W] [--target T] [--maxnodes N]"""
import sys, json, math, time, argparse
from fractions import Fraction as F
import numpy as np
sys.path.insert(0, '.')
import geom, flp, rig

D2R = math.pi/180
U_HI = F(4675530093604551, 10**15)
MU_P = F(2, 10**5)
W = F(1, 10)
import os as _os0
if _os0.environ.get('G4A_W'):
    W = F(_os0.environ['G4A_W'])   # g4a: window override for region-B runs (certificate records str(W))
BRANGE = {'pocket': (F(45), F(101, 2)), 'chain': (F(101, 2), F(58))}
SLAB = F(1, 4)
import os as _os
# overrides for the w = 3/20 runs only (the 0.1 production used the defaults above)
if _os.environ.get('S42_BRANGE_POCKET'):
    BRANGE['pocket'] = tuple(F(x) for x in _os.environ['S42_BRANGE_POCKET'].split(','))
if _os.environ.get('S42_BRANGE_CHAIN'):
    BRANGE['chain'] = tuple(F(x) for x in _os.environ['S42_BRANGE_CHAIN'].split(','))
if _os.environ.get('S42_SLAB'):
    SLAB = F(_os.environ['S42_SLAB'])
# far range (extension): roots = 1-degree b-slabs x the full window box (no orthant pre-split)
FAR = {'pocketfar': ('pocket', F(10), F(45)), 'chainfar': ('chain', F(58), F(80)), 'pocketfar2': ('pocket', F(57), F(80)),
       'pocketfar3': ('pocket', F(101, 2), F(103, 2)), 'pocketfar4': ('pocket', F(56), F(57)), 'pocketfar5': ('pocket', F(55), F(56))}  # g4a: far2/3/4 added (M2 hub [10,33], [38.5,39.5], [33,34] deg)
FARSLAB = F(1)
if _os0.environ.get('G4A_REGB'):
    _lo, _hi, _sl = (F(x) for x in _os0.environ['G4A_REGB'].split(','))
    FAR['regB'] = ('pocket', _lo, _hi)
    FARSLAB = _sl                  # g4a: slab of the region-B domain (only regB is run with this file)


def nslabs(sub):
    lo, hi = BRANGE[sub]
    return int((hi - lo)/SLAB)


def root_box(sub, slab, orth, w=W):
    params = geom.SUB[sub]['params']
    K = len(params)
    blo = BRANGE[sub][0] + slab*SLAB
    lo = {'b': blo}
    hi = {'b': blo + SLAB}
    for t, nm in enumerate(params[1:]):
        bit = (orth >> (K - 2 - t)) & 1
        lo[nm], hi[nm] = (F(0), w) if bit else (-w, F(0))
    return lo, hi


def certify_root(sub, lo, hi, target, max_nodes=20000, max_depth=48):
    params = geom.SUB[sub]['params']
    K = len(params)
    nb = 2**len(geom.SUB[sub]['pp'])
    tf = float(target)
    tree = []
    st = dict(nodes=0, leaves=0, tests=0, lps=0, reuse_ok=0, max_depth=0, min_tot=math.inf, min_lp=math.inf)
    stack = [(lo, hi, list(range(nb)), {}, 0)]
    while stack:
        lo_, hi_, pend, pbases, depth = stack.pop()
        st['nodes'] += 1
        st['max_depth'] = max(st['max_depth'], depth)
        if st['nodes'] > max_nodes:
            return 'cap', tree, st
        if depth > max_depth:
            return 'depth', tree, st
        entry = [-1, []]
        tree.append(entry)
        p0 = {nm: float((lo_[nm] + hi_[nm])/2)*D2R for nm in params}
        failing = []
        scores = np.zeros(K)
        for bi in pend:
            br = geom.branch_of_index(sub, bi)
            ok = False
            tried = []
            info = None
            if bi in pbases:
                basis = pbases[bi]
                ok, info = rig.node_test(sub, br, basis, lo_, hi_, target)
                st['tests'] += 1
                tried.append(tuple(basis))
                if ok:
                    st['reuse_ok'] += 1
            if not ok:
                res = flp.lp_at(sub, br, p0)
                st['lps'] += 1
                if res['value'] is None:
                    st['error'] = 'LP not optimal at %s branch %d: %s' % (p0, bi, res['status'])
                    return 'lperror', tree, st
                st['min_lp'] = min(st['min_lp'], res['value'])
                if res['value'] < tf:
                    st['below'] = dict(p0_deg={k: v/D2R for k, v in p0.items()}, branch=bi, value=res['value'])
                    return 'below', tree, st
                rows = flp.pick_basis(res['A'], res['r'], res)
                if rows is None:
                    st['error'] = 'no basis'
                    return 'nobasis', tree, st
                basis2 = [res['names'][i] for i in rows]
                if tuple(basis2) not in tried:
                    basis = basis2
                    ok, info = rig.node_test(sub, br, basis, lo_, hi_, target)
                    st['tests'] += 1
            if ok:
                entry[1].append([bi, list(basis), round(info['tot_lo'], 12)])
                st['min_tot'] = min(st['min_tot'], info['tot_lo'])
            else:
                failing.append((bi, list(basis)))
                if info is not None and 'score' in info:
                    scores += np.array(info['score'])
        if failing:
            if scores.max() <= 0:
                k = int(np.argmax([float(hi_[nm] - lo_[nm]) for nm in params]))
            else:
                k = int(np.argmax(scores))
            entry[0] = k
            nm = params[k]
            mid = (lo_[nm] + hi_[nm])/2
            lo2 = dict(lo_); lo2[nm] = mid
            hi1 = dict(hi_); hi1[nm] = mid
            fb = [b for b, _ in failing]
            pb = {b: bs for b, bs in failing}
            stack.append((lo2, hi_, fb, pb, depth + 1))     # upper child (processed second)
            stack.append((lo_, hi1, fb, pb, depth + 1))     # lower child (processed first)
        else:
            st['leaves'] += 1
    return 'ok', tree, st


def far_root_box(dom, slab, w=W):
    sub, blo, bhi = FAR[dom]
    params = geom.SUB[sub]['params']
    lo = {'b': blo + slab*FARSLAB}
    hi = {'b': blo + (slab + 1)*FARSLAB}
    for nm in params[1:]:
        lo[nm], hi[nm] = -w, w
    return lo, hi


def main_far(dom, outfn):
    sub, blo, bhi = FAR[dom]
    target = U_HI + MU_P
    ns = int((bhi - blo)/FARSLAB)
    t0 = time.process_time()
    tot = dict(roots=0, nodes=0, leaves=0, tests=0, lps=0, fail=0)
    with open(outfn, 'w') as fo:
        for slab in range(ns):
            lo, hi = far_root_box(dom, slab)
            t1 = time.process_time()
            status, tree, st = certify_root(sub, lo, hi, target, int(_os.environ.get('G4A_FAR_MAXNODES', '20000')))  # g4a: env cap
            st['cpu_s'] = time.process_time() - t1
            rec = dict(sub=sub, dom=dom, slab=slab, orth=-1, w=str(W), target=str(target), status=status, stats=st,
                       tree=tree)
            fo.write(json.dumps(rec) + '\n')
            fo.flush()
            tot['roots'] += 1
            for k in ('nodes', 'leaves', 'tests', 'lps'):
                tot[k] += st[k]
            if status != 'ok':
                tot['fail'] += 1
            print(dom, 'slab', slab, status, st['nodes'], 'nodes', flush=True)
    print('TOTAL', dom, json.dumps(tot), 'cpu %.1f' % (time.process_time() - t0), flush=True)


def main():
    if len(sys.argv) > 1 and sys.argv[1] in FAR:
        return main_far(sys.argv[1], sys.argv[2])
    ap = argparse.ArgumentParser()
    ap.add_argument('sub')
    ap.add_argument('out')
    ap.add_argument('slabs', nargs='*', type=int)
    ap.add_argument('--w', default='1/10')
    ap.add_argument('--target', default=None)
    ap.add_argument('--maxnodes', type=int, default=20000)
    ap.add_argument('--orths', default=None, help='comma list of orthant indices (default all)')
    a = ap.parse_args()
    sub = a.sub
    w = F(a.w)
    target = F(a.target) if a.target else U_HI + MU_P
    K = len(geom.SUB[sub]['params'])
    s0, s1 = (a.slabs[0], a.slabs[1]) if a.slabs else (0, nslabs(sub))
    orths = [int(x) for x in a.orths.split(',')] if a.orths else list(range(2**(K - 1)))
    done = set()
    try:
        for line in open(a.out):
            d = json.loads(line)
            done.add((d['slab'], d['orth']))
    except FileNotFoundError:
        pass
    t0 = time.process_time()
    tot = dict(roots=0, nodes=0, leaves=0, tests=0, lps=0, fail=0)
    with open(a.out, 'a') as fo:
        for slab in range(s0, s1):
            for o in orths:
                if (slab, o) in done:
                    continue
                lo, hi = root_box(sub, slab, o, w)
                t1 = time.process_time()
                status, tree, st = certify_root(sub, lo, hi, target, a.maxnodes)
                st['cpu_s'] = time.process_time() - t1
                rec = dict(sub=sub, slab=slab, orth=o, w=str(w), target=str(target), status=status, stats=st,
                           tree=tree)
                fo.write(json.dumps(rec) + '\n')
                fo.flush()
                tot['roots'] += 1
                for k in ('nodes', 'leaves', 'tests', 'lps'):
                    tot[k] += st[k]
                if status != 'ok':
                    tot['fail'] += 1
                    print('ROOT FAIL', sub, slab, o, status, {k: v for k, v in st.items() if k != 'tree'}, flush=True)
            print('slab %d done: roots %d nodes %d leaves %d tests %d lps %d fail %d cpu %.0f s' % (
                slab, tot['roots'], tot['nodes'], tot['leaves'], tot['tests'], tot['lps'], tot['fail'],
                time.process_time() - t0), flush=True)
    print('TOTAL', json.dumps(tot), 'cpu %.1f' % (time.process_time() - t0), flush=True)


if __name__ == '__main__':
    main()
