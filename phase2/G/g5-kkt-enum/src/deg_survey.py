"""Algebraic degree survey of L at KKT frameworks (FLOAT/PSLQ evidence).
part 'small': one representative per distinct (L-level, G1) for n = 5..11 (lowest L first, cap per n).
part 'n17':   lowest catalogued n=17 basins.
part 'neg':   negative controls (perturbed E1 value must give no relation).
Usage: python deg_survey.py part [cap]
"""
import sys, json, time
import numpy as np
import mpmath as mp
import hpsolve

part = sys.argv[1]
cap = int(sys.argv[2]) if len(sys.argv) > 2 else 30
out = open('../out/deg_survey_%s.jsonl' % part, 'a')


def run_one(tag, P, L, dps, maxdeg, maxcoeff):
    t0 = time.process_time()
    rec = dict(tag=tag, L=float(L))
    try:
        o = hpsolve.solve_config(P, L, dps=dps)
    except Exception as ex:
        rec.update(ok=False, err=repr(ex)[:200], cpu=time.process_time() - t0)
        return rec
    rec.update({k: v for k, v in o.items() if k != 'Lh'})
    if not o.get('ok') or abs(o.get('dL', 1)) > 1e-9 or o['newton_log10res'][-1] > -(dps - 40):
        rec['ok'] = False
        rec['cpu'] = time.process_time() - t0
        return rec
    mp.mp.dps = dps
    d, c = hpsolve.detect_degree2(o['Lh'], maxdeg=maxdeg, maxcoeff=maxcoeff)
    rec['degree'] = d
    rec['poly_desc'] = c
    if c is not None:
        rec['poly_resid_log10'] = float(mp.log10(abs(mp.polyval(c, o['Lh'])) + mp.mpf(10) ** (-dps)))
        rec['max_coeff_digits'] = max(len(str(abs(v))) for v in c)
    rec['maxdeg'] = maxdeg
    rec['cpu'] = time.process_time() - t0
    return rec


if part == 'small':
    for n in range(5, 12):
        try:
            R = [json.loads(l) for l in open('../out/samp_n%d.jsonl' % n)]
        except FileNotFoundError:
            continue
        K = [r for r in R if r.get('ok') and r.get('kkt') and r.get('canon')]
        reps = {}
        for r in sorted(K, key=lambda r: r['L']):
            key = (round(r['L'], 6), r['canon']['G1'])
            if key not in reps:
                reps[key] = r
        chosen = list(reps.values())[:cap]
        for r in chosen:
            X = np.array(r['X'])
            P = np.stack([X[:n], X[n:2 * n], X[2 * n:3 * n]], 1)
            rec = run_one('n%d_s%d' % (n, r['seed']), P, r['L'], dps=220, maxdeg=16, maxcoeff=10 ** 11)
            rec['n'] = n
            rec['G1'] = r['canon']['G1']
            out.write(json.dumps(rec) + '\n'); out.flush()
elif part == 'n17':
    d = json.load(open('../data/basins_all.json'))
    idx = sorted(range(len(d)), key=lambda i: d[i]['L'])[:cap]
    for i in idx:
        b = d[i]
        rec = run_one('B%03d' % i, np.array(b['sq']), b['L'], dps=420, maxdeg=24, maxcoeff=10 ** 15)
        rec['n'] = 17
        out.write(json.dumps(rec) + '\n'); out.flush()
elif part == 'neg':
    d = json.load(open('../data/basins_all.json'))
    b = d[0]
    o = hpsolve.solve_config(np.array(b['sq']), b['L'], dps=420)
    mp.mp.dps = 420
    for k, pert in enumerate((mp.mpf(10) ** -200, mp.mpf(10) ** -300, mp.sqrt(2) * mp.mpf(10) ** -150)):
        t0 = time.process_time()
        dg, c = hpsolve.detect_degree2(o['Lh'] + pert, maxdeg=24, maxcoeff=10 ** 15)
        out.write(json.dumps(dict(tag='neg%d' % k, degree=dg, found=c is not None, cpu=time.process_time() - t0)) + '\n')
        out.flush()
    t0 = time.process_time()
    dg, c = hpsolve.detect_degree2(o['Lh'], maxdeg=24, maxcoeff=10 ** 15)
    out.write(json.dumps(dict(tag='pos_E1', degree=dg, cpu=time.process_time() - t0)) + '\n')
out.close()
print('done', part)
