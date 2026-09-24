"""retro campaign analysis, version analyze_v1 (implements prereg.json 'counts_and_rates' and 'decision_rule').

usage (from retro/): python analyze_v1.py n28   -> runs/<inst>/analysis_v1.json
Float classes use the final float side of each start (L_slp if SLP ran, else L_repaired). Exact HIT / REDISCOVERY
counts come only from exact/<inst>/INDEX.json (admit_batch_v1.py). Rates: count per 1e8 evaluation-equivalents with
w_n = C(n,2)/C(17,2); normalised by the n = 17 E1 rate of the same binary (cons-obst CMP1: 56 U-level in 740,381,494
evaluations = 7.5637 per 1e8). Exact Poisson (Garwood) 95% intervals by bisection on the Poisson CDF.
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
R17 = 56 / 740381494 * 1e8
P17 = 56 / 822


def pois_cdf(k, mu):
    if mu == 0:
        return 1.0
    s, t = 0.0, math.exp(-mu)
    for i in range(k + 1):
        s += t
        t *= mu / (i + 1)
    return s


def garwood(k, a=0.05):
    def solve(f, lo, hi):
        for _ in range(200):
            m = (lo + hi) / 2
            if f(m):
                lo = m
            else:
                hi = m
        return (lo + hi) / 2
    upper = solve(lambda mu: pois_cdf(k, mu) > a / 2, 0.0, 10 * k + 20)
    lower = 0.0 if k == 0 else solve(lambda mu: 1 - pois_cdf(k - 1, mu) < a / 2, 0.0, 10 * k + 20)
    return lower, upper


def main():
    inst = sys.argv[1]
    pre = json.load(open(os.path.join(HERE, 'prereg.json'), encoding='utf-8'))
    I = pre['instances'][inst]
    n = I['n']
    if inst == 'n28':
        prev, new = 3 + 2 * math.sqrt(2), 5.82444461667405
    else:
        prev, new = 5.93434180499654, 5.93383346267692
    w = (n * (n - 1) / 2) / 136
    fams, allrecs = {}, []
    for fam in I['families']:
        recs = [json.loads(l) for l in open(os.path.join(HERE, 'runs', inst, fam['family'], 'starts.jsonl'), encoding='utf-8')]
        fams[fam['family']] = recs
        allrecs += recs
    side = lambda r: r['L_slp'] if r.get('L_slp') is not None else r['L_repaired']

    def summarize(recs):
        ok = [r for r in recs if r['ok']]
        sides = [side(r) for r in ok]
        levels = {}
        for s in sides:
            if s < prev + 0.06:
                key = '%.7f' % s
                levels[key] = levels.get(key, 0) + 1
        return {'starts': len(recs), 'ok': len(ok), 'evals': sum(r['evals'] for r in recs), 'minimizations': sum(r['stats']['minimizations'] for r in recs),
                'cpu_s': sum(r['cpu_ms'] for r in recs) / 1000, 'eval_cap_hit': sum(1 for r in recs if r['stats'].get('eval_cap_hit')),
                'slp_runs': sum(1 for r in ok if r.get('L_slp') is not None),
                'float_le_new_plus_1e-6': sum(1 for s in sides if s <= new + 1e-6), 'float_below_prev': sum(1 for s in sides if s < prev),
                'float_prev_level_1e-9': sum(1 for s in sides if abs(s - prev) <= 1e-9), 'float_within_1e-3_above_prev': sum(1 for s in sides if prev < s <= prev + 1e-3),
                'best_float_side': min(sides) if sides else None, 'levels_below_prev_plus_0.06_rounded_1e-7': dict(sorted(levels.items()))}
    per = {f: summarize(r) for f, r in fams.items()}
    tot = summarize(allrecs)
    idxp = os.path.join(HERE, 'exact', inst, 'INDEX.json')
    ex = json.load(open(idxp)) if os.path.exists(idxp) else None
    hit_starts, red_starts, hit_records = set(), set(), []
    if ex:
        for dcs in ex['decided']:
            if not dcs['HIT']:
                continue
            src = json.load(open(os.path.join(HERE, dcs['file'])))
            key = (src['family'], src['start'])
            hit_starts.add(key)
            if dcs['REDISCOVERY']:
                red_starts.add(key)
            hit_records.append({'file': dcs['file'], 'family': key[0], 'start': key[1], 'float_L': dcs['float_L'], 'exact_feasible_L': dcs['exact_feasible_L']})
    # counts are DISTINCT STARTS (one start can contribute a repaired, an SLP and a best-of-family record)
    hits = len(hit_starts) if ex else None
    red = len(red_starts) if ex else None
    E = tot['evals'] * w

    def rate(k):
        if k is None:
            return None
        lo, hi = garwood(k)
        return {'count': k, 'per_1e8_eval_equiv': k / E * 1e8, 'ci95_per_1e8_eval_equiv': [lo / E * 1e8, hi / E * 1e8],
                'normalised_to_n17_E1_rate': (k / E * 1e8) / R17, 'normalised_ci95': [(lo / E * 1e8) / R17, (hi / E * 1e8) / R17],
                'per_start': k / tot['starts'], 'per_start_normalised_to_n17': (k / tot['starts']) / P17, 'count_ci95': [lo, hi]}
    apparent = tot['float_below_prev']
    undecided = ex['n_undecided'] if ex else None
    if hits is None:
        verdict = 'pending exact admission'
    elif hits > 0:
        verdict = 'R1a' if red and red > 0 else 'R1b'
    elif apparent > 0 or (undecided and undecided > 0):
        verdict = 'R2'
    else:
        verdict = 'R3'
    res = {'tool': 'analyze_v1.py', 'instance': inst, 'n': n, 'thresholds': {'previous_float': prev, 'new_float': new, 'rediscovery_float': new + 1e-6},
           'per_family': per, 'total': tot, 'w_pair_count_ratio': w, 'eval_equivalents': E,
           'n17_E1_rate_same_binary_per_1e8_evals': R17, 'n17_E1_rate_per_start': P17,
           'exact': {'index': os.path.relpath(idxp, HERE).replace(os.sep, '/') if ex else None, 'HIT_starts': hits, 'REDISCOVERY_starts': red,
                     'HIT_starts_list': sorted(hit_starts), 'HIT_records': hit_records, 'decided_records': ex['n_decided'] if ex else None,
                     'undecided': undecided, 'all_agree': ex['all_agree'] if ex else None},
           'rates': {'HIT': rate(hits), 'REDISCOVERY': rate(red), 'previous_record_level_float_1e-9': rate(tot['float_prev_level_1e-9'])},
           'verdict': verdict}
    with open(os.path.join(HERE, 'runs', inst, 'analysis_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
    print(json.dumps({'verdict': verdict, 'total': {k: tot[k] for k in ('starts', 'ok', 'evals', 'cpu_s', 'float_le_new_plus_1e-6', 'float_below_prev', 'float_prev_level_1e-9', 'best_float_side')},
                      'HIT': hits, 'REDISCOVERY': red}))


if __name__ == '__main__':
    main()
