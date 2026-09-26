"""Collect S2.3 results into tables (results/summary23.json, results/summary23.md).  FLOAT throughout."""
import os, sys, json, glob, math
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
LORDER = ['4.640020', '4.66', 'Um2e-3', 'Um1e-4']
LVAL = {'4.640020': 4.640020, '4.66': 4.66, 'Um2e-3': 4.675530093604551 - 0.002, 'Um1e-4': 4.675530093604551 - 1e-4}
PROFS = ['E1', 'Burns', 'S007', 'cross_pert', 'T4', 'Trump11']


def fmt(x):
    if x is None:
        return '-'
    if isinstance(x, float):
        if x == 0:
            return '0'
        if abs(x) >= 1e4 or abs(x) < 1e-2:
            return '%.2e' % x
        return '%.3g' % x
    return str(x)


def load(kind):
    out = []
    for f in sorted(glob.glob(os.path.join(BASE, 'results', kind, '*.json'))):
        try:
            out.append(json.load(open(f)))
        except Exception:
            pass
    return out


def main():
    est = load('est')
    rows = []
    for s in est:
        c = s['config']
        reps = s['repeats']
        rv = sorted(q['relvar_over_N'] for q in reps)
        sh = max(q['max_share'] for q in reps)
        hill = {}
        try:
            import numpy as np
            X = np.load(os.path.join(BASE, 'raw', s['name'] + '.npz'))['X'].ravel()
            xs = np.sort(X)[::-1]
            for kk in (100, 500):
                if len(xs) > kk + 1 and xs[kk] > 0:
                    hill[kk] = float(1.0 / np.mean(np.log(xs[:kk]) - np.log(xs[kk])))
            med = float(np.median(X))
        except Exception:
            med = None
        rows.append(dict(hill_alpha=hill, median_single_dive=med, name=s['name'], profile=c['profile'], Ltag=c['Ltag'], L=c['L'], variant=c['variant'] +
                         ('(r=%g)' % c['r'] if 'r' in c and c['variant'] == 'c' else ''), N=s['N'], R=s['R'],
                         est_mean=s['est_mean'], est_min=s['est_min'], est_max=s['est_max'],
                         reps=[q['estimate'] for q in reps],
                         max_over_min=s['max_over_min'], relvarN_min=rv[0], relvarN_max=rv[-1],
                         relvar_med=sorted(q['sample_relvar'] for q in reps)[len(reps) // 2], max_share=sh,
                         typical=s['regime_typical_relvarN_lt_0p1'], s21go=s['regime_s21_go'],
                         markov=s['markov_lower_bound_k2'], markov_conf=s['markov_conf'],
                         dive_len=sum(q['mean_dive_len'] for q in reps) / len(reps), ms_node=s['ms_per_node_cpu'],
                         ms_dive=s['ms_per_dive_cpu'], cpu_s=s['cpu_s'], closed_var=s['closed_variant_dives'],
                         ends=s['end_outcomes'], desc=s.get('variant_desc'),
                         cost_cpu_h=s['est_mean'] * s['ms_per_node_cpu'] / 1e3 / 3600))
    rows.sort(key=lambda r: (PROFS.index(r['profile']) if r['profile'] in PROFS else 99,
                             LORDER.index(r['Ltag']) if r['Ltag'] in LORDER else -1, r['variant']))
    # L*(1e10) per (profile, variant) and per profile (best variant)
    lstar = {}
    for r in rows:
        if r['Ltag'] not in LORDER:
            continue
        key = (r['profile'], r['variant'])
        lstar.setdefault(key, {})[r['Ltag']] = r['est_mean']
    Ls = {}
    for key, d in lstar.items():
        ok = [t for t in LORDER if t in d and d[t] <= 1e10]
        Ls['%s|%s' % key] = dict(estimates={t: d[t] for t in LORDER if t in d},
                                 Lstar=(max(ok, key=lambda t: LVAL[t]) if ok else None))
    ss = load('ss'); sub = load('sub')
    json.dump(dict(est=rows, lstar=Ls, ss=[dict(name=s['name'], est_mean=s['est_mean'], est_min=s['est_min'],
                                                 est_max=s['est_max'], budget=s['budget_nodes_per_repeat'],
                                                 reps=s['repeats'], cpu_s=s['cpu_s']) for s in ss],
                   sub=[{k: v for k, v in s.items() if k not in ('subtrees', 'suffix_means')} for s in sub]),
              open(os.path.join(BASE, 'results', 'summary23.json'), 'w'), indent=1)
    L = []
    L.append('| profile | L | variant | N x R | estimates per repeat | mean | Markov lower bound (conf) | relvar/N (min-max) | max dive share | tail index alpha (Hill, k=100/500) | typical? | S2.1 Go-regime? | closed by variant (dives) | dive len | ms/node | CPU s | cost of mean (CPU-h) |')
    L.append('|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|')
    for r in rows:
        L.append('| %s | %s | %s | %dx%d | %s | %s | %s (%.3f) | %s-%s | %.2f | %s | %s | %s | %d | %.1f | %.3f | %.0f | %s |' % (
            r['profile'], r['Ltag'], r['variant'], r['N'], r['R'], ', '.join(fmt(v) for v in r['reps']), fmt(r['est_mean']),
            fmt(r['markov']), r['markov_conf'], fmt(r['relvarN_min']), fmt(r['relvarN_max']), r['max_share'],
            '/'.join('%.2f' % r['hill_alpha'][k] for k in sorted(r['hill_alpha'])) or '-',
            'yes' if r['typical'] else 'NO', 'yes' if r['s21go'] else 'no', r['closed_var'], r['dive_len'],
            r['ms_node'], r['cpu_s'], fmt(r['cost_cpu_h'])))
    L.append('')
    L.append('| profile/variant | ' + ' | '.join(LORDER) + ' | L*(1e10) |')
    L.append('|---|' + '---|' * (len(LORDER) + 1))
    for k, v in sorted(Ls.items()):
        L.append('| %s | %s | %s |' % (k, ' | '.join(fmt(v['estimates'].get(t)) for t in LORDER), v['Lstar'] or '< 4.640020 (none in window)'))
    if ss:
        L.append('')
        L.append('| SS config | budget nodes/repeat | estimates per repeat | mean | CPU s |')
        L.append('|---|---|---|---|---|')
        for s in ss:
            L.append('| %s | %d | %s | %s | %.0f |' % (s['name'], s['budget_nodes_per_repeat'],
                                                     ', '.join(fmt(q['estimate']) for q in s['repeats']), fmt(s['est_mean']), s['cpu_s']))
    if sub:
        L.append('')
        L.append('| subtree calibration | depth d | #subtrees | censored | pooled ratio pred/exact | median ratio | q10-q90 | frac within x3 | pass | CPU s |')
        L.append('|---|---|---|---|---|---|---|---|---|---|')
        for s in sub:
            L.append('| %s | %d | %d | %d | %s | %s | %s-%s | %s | %s | %.0f |' % (
                s['name'], s['d'], s['n_sub'], s['censored'], fmt(s['pooled_ratio']), fmt(s['median_ratio']),
                fmt(s['q10_ratio']), fmt(s['q90_ratio']), fmt(s['frac_within_3']), s['pass_factor3'], s['cpu_s']))
    open(os.path.join(BASE, 'results', 'summary23.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
