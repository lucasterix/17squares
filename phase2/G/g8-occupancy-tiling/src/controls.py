# controls.py -- g8: negative controls for the tile-set machinery.
# (A) every KKT basin packing (work/probe-structure/basins_all.json, side L_b) gives an occupancy pattern
#     on the 6x6 tiling of ITS OWN container; every 4x4 window sub-pattern must NOT be proven infeasible by
#     the exact prover at h_b = (L_b - 1)/6 (rational upper bound of L_b used, which only makes infeasibility
#     harder).  The prover runs WITHOUT the float witness shortcut.
# (B) E1 at U: its pattern on the T_U tiling must avoid every forbidden mask used in the counting.
# (C) certificate tampering: the independent checker must reject modified certificates.
import sys, os, json, math, random
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, 'src'))
from tileprove import Prover
import checkcert

BAS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-structure/basins_all.json'

def pattern(sq, L, n=6):
    h = (L - 1) / n
    cells, amb = [], 0
    for x, y, *_ in sq:
        fx, fy = (x - 0.5) / h, (y - 0.5) / h
        a = min(n - 1, max(0, int(math.floor(fx)))); b = min(n - 1, max(0, int(math.floor(fy))))
        if (abs(fx - round(fx)) < 1e-7 and 0 < round(fx) < n) or (abs(fy - round(fy)) < 1e-7 and 0 < round(fy) < n):
            amb += 1
        cells.append((a, b))
    return cells, amb

def control_A(max_nodes=20000, limit=None):
    B = json.load(open(BAS))
    res = dict(basins=0, windows=0, infeasible_claims=0, feasible=0, undecided=0, ambiguous=0, dup=0)
    for bi, b in enumerate(B[:limit] if limit else B):
        L = b['L']; sq = b['sq']
        cells, amb = pattern(sq, L)
        res['basins'] += 1; res['ambiguous'] += amb
        if len(set(cells)) != len(cells):
            res['dup'] += 1      # two centres in one tile would contradict the tiling lemma
            continue
        Lr = Fr(L).limit_denominator(10 ** 12) + Fr(1, 10 ** 9)     # rational >= L
        h = (Lr - 1) / 6
        S = set(cells)
        for oa in range(3):
            for ob in range(3):
                W = [(a - oa, b_ - ob) for a, b_ in S if oa <= a < oa + 4 and ob <= b_ < ob + 4]
                if len(W) < 5:
                    continue
                res['windows'] += 1
                st, c, n = Prover(W, h, max_nodes=max_nodes).run()
                if st == 'infeasible':
                    res['infeasible_claims'] += 1
                    print('CONTROL FAILURE basin', bi, L, W)
                elif st == 'feasible':
                    res['feasible'] += 1
                else:
                    res['undecided'] += 1
    return res

def control_C(minsets_json):
    d = json.load(open(minsets_json))
    h = Fr(d['h'])
    recs = sorted(d['minimal'], key=lambda r: len(r['cert']))[:5]
    out = []
    for r in recs:
        cells = [tuple(c) for c in r['cells']]
        toks = r['cert'].split()
        tampers = {}
        # 1. change a leaf pair to a pair that is not closed at that leaf (swap to (0,1) if different)
        li = [i for i, t in enumerate(toks) if t[0] == 'L']
        t1 = list(toks); t1[li[0]] = 'L0,%d' % (len(cells) - 1) if t1[li[0]] != 'L0,%d' % (len(cells) - 1) else 'L1,2'
        tampers['leaf_pair_changed'] = ' '.join(t1)
        # 2. drop the last token (incomplete tree)
        tampers['truncated'] = ' '.join(toks[:-1])
        # 3. flip a split axis
        si = [i for i, t in enumerate(toks) if t[0] == 'S']
        t3 = list(toks)
        if si:
            t = t3[si[0]]; t3[si[0]] = t[:-1] + ('y' if t[-1] == 'x' else 'x')
        tampers['axis_flipped'] = ' '.join(t3)
        res = {}
        for name, cert in tampers.items():
            try:
                checkcert.check(cells, h, cert); res[name] = 'ACCEPTED'
            except Exception as e:
                res[name] = 'rejected'
        # 4. larger h (0.66: tiles bigger, sets become feasible) must fail
        try:
            checkcert.check(cells, Fr(66, 100), r['cert']); res['h_0.66'] = 'ACCEPTED'
        except Exception:
            res['h_0.66'] = 'rejected'
        # 5. untampered must pass
        try:
            checkcert.check(cells, h, r['cert']); res['untampered'] = 'accepted'
        except Exception as e:
            res['untampered'] = 'REJECTED %s' % e
        out.append(dict(cells=r['cells'], **res))
    return out

if __name__ == '__main__':
    which = sys.argv[1]
    if which == 'A':
        r = control_A(max_nodes=int(sys.argv[2]) if len(sys.argv) > 2 else 20000)
        print(json.dumps(r)); sys.exit(0 if r['infeasible_claims'] == 0 and r['dup'] == 0 else 3)
    if which == 'C':
        r = control_C(sys.argv[2])
        print(json.dumps(r, indent=0))
        ok = all(x['untampered'] == 'accepted' and all(v == 'rejected' for k, v in x.items() if k not in ('cells', 'untampered')) for x in r)
        sys.exit(0 if ok else 3)
