"""cons-frame calibration gate evaluation, version gate_v1 (bookkeeping; rules fixed in campaigns/CAL1/prereg_CAL1.json).

usage: python tools/gate_v1.py calibration/bench_v1.json OUT.json
Reads the FE arm logs (calibration/S_E1_p1, S_E1_p2, S_L2_p2, S_L2_p3) and the committed CMP1 records of cons-obst
(teams/team-b/runs/20260924-04/cons-obst/campaigns/CMP1/{uniform,grid,insert}/starts.jsonl), computes evaluation-
equivalents (evals + fe_overhead + C_SLP * slp_calls), hit counts, rates per 1e8, matched comparator prefixes
(interleaved uniform k, grid k, insert k) and exact conditional (Clopper-Pearson) intervals of the rate ratio.
"""
import json, os, sys, math

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CMP1 = os.path.normpath(os.path.join(HERE, '..', '..', '20260924-04', 'cons-obst', 'campaigns', 'CMP1'))
U = 4.675530093604551


def side(r):
    return r.get('L_slp', r.get('L_repaired')) if r.get('ok') else None


def is_u(L):
    return L is not None and abs(L - U) <= 1e-9


def is_l2(L):
    return L is not None and abs(L - 4.6776483) <= 1e-7


def load(d):
    return [json.loads(l) for l in open(os.path.join(HERE, d, 'starts.jsonl')) if l.strip()]


def summarize(recs, C, fe=True):
    s = {'n': len(recs), 'evals': 0, 'fe_overhead': 0, 'slp_calls': 0, 'cpu_ms': 0, 'U': 0, 'L2': 0, 'below_470': 0, 'below_U_float': 0}
    for r in recs:
        s['evals'] += r['evals']
        s['fe_overhead'] += r.get('fe_overhead', 0)
        sl = r.get('slp_calls', 1 if 'L_slp' in r else 0)
        s['slp_calls'] += sl
        s['cpu_ms'] += r['ms']
        L = side(r)
        s['U'] += is_u(L)
        s['L2'] += is_l2(L)
        s['below_470'] += (L is not None and L < 4.70)
        s['below_U_float'] += (L is not None and L < U)
    s['eval_eq'] = s['evals'] + s['fe_overhead'] + C * s['slp_calls']
    s['U_per_1e8'] = 1e8 * s['U'] / s['eval_eq']
    s['L2_per_1e8'] = 1e8 * s['L2'] / s['eval_eq']
    s['U_per_cpu_hour'] = 3.6e6 * s['U'] / s['cpu_ms']
    return s


def cmp_records():
    fam = {f: [json.loads(l) for l in open(os.path.join(CMP1, f, 'starts.jsonl')) if l.strip()] for f in ('uniform', 'grid', 'insert')}
    out = []
    for k in range(274):
        for f in ('uniform', 'grid', 'insert'):
            out.append(fam[f][k])
    return out


def prefix(recs, C, target, key='eval_eq'):
    acc = 0
    for i, r in enumerate(recs):
        if key == 'eval_eq':
            acc += r['evals'] + C * (1 if 'L_slp' in r else 0)
        else:
            acc += r['ms']
        if acc >= target:
            return recs[:i + 1]
    return None


def binom_cdf(k, n, p):
    return sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(0, k + 1))


def cp_interval(x, n, alpha=0.10):
    """two-sided Clopper-Pearson interval (level 1-alpha) for a binomial proportion, by bisection."""
    def solve(f):
        lo, hi = 0.0, 1.0
        for _ in range(200):
            m = (lo + hi) / 2
            if f(m):
                hi = m
            else:
                lo = m
        return (lo + hi) / 2
    lo = 0.0 if x == 0 else solve(lambda p: 1 - binom_cdf(x - 1, n, p) >= alpha / 2)
    hi = 1.0 if x == n else solve(lambda p: binom_cdf(x, n, p) <= alpha / 2)
    return lo, hi


def ratio_ci(x, B1, y, B2, alpha=0.10):
    """conditional on n = x + y: x ~ Bin(n, p), p = r B1 / (r B1 + B2); CI for the rate ratio r."""
    n = x + y
    if n == 0:
        return None
    lo, hi = cp_interval(x, n, alpha)
    f = lambda p: (p / (1 - p)) * (B2 / B1) if p < 1 else math.inf
    return [f(lo), f(hi)]


def compare(fe, cmp_recs, C, label):
    pre = prefix(cmp_recs, C, fe['eval_eq'])
    cs = summarize(pre, C, fe=False) if pre else None
    res = {'label': label, 'FE': fe, 'comparator_prefix_records': len(pre) if pre else None, 'comparator': cs}
    if cs:
        res['ratio_U_per_eval'] = (fe['U_per_1e8'] / cs['U_per_1e8']) if cs['U'] else math.inf
        res['ratio_U_ci90_conditional'] = ratio_ci(fe['U'], fe['eval_eq'], cs['U'], cs['eval_eq'])
    prec = prefix(cmp_recs, C, fe['cpu_ms'], key='ms')
    if prec:
        cc = summarize(prec, C, fe=False)
        res['cpu_matched_comparator'] = {'records': len(prec), 'U': cc['U'], 'L2': cc['L2'], 'cpu_ms': cc['cpu_ms']}
        res['ratio_U_per_cpu'] = (fe['U'] / fe['cpu_ms']) / (cc['U'] / cc['cpu_ms']) if cc['U'] else math.inf
    return res


def main():
    bench = json.load(open(sys.argv[1]))
    C = bench['C_SLP_eval_equivalents']
    se1 = load('calibration/S_E1_p1') + load('calibration/S_E1_p2')
    sl2 = load('calibration/S_L2_p2') + load('calibration/S_L2_p3')
    starts_e1 = sorted(r['start'] for r in se1)
    starts_l2 = sorted(r['start'] for r in sl2)
    complete = starts_e1 == list(range(130)) and starts_l2 == list(range(130))
    cmp_recs = cmp_records()
    fe1 = summarize(se1, C)
    fe2 = summarize(sl2, C)
    pooled = summarize(se1 + sl2, C)
    g1 = compare(fe1, cmp_recs, C, 'G1 primary: S_E1 vs comparator prefix matched to the S_E1 budget')
    g1b = compare(pooled, cmp_recs, C, 'secondary (strict): pooled FE arm vs comparator prefix matched to the pooled budget')
    g2 = {'L2_hits_FE': pooled['L2'], 'L2_hits_S_L2': fe2['L2'], 'pass': pooled['L2'] >= 1}
    G1 = g1['ratio_U_per_eval'] >= 3
    out = {'tool': 'tools/gate_v1.py', 'C_SLP': C, 'complete_per_prereg': complete, 'S_E1': fe1, 'S_L2': fe2, 'pooled': pooled,
           'G1': g1, 'G1_pass': G1, 'G2': g2, 'secondary_pooled': g1b, 'GATE_PASS': bool(complete and G1 and g2['pass'])}
    with open(sys.argv[2], 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1)
    print(json.dumps({'complete': complete, 'S_E1': {k: fe1[k] for k in ('n', 'U', 'L2', 'eval_eq', 'U_per_1e8', 'cpu_ms')},
                      'S_L2': {k: fe2[k] for k in ('n', 'U', 'L2', 'eval_eq', 'L2_per_1e8', 'cpu_ms')},
                      'cmp_G1': {k: g1['comparator'][k] for k in ('n', 'U', 'L2', 'eval_eq', 'U_per_1e8', 'cpu_ms')} if g1['comparator'] else None,
                      'ratio_G1': g1['ratio_U_per_eval'], 'ci90': g1.get('ratio_U_ci90_conditional'), 'ratio_cpu': g1.get('ratio_U_per_cpu'),
                      'pooled_ratio': g1b.get('ratio_U_per_eval'), 'pooled_ci90': g1b.get('ratio_U_ci90_conditional'),
                      'G2': g2, 'GATE_PASS': out['GATE_PASS']}, indent=1))


if __name__ == '__main__':
    main()
