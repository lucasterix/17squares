"""PRIMARY branch and bound for the two half-arch LPs (g4b-l3-cantrell).  Node test = rig.node_test of S4.2 (verbatim).

Roots: tilt slabs of width SLAB (degrees) in the hub parameter (right: a = phi_15 = 90 - tau_R; left: b = phi_16 = tau_L)
times the 8 orthants of (r13, d9, d3) resp. (r14, d10, d4) times 4 slices of d1: [-w,-w/2], [-w/2,0], [0,w/2], [w/2,w].
Root index o = 4*orthant + slice; orthant bit (2-t) = sign of deviation parameter t (1: [0, w]).
Target per root: float estimate of min V over the root box (vertices + centre, min over the 4 branches) minus DELTA;
on 'below' the target is lowered to (value found) - DELTA and the root re-run (at most 3 tries).
Certificate line: {"side","t0","slab","orth","w","target","status","stats","tree"} (tree format of S4.2 bb.py).
Usage: bb_half.py <right|left> out.jsonl TAU_LO TAU_HI SLAB [--orths ...]"""
import sys, json, math, time, argparse, itertools
from fractions import Fraction as F
sys.path.insert(0, '.')
import geom, flp, rig
from bb_s42_orig import certify_root

D2R = math.pi / 180
import os as _os
DELTA = F(_os.environ.get('G4B_DELTA', '1/2000'))


def root_box(side, t0, slab, orth, w):
    params = geom.SUB[side]['params']
    if side == 'right':
        lo = {'a': 90 - (t0 + slab)}; hi = {'a': 90 - t0}
    else:
        lo = {'b': t0}; hi = {'b': t0 + slab}
    dev = params[1:4]
    oo, sl = orth // 4, orth % 4
    for t, nm in enumerate(dev):
        bit = (oo >> (len(dev) - 1 - t)) & 1
        lo[nm], hi[nm] = (F(0), w) if bit else (-w, F(0))
    lo['d1'], hi['d1'] = -w + sl * w / 2, -w + (sl + 1) * w / 2
    return lo, hi


def Vfloat(side, p_deg):
    p = {k: float(v) * D2R for k, v in p_deg.items()}
    return min(flp.lp_at(side, geom.branch_of_index(side, i), p)['value'] for i in range(4))


def float_min(side, lo, hi):
    params = geom.SUB[side]['params']
    best = math.inf
    for bits in itertools.product((0, 1), repeat=len(params)):
        p = {nm: (hi[nm] if b else lo[nm]) for nm, b in zip(params, bits)}
        best = min(best, Vfloat(side, p))
    best = min(best, Vfloat(side, {nm: (lo[nm] + hi[nm]) / 2 for nm in params}))
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('side'); ap.add_argument('out')
    ap.add_argument('tlo'); ap.add_argument('thi'); ap.add_argument('slab')
    ap.add_argument('--orths', default=None)
    ap.add_argument('--maxnodes', type=int, default=20000)
    a = ap.parse_args()
    side = a.side
    tlo, thi, slab = F(a.tlo), F(a.thi), F(a.slab)
    w = geom.W_DEG
    ns = int((thi - tlo) / slab)
    orths = [int(x) for x in a.orths.split(',')] if a.orths else list(range(32))
    done = set()
    try:
        for line in open(a.out):
            d = json.loads(line)
            if d['status'] == 'ok':
                done.add((d['t0'], d['orth']))
    except FileNotFoundError:
        pass
    t_start = time.process_time()
    tot = dict(roots=0, nodes=0, leaves=0, tests=0, lps=0, fail=0, retries=0)
    with open(a.out, 'a') as fo:
        for k in range(ns):
            t0 = tlo + k * slab
            for o in orths:
                if (str(t0), o) in done:
                    continue
                lo, hi = root_box(side, t0, slab, o, w)
                fm = float_min(side, lo, hi)
                target = F(math.floor(fm * 10 ** 7), 10 ** 7) - DELTA
                for attempt in range(3):
                    t1 = time.process_time()
                    status, tree, st = certify_root(side, lo, hi, target, a.maxnodes)
                    st['cpu_s'] = time.process_time() - t1
                    if status == 'below' and attempt < 2:
                        tot['retries'] += 1
                        target = F(math.floor(st['below']['value'] * 10 ** 7), 10 ** 7) - DELTA
                        continue
                    break
                rec = dict(side=side, t0=str(t0), slab=str(slab), orth=o, w=str(w), target=str(target), float_min=fm,
                           status=status, stats=st, tree=tree)
                fo.write(json.dumps(rec) + '\n'); fo.flush()
                tot['roots'] += 1
                for kk in ('nodes', 'leaves', 'tests', 'lps'):
                    tot[kk] += st[kk]
                if status != 'ok':
                    tot['fail'] += 1
                    print('ROOT FAIL', side, t0, o, status, {kk: v for kk, v in st.items() if kk != 'tree'}, flush=True)
            print('%s slab t0=%s done: roots %d nodes %d leaves %d tests %d lps %d fail %d retries %d cpu %.0f s' % (
                side, t0, tot['roots'], tot['nodes'], tot['leaves'], tot['tests'], tot['lps'], tot['fail'], tot['retries'],
                time.process_time() - t_start), flush=True)
    print('TOTAL', side, json.dumps(tot), 'cpu %.1f' % (time.process_time() - t_start), flush=True)


if __name__ == '__main__':
    main()
