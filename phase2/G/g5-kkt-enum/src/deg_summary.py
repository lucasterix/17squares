"""Summarise the PSLQ degree survey (FLOAT)."""
import json, collections
out = {}
for part in ('neg', 'small', 'n17'):
    try:
        R = [json.loads(l) for l in open('../out/deg_survey_%s.jsonl' % part)]
    except FileNotFoundError:
        continue
    out[part] = R
print('== negative/positive controls')
for r in out.get('neg', []):
    print(r)
print('== small n')
bys = collections.defaultdict(list)
for r in out.get('small', []):
    bys[r['n']].append(r)
summ = {}
for n in sorted(bys):
    R = bys[n]
    ok = [r for r in R if r.get('ok') is not False and 'degree' in r]
    degs = collections.Counter(r['degree'] if r['degree'] is not None else '>16' for r in ok)
    summ[n] = dict(tested=len(R), refined=len(ok), degrees=dict(degs),
                   cpu=round(sum(r.get('cpu', 0) for r in R), 1))
    print(n, summ[n])
    for r in sorted(ok, key=lambda r: r['L'])[:6]:
        print('   L=%.9f deg=%s poly=%s' % (r['L'], r['degree'], r.get('poly_desc')))
print('== n=17 basins')
n17 = []
for r in out.get('n17', []):
    n17.append(dict(tag=r['tag'], L=r['L'], ok=r.get('ok'), degree=r.get('degree'), m_hat=r.get('m_hat'), s_hat=r.get('s_hat'),
                    pins=r.get('n_pins'), dL=r.get('dL'), cpu=round(r.get('cpu', 0), 1),
                    poly=r.get('poly_desc') if r.get('degree') is not None and r.get('degree') <= 8 else
                    ('deg %s, max coeff digits %s' % (r.get('degree'), r.get('max_coeff_digits')) if r.get('degree') else None)))
    print(n17[-1])
json.dump(dict(small=summ, n17=n17, neg=out.get('neg', [])), open('../out/deg_summary.json', 'w'), indent=1)
