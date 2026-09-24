"""retro-check item 1 (seeds/caps/thresholds as registered) and item 3 (counts and rates from raw records).

Own code (non-author). Float statistics are descriptive only; exact decisions are read from retro's decision
files AND the HIT is re-decided by check_hit_v1.py. Poisson (Garwood) intervals by bisection on the Poisson CDF.
usage (from retro-check/): python recount_v1.py  -> writes recount_result_v1.json
"""
import glob
import hashlib
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
RETRO = os.path.normpath(os.path.join(HERE, '..', 'retro'))
CMP1 = os.path.normpath(os.path.join(HERE, '..', '..', '20260924-04', 'cons-obst', 'campaigns', 'CMP1'))
U_FLOAT = 4.67553009360455
T28 = 3 + 2 * math.sqrt(2)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def pois_cdf(k, lam):
    return sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(k + 1))


def bisect(f, lo, hi):
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(mid):
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def garwood(k, a=0.05):
    lower = 0.0 if k == 0 else bisect(lambda lam: 1 - pois_cdf(k - 1, lam) >= a / 2, 0.0, 100.0)
    upper = bisect(lambda lam: pois_cdf(k, lam) <= a / 2, 0.0, 100.0)
    return lower, upper


def load_starts(inst):
    rows = []
    for fam in ('uniform', 'grid', 'insert'):
        for line in open(os.path.join(RETRO, 'runs', inst, fam, 'starts.jsonl'), encoding='utf-8'):
            rows.append(json.loads(line))
    return rows


def final_side(r):
    return r['L_slp'] if 'L_slp' in r else r['L_repaired']


def main():
    pre = json.load(open(os.path.join(RETRO, 'prereg.json'), encoding='utf-8'))
    out = {'prereg_sha256': sha(os.path.join(RETRO, 'prereg.json'))}
    derived = {}
    for inst, n, tprev in (('n28', 28, T28), ('n29', 29, 5.93434180499654)):
        s = math.sqrt(n / 17)
        derived[inst] = {'L0': 4.90 * s, 'polishBelow': 4.76 * s, 'slpBelow': tprev + (4.70 - U_FLOAT) * s, 'retainThr': tprev}
    out['n_scaling_recomputed'] = derived
    for inst, n in (('n28', 28), ('n29', 29)):
        I = pre['instances'][inst]
        P = I['params']
        rule_ok = {k: abs(derived[inst][k] - P[k]) < 1e-12 for k in derived[inst]}
        rows = load_starts(inst)
        seeds = {f['family']: f['seed'] for f in I['families']}
        per = {}
        problems = []
        for fam in ('uniform', 'grid', 'insert'):
            fr = [r for r in rows if r['family'] == fam]
            ks = sorted(r['start'] for r in fr)
            if ks != list(range(100)):
                problems.append(f'{inst}/{fam}: start indices not exactly 0..99')
            if any(r['seed'] != seeds[fam] or r['n'] != n or not r['ok'] for r in fr):
                problems.append(f'{inst}/{fam}: seed/n/ok mismatch')
            per[fam] = {'starts': len(fr), 'evals': sum(r['evals'] for r in fr),
                        'minimizations': sum(r['stats']['minimizations'] for r in fr),
                        'cpu_s': sum(r['cpu_ms'] for r in fr) / 1000, 'slp_ran': sum(1 for r in fr if 'L_slp' in r)}
        E = sum(r['evals'] for r in rows)
        maxev = max(r['evals'] for r in rows)
        maxmin = max(r['stats']['minimizations'] for r in rows)
        fs = [final_side(r) for r in rows]
        # retained-record params (every retained file carries the runner params)
        ret_files = glob.glob(os.path.join(RETRO, 'runs', inst, '*', 'retained', '*', '*.json'))
        par_bad = []
        for p in ret_files:
            d = json.load(open(p, encoding='utf-8'))
            q = d['params']
            if not (q['slpBelow'] == P['slpBelow'] and q['polishBelow'] == P['polishBelow'] and q['maxMin'] == P['maxMin']
                    and q['maxEvals'] == P['maxEvals'] and q['retainThr'] == P['retainThr'] and d['seed'] == seeds[d['family']]):
                par_bad.append(os.path.basename(p))
        summ = [json.load(open(os.path.join(RETRO, 'runs', inst, f, 'summary.json'), encoding='utf-8')) for f in ('uniform', 'grid', 'insert')]
        summ_ok = all(abs(x['L0'] - P['L0']) < 1e-15 and x['params']['slpBelow'] == P['slpBelow'] and x['params']['maxEvals'] == P['maxEvals']
                      and x['params']['maxMin'] == P['maxMin'] and x['params']['retainThr'] == P['retainThr'] for x in summ)
        # exact decisions
        dec = [json.load(open(p, encoding='utf-8')) for p in glob.glob(os.path.join(RETRO, 'exact', inst, '*_decision.json'))]
        hits = [d for d in dec if d.get('HIT')]
        hit_starts = sorted({'%s/s%s/k%s' % re.search(r'([a-z]+)_s(\d+)_k(\d+)', os.path.basename(d['source'])).groups() for d in hits})
        redisc = [d for d in hits if d.get('rediscovery_float_flag')]
        retained_names = sorted(os.path.splitext(os.path.basename(p))[0] for p in ret_files)
        decided_src = sorted(os.path.splitext(os.path.basename(d['source']))[0] for d in dec)
        undecided = [x for x in retained_names if x not in decided_src]
        k = len({h for h in hit_starts})
        w = (n * (n - 1) / 2) / (17 * 16 / 2)
        lo, hi = garwood(k)
        rate = k / (E * w) * 1e8
        res = {'starts_total': len(rows), 'problems': problems, 'per_family': per, 'evals_total': E,
               'minimizations_total': sum(v['minimizations'] for v in per.values()), 'cpu_s_total': sum(v['cpu_s'] for v in per.values()),
               'max_evals_per_start': maxev, 'max_minimizations_per_start': maxmin,
               'cap_bound_any_start': maxev >= P['maxEvals'] or maxmin >= P['maxMin'],
               'params_match_n_scaling_rule': rule_ok, 'retained_files': len(ret_files), 'retained_params_mismatch': par_bad,
               'last_call_summary_params_match_prereg': summ_ok,
               'decision_files': len(dec), 'retained_without_decision': undecided,
               'decisions_own_and_verifier_disagree': [d['source'] for d in dec if not d.get('own_and_verifier_agree')],
               'exact_HIT_records': len(hits), 'exact_HIT_distinct_starts': hit_starts, 'REDISCOVERY_records': len(redisc),
               'weight_w': w, 'hit_rate_per_1e8_eval_equiv': rate,
               'hit_rate_CI95': [lo / (E * w) * 1e8, hi / (E * w) * 1e8], 'count_CI95': [lo, hi],
               'float_final_side_classes': {
                   '<= new record + 1e-6': sum(1 for x in fs if x <= (5.82444461667405 if n == 28 else 5.93383346267692) + 1e-6),
                   '< T_prev - 1e-9': sum(1 for x in fs if x < (T28 if n == 28 else 5.93434180499654) - 1e-9),
                   'within 1e-9 of T_prev': sum(1 for x in fs if abs(x - (T28 if n == 28 else 5.93434180499654)) <= 1e-9),
                   'best': min(fs)}}
        out[inst] = res
    # n = 17 E1 rate of the same binary (cons-obst CMP1 raw records; hashes vs cons-obst MANIFEST)
    rows = []
    hashes = {}
    for fam in ('uniform', 'grid', 'insert'):
        p = os.path.join(CMP1, fam, 'starts.jsonl')
        hashes[fam] = sha(p)
        rows += [json.loads(line) for line in open(p, encoding='utf-8')]
    E17 = sum(r['evals'] for r in rows)
    hits17 = sum(1 for r in rows if 'L_slp' in r and abs(r['L_slp'] - U_FLOAT) <= 1e-9)
    hits17b = sum(1 for r in rows if final_side(r) <= U_FLOAT + 1e-6)
    r17 = hits17 / E17 * 1e8
    out['n17_CMP1'] = {'starts': len(rows), 'evals': E17, 'U_level_hits_slp_1e-9': hits17, 'final_side_le_U_plus_1e-6': hits17b,
                       'rate_per_1e8': r17, 'raw_sha256': hashes}
    n28 = out['n28']
    out['normalised_n28'] = {'rate_ratio': n28['hit_rate_per_1e8_eval_equiv'] / r17,
                             'CI95': [n28['hit_rate_CI95'][0] / r17, n28['hit_rate_CI95'][1] / r17],
                             'per_start_ratio': (1 / 300) / (hits17 / len(rows)),
                             'measured_cpu_weight_2.28_ratio': (1 / (n28['evals_total'] * 2.28) * 1e8) / r17,
                             'per_cpu_h_n28': 1 / (n28['cpu_s_total'] / 3600)}
    g = n28['float_final_side_classes']['within 1e-9 of T_prev']
    glo, ghi = garwood(g)
    w28 = 378 / 136
    out['normalised_n28_goebel_level'] = {'count': g, 'ratio': g / (n28['evals_total'] * w28) * 1e8 / r17,
                                          'CI95': [glo / (n28['evals_total'] * w28) * 1e8 / r17, ghi / (n28['evals_total'] * w28) * 1e8 / r17]}
    out['n29_upper95_normalised'] = out['n29']['hit_rate_CI95'][1] / r17
    out['prob_zero_hits_in_replicate_at_rate_1_per_300'] = math.exp(-1)
    with open(os.path.join(HERE, 'recount_result_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
