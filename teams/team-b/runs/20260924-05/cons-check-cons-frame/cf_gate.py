"""cf_gate.py -- independent recomputation of the CAL1 calibration gate and its addendum (bookkeeping, floats).

usage: python cf_gate.py > logs/gate_recompute.json
Inputs (read-only): object FE logs calibration/S_*/starts.jsonl, census1/K1/starts.jsonl; C_SLP from
calibration/bench_v1.json (host measurement, not re-measured); comparator CMP1 records
teams/team-b/runs/20260924-04/cons-obst/campaigns/CMP1/{uniform,grid,insert}/starts.jsonl (git-excluded;
sha256 pinned in cons-obst EXCLUDED_FILES_MANIFEST.json @e51c611d, checked below).
Hit rules as pre-registered (campaigns/CAL1/prereg_CAL1.json): side = L_slp if present else L_repaired (ok
starts only); U hit |side - 4.675530093604551| <= 1e-9; L2 hit |side - 4.6776483| <= 1e-7.
Rate-ratio interval: conditional on the total n = x1 + x2, x1 ~ Bin(n, p), p = r e1 / (r e1 + e2);
Clopper-Pearson bounds for p by bisection on exact binomial tails (math.comb, Fractions), mapped to r.
Also sensitivity: C_SLP in {0, 0.5x, 2x}.
"""
import hashlib
import json
import os
import sys
from fractions import Fraction as Fr
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.normpath(os.path.join(HERE, '..', 'cons-frame'))
CMP1 = os.path.normpath(os.path.join(HERE, '..', '..', '20260924-04', 'cons-obst', 'campaigns', 'CMP1'))
PINS = {'uniform': '6bd0785b703dd884f6d8d4ffca324f5b500880db002aca3580ccaad616b0d67c',
        'grid': '1875e721be6e7c0d223cf15d561f86c9ccbb5e8cd19e440149296cbd398cf79b',
        'insert': '5a3e7c7efee3f4129b96e51e7d762a8525d0262776ec177404bfd388cbc241b3'}
UF = 4.675530093604551


def rd(p):
    return [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]


def side(r):
    if not r.get('ok'):
        return None
    return r['L_slp'] if r.get('L_slp') is not None else r.get('L_repaired')


def summ(recs, C):
    s = {'n': len(recs), 'evals': 0, 'fe': 0, 'slp': 0, 'ms': 0, 'U': 0, 'L2': 0, 'below_U_float': 0}
    for r in recs:
        s['evals'] += r['evals']
        s['fe'] += r.get('fe_overhead', 0)
        s['slp'] += r.get('slp_calls', 1 if r.get('L_slp') is not None else 0)
        s['ms'] += r['ms']
        L = side(r)
        if L is not None:
            s['U'] += abs(L - UF) <= 1e-9
            s['L2'] += abs(L - 4.6776483) <= 1e-7
            s['below_U_float'] += L < UF
    s['eq'] = s['evals'] + s['fe'] + C * s['slp']
    return s


def tail_ge(n, x, p):  # P(X >= x)
    return sum(comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(x, n + 1))


def tail_le(n, x, p):
    return sum(comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(0, x + 1))


def bis(f, target, lo, hi, increasing):
    for _ in range(80):
        m = (lo + hi) / 2
        v = f(m)
        if (v < target) == increasing:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


def cp(n, x, alpha):
    lo = 0.0 if x == 0 else bis(lambda p: tail_ge(n, x, p), alpha / 2, 0.0, 1.0, True)
    hi = 1.0 if x == n else bis(lambda p: tail_le(n, x, p), alpha / 2, 0.0, 1.0, False)
    return lo, hi


def ratio_ci(x1, e1, x2, e2, alpha):
    n = x1 + x2
    plo, phi = cp(n, x1, alpha)
    f = lambda p: (p / (1 - p)) * (e2 / e1) if p < 1 else float('inf')
    return f(plo), f(phi)


def matched_prefix(cmp, budget, C):
    acc, out = 0.0, []
    for r in cmp:
        out.append(r)
        acc += r['evals'] + r.get('fe_overhead', 0) + C * r.get('slp_calls', 1 if r.get('L_slp') is not None else 0)
        if acc >= budget:
            break
    return out


def main():
    res = {'pins_ok': {}}
    fam = {}
    for f in ('uniform', 'grid', 'insert'):
        p = os.path.join(CMP1, f, 'starts.jsonl')
        res['pins_ok'][f] = hashlib.sha256(open(p, 'rb').read()).hexdigest() == PINS[f]
        fam[f] = rd(p)
    cmp = [fam[f][k] for k in range(min(len(v) for v in fam.values())) for f in ('uniform', 'grid', 'insert')]
    C0 = json.load(open(os.path.join(OBJ, 'calibration', 'bench_v1.json')))
    C0 = C0['C_SLP_eval_equivalents']
    res['C_SLP_bench'] = C0
    SE1 = rd(os.path.join(OBJ, 'calibration/S_E1_p1/starts.jsonl')) + rd(os.path.join(OBJ, 'calibration/S_E1_p2/starts.jsonl'))
    SL2 = rd(os.path.join(OBJ, 'calibration/S_L2_p2/starts.jsonl')) + rd(os.path.join(OBJ, 'calibration/S_L2_p3/starts.jsonl'))
    K1 = rd(os.path.join(OBJ, 'census1/K1/starts.jsonl'))
    res['start_index_check'] = {
        'S_E1': sorted(r['start'] for r in SE1) == list(range(130)) and all(r['seed'] == 5101 for r in SE1),
        'S_L2': sorted(r['start'] for r in SL2) == list(range(130)) and all(r['seed'] == 5102 for r in SL2)}
    for C in (C0, 0.0, C0 / 2, 2 * C0):
        key = 'C=%.1f' % C
        d = {}
        e1, l2, k1, full = summ(SE1, C), summ(SL2, C), summ(K1, C), summ(cmp, C)
        pooled = summ(SE1 + SL2, C)
        for name, arm in (('G1_SE1_vs_matched', e1), ('pooled_vs_matched', pooled)):
            pre = matched_prefix(cmp, arm['eq'], C)
            s = summ(pre, C)
            r = (arm['U'] / arm['eq']) / (s['U'] / s['eq']) if s['U'] else float('inf')
            d[name] = {'FE_U': arm['U'], 'FE_eq': arm['eq'], 'FE_n': arm['n'], 'cmp_records': len(pre), 'cmp_U': s['U'],
                       'cmp_eq': s['eq'], 'ratio': r, 'ci90': ratio_ci(arm['U'], arm['eq'], s['U'], s['eq'], 0.10),
                       'ci95': ratio_ci(arm['U'], arm['eq'], s['U'], s['eq'], 0.05),
                       'FE_U_per_1e8': 1e8 * arm['U'] / arm['eq'], 'cmp_U_per_1e8': 1e8 * s['U'] / s['eq']}
        for name, arm in (('SE1_vs_fullCMP1', e1), ('K1_vs_fullCMP1', k1)):
            d[name] = {'FE_U': arm['U'], 'FE_eq': arm['eq'], 'cmp_U': full['U'], 'cmp_eq': full['eq'], 'cmp_n': full['n'],
                       'ratio': (arm['U'] / arm['eq']) / (full['U'] / full['eq']),
                       'ci90': ratio_ci(arm['U'], arm['eq'], full['U'], full['eq'], 0.10)}
        d['S_L2'] = {'U': l2['U'], 'L2': l2['L2'], 'eq': l2['eq']}
        d['S_E1'] = {'U': e1['U'], 'L2': e1['L2'], 'eq': e1['eq'], 'evals': e1['evals'], 'fe': e1['fe'], 'slp': e1['slp'], 'ms': e1['ms']}
        d['below_U_float'] = {'S_E1': e1['below_U_float'], 'S_L2': l2['below_U_float'], 'CMP1': full['below_U_float'], 'K1': k1['below_U_float']}
        d['K1'] = {'U': k1['U'], 'eq': k1['eq'], 'n': k1['n']}
        d['CMP1_full'] = {'U': full['U'], 'L2': full['L2'], 'eq': full['eq'], 'n': full['n']}
        res[key] = d
    json.dump(res, sys.stdout, indent=1)
    sys.stdout.write('\n')


if __name__ == '__main__':
    main()
