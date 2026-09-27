"""Structure of transit records (FLOAT): basin level of the polished record, tilt groups, contacts, box minima.
usage: structure.py <census.jsonl> -> prints summary and writes runs/structure_summary.json"""
import sys, os, json, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nlp import n, U, pair_gaps, tilts_deg, normalize

ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit'
BAS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-structure/basins_all.json'
NAMES = {4.675530: 'E1', 4.677648: 'Burns', 4.678575: 'L3', 4.678926: 'M2', 4.680125: 'Cantrell', 4.682461: 'X000', 4.682975: 'B012'}
lev = sorted(set(round(b['L'], 6) for b in json.load(open(BAS))))
R = [json.loads(l) for l in open(sys.argv[1])]
d = np.load(ME + '/data/transit663.npz')


def name(L):
    j = int(np.argmin([abs(L - v) for v in lev]))
    if abs(L - lev[j]) < 3e-6:
        return NAMES.get(lev[j], '%.6f' % lev[j])
    return 'new:%.6f' % L


def groups(t, tol=1.0):
    t = sorted(t)
    out = []
    for v in t:
        if out and v - out[-1][-1] <= tol:
            out[-1].append(v)
        else:
            out.append([v])
    return [(round(float(np.mean(g)), 2), len(g)) for g in out]


cnt = collections.Counter(); rows = []
for r in R:
    nm = name(r['Lpol']); cnt[nm] += 1
    Xr = d['X'][r['k']]
    X0, L0 = normalize(np.concatenate([Xr[:, 0], Xr[:, 1], Xr[:, 2]]))
    G = pair_gaps(X0); nc = int((G[np.triu_indices(n, 1)] < 1e-6).sum())
    Xp = np.array(r['Xpol']); Gp = pair_gaps(Xp); ncp = int((Gp[np.triu_indices(n, 1)] < 1e-6).sum())
    rows.append(dict(k=r['k'], basin=nm, L0U=r['L0'] - U, LpolU=r['Lpol'] - U, dth=r['pol_dtheta_max_deg'], nc=nc, ncp=ncp,
                     m1=r['m_typed']['%.6f' % np.radians(1.0)][0] - U, m2=r['m_typed']['%.6f' % np.radians(2.0)][0] - U,
                     f1=(r['m_free'].get('%.6f' % np.radians(1.0), [np.nan])[0] - U), f2=(r['m_free'].get('%.6f' % np.radians(2.0), [np.nan])[0] - U),
                     m003=r['m_typed']['0.003000'][0] - U,
                     g0=groups(tilts_deg(X0)), gp=groups(tilts_deg(Xp))))
print('n', len(R), 'basins of polished records:', cnt.most_common())
A = lambda key: np.array([x[key] for x in rows])
for key in ('L0U', 'LpolU', 'dth', 'nc', 'ncp', 'm003', 'm1', 'm2', 'f1', 'f2'):
    v = A(key); print('%-6s min %.5g q10 %.5g med %.5g q90 %.5g max %.5g' % (key, v.min(), *np.quantile(v, [.1, .5, .9]), v.max()))
print('box min (typed) > U at 1 deg:', int((A('m1') > 0).sum()), '/', len(rows), ' at 2 deg:', int((A('m2') > 0).sum()),
      ' free 1 deg:', int((A('f1') > 0).sum()), ' free 2 deg:', int((A('f2') > 0).sum()), '(NLP local minima = upper estimates)')
print('box min at 1 deg minus basin level: min %.2e' % (A('m1') - A('LpolU')).min())
per = collections.defaultdict(list)
for x in rows:
    per[x['basin']].append(x)
summ = {}
for b, xs in per.items():
    summ[b] = dict(n=len(xs), L0U_med=float(np.median([x['L0U'] for x in xs])), dth_med=float(np.median([x['dth'] for x in xs])),
                   m1_min=float(min(x['m1'] for x in xs)), f2_min=float(min(x['f2'] for x in xs)), nc_med=float(np.median([x['nc'] for x in xs])),
                   ncp_med=float(np.median([x['ncp'] for x in xs])), example_groups_record=xs[0]['g0'], example_groups_basin=xs[0]['gp'])
    print(b, json.dumps(summ[b]))
json.dump(dict(n=len(R), basins=cnt.most_common(), per_basin=summ, rows=rows), open(ME + '/runs/structure_summary.json', 'w'))
