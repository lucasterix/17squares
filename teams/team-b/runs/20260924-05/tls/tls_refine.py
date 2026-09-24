"""tls_refine.py -- worker tls (B-20260924-009, session 1): EXACT local refinement of near-evaders.

Pre-registered in TLS.tex Sec. 1 (addendum written before running).  Starts: the pilot-2 near-misses
nearmiss/nm_*.json that are admissible after rationalisation, and the E1V four-subsets of the seven
tilted squares with the smallest exact loss (at L = V).  Objective (lexicographic, all EXACT):
  excess = max(0, lossH - 3) + max(0, lossV - 3)   (lossX = 16 - exact min capacity, w0 = 2031/2000),
  badvol = exact 4-dimensional volume of the set of offset quadruples 0<s1<s2<s3<s4<T whose total
           loss is >= 4, summed over both directions (cells from Proposition 2; a run of j offsets in
           one open cell of width w contributes w^j/j!; point cells have volume 0).
Moves: one square, position += k/2000 (|k| <= 12), t += k/5000 (|k| <= 12); accepted if the objective
does not increase; accepted-open-region filter as in tls_families.py.  Budget: 400 exact evaluations
per start.  Any excess-0 configuration is an EXACT evader and is written to evaders/.
Replay: python tls_refine.py   -> 'TLS REFINE DONE'
"""
import itertools
import json
import math
import os
import random
import sys
from fractions import Fraction as Fr

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tls_exact as X        # noqa: E402
import tls_evader as EV      # noqa: E402
import tls_families as FA    # noqa: E402

EVALS = 400


def cells_profile(polys, L, w0):
    """(T, cells, capw) exactly as in tls_exact.min_capacity."""
    A, l, T = X.consts(L, w0)
    tops = [A + b * l for b in range(4)]
    ev_s = []
    for b in range(4):
        ev_s.extend(tops[b] - y for y in X.window_events(polys, L, tops[b] - T, tops[b]))
    q = X._uniq_sorted(ev_s)
    bounds = [Fr(0)] + q + [T]
    cells = []
    for i in range(len(bounds) - 1):
        a, b = bounds[i], bounds[i + 1]
        cells.append((True, (a + b) / 2, (a, b)))
        if i < len(bounds) - 2:
            cells.append((False, b, (b, b)))
    capw = [[X.cap_line(polys, L, tops[b] - cs[1]) for cs in cells] for b in range(4)]
    return T, cells, capw


def bad_volume(polys, L, w0, K=4):
    """exact volume of {0<s1<..<s4<T : sum_b loss_b(s_b) >= K} and the exact max loss."""
    T, cells, capw = cells_profile(polys, L, w0)
    n = len(cells)
    loss = [[4 - capw[b][c] for c in range(n)] for b in range(4)]
    # F[b][c] = dict loss -> volume, offsets 1..b placed, the b-th in cell c (b = 0: nothing placed)
    fact = [1, 1, 2, 6, 24]
    F = [dict() for _ in range(5)]
    F[0][-1] = {0: Fr(1)}
    for b in range(4):
        for cprev, dist in list(F[b].items()):
            for c in range(cprev + 1, n):
                is_open, _, (a0, a1) = cells[c]
                wdt = a1 - a0
                maxj = (4 - b) if is_open else 1
                for j in range(1, maxj + 1):
                    vol = wdt ** j / fact[j] if is_open else Fr(1)   # point cells: measure 0, see below
                    add = sum(loss[b + i][c] for i in range(j))
                    tgt = F[b + j].setdefault(c, {})
                    for a, v in dist.items():
                        k = min(K, a + add)
                        tgt[k] = tgt.get(k, 0) + v * (vol if is_open else 0)
    badvol = sum(d.get(K, 0) for d in F[4].values())
    return badvol


def objective(L, obst):
    v = FA.evaluate(L, obst)
    if v is None:
        return None
    P = X.polys_from_config(obst)
    bh = bad_volume(P, L, X.W0_TEST)
    bv = bad_volume([p.transposed() for p in P], L, X.W0_TEST)
    return (v[0], bh + bv, v[2], v[3])


def starts():
    out = []
    for fn in sorted(os.listdir(os.path.join(HERE, 'nearmiss'))):
        if fn.startswith('nm_') and fn.endswith('.json'):
            D = json.load(open(os.path.join(HERE, 'nearmiss', fn), encoding='utf-8'))
            out.append(('nearmiss/' + fn, Fr(D['L']),
                        [{'cx': Fr(o['cx']), 'cy': Fr(o['cy']), 't': Fr(o['t'])} for o in D['obstacles']]))
    D = json.load(open(os.path.join(HERE, 'inputs', 'e1v.json'), encoding='utf-8'))
    L = Fr(D['L'])
    tl = []
    for q in D['squares']:
        c, s = Fr(q['cos']), Fr(q['sin'])
        if s == 0:
            continue
        t = s / (1 + c)          # exact tan(theta/2) for the rational rotation (c, s), c > -1
        tl.append({'cx': Fr(q['x']), 'cy': Fr(q['y']), 't': t})
    scored = []
    for sub in itertools.combinations(range(len(tl)), 4):
        cfg = [dict(tl[i]) for i in sub]
        v = FA.evaluate(L, cfg)
        if v is not None:
            scored.append((v[2] + v[3], sub, cfg))
    scored.sort(key=lambda z: z[0])
    for sc, sub, cfg in scored[:8]:
        out.append(('e1v_subset_%s' % ''.join(map(str, sub)), L, cfg))
    return out


def main():
    res = []
    os.makedirs(os.path.join(HERE, 'evaders'), exist_ok=True)
    for k, (name, L, cfg) in enumerate(starts()):
        rng = random.Random('refine|%s|20260924' % name)
        cur = objective(L, cfg)
        if cur is None:
            print('%-34s inadmissible or outside the accepted-open region at start; skipped' % name)
            res.append({'start': name, 'status': 'skipped'})
            continue
        start_val = cur
        n = 1
        while n < EVALS and cur[0] > 0:
            new = [dict(o) for o in cfg]
            i = rng.randrange(4)
            if rng.random() < 0.65:
                new[i]['cx'] += Fr(rng.randint(-12, 12), 2000)
                new[i]['cy'] += Fr(rng.randint(-12, 12), 2000)
            else:
                new[i]['t'] += Fr(rng.randint(-12, 12), 5000)
            n += 1
            v = objective(L, new)
            if v is None:
                continue
            if (v[0], v[1]) <= (cur[0], cur[1]):
                cfg, cur = new, v
        rec = {'start': name, 'L': str(L), 'evals': n, 'start_loss': [start_val[2], start_val[3]],
               'start_badvol': float(start_val[1]), 'final_loss': [cur[2], cur[3]], 'final_badvol': float(cur[1]),
               'tilts_deg': [round(EV.tilt_deg(o['t']), 3) for o in cfg],
               'obstacles': [{'cx': str(o['cx']), 'cy': str(o['cy']), 't': str(o['t'])} for o in cfg]}
        if cur[0] == 0:
            fn = os.path.join(HERE, 'evaders', 'refine_%d.json' % k)
            with open(fn, 'w', encoding='utf-8', newline='\n') as f:
                json.dump({'L': str(L), 'family': 'refine', 'provenance': name, 'obstacles': rec['obstacles']}, f, indent=1)
                f.write('\n')
            rec['status'] = 'EXACT EVADER'
        else:
            rec['status'] = 'no evader'
        res.append(rec)
        print('%-34s L=%.6f evals %3d loss %s -> %s  badvol %.3e -> %.3e  tilts %s  %s' % (
            name, float(L), n, rec['start_loss'], rec['final_loss'], rec['start_badvol'], rec['final_badvol'],
            rec['tilts_deg'], rec['status']))
        sys.stdout.flush()
    with open(os.path.join(HERE, 'nearmiss', 'refine_result.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
        f.write('\n')
    print('TLS REFINE DONE')


if __name__ == '__main__':
    main()
