"""Growth of realised KKT framework counts with n and extrapolation to n=17 (FLOAT counts, VERMUTUNG extrapolation).
Uses the equal-effort statistics (first 500 KKT samples per n) and the full-sample statistics."""
import json, math
import numpy as np

S = json.load(open('../out/samples_summary.json'))
ns = sorted(int(a) for a in S if a.isdigit())
rows = []
series = {'eq_S': [], 'eq_chao1': [], 'eq_levels': [], 'full_S': [], 'full_chao1': [], 'full_levels': []}
nn = []
for n in ns:
    s = S[str(n)]
    f5 = s.get('first500')
    rows.append(dict(n=n, runs=s['runs'], kkt=s['kkt'], L_min=s['L_min'], s_n=s['s_n'], hits=s['hits_s_n'], below=s['below_s_n'],
                     levels=s['L_levels'], G0=s['G0']['S_obs'], G1=s['G1']['S_obs'], G1_f1=s['G1']['f1'], G1_f2=s['G1']['f2'],
                     G1_chao1=s['G1']['chao1'], G2=s['G2']['S_obs'], first500=f5,
                     at_opt=s['win_0']['S_obs'], rel005=s['rel_0.005']['S_obs'], rel02=s['rel_0.02']['S_obs'],
                     rel05=s['rel_0.05']['S_obs']))
    if n >= 5 and f5:
        nn.append(n)
        series['eq_S'].append(f5['S_obs']); series['eq_chao1'].append(f5['chao1']); series['eq_levels'].append(f5['levels'])
        series['full_S'].append(s['G1']['S_obs']); series['full_chao1'].append(s['G1']['chao1'])
        series['full_levels'].append(s['L_levels'])
nn = np.array(nn)
fits = {}
for name, y in series.items():
    y = np.array(y, float)
    A = np.vstack([nn, np.ones(len(nn))]).T
    coef, *_ = np.linalg.lstsq(A, np.log(y), rcond=None)
    slope, icpt = coef
    fits[name] = dict(growth_per_square=round(math.exp(slope), 3), pred17=float(math.exp(icpt + 17 * slope)),
                      values=[float(v) for v in y])
out = dict(table=rows, n_used=[int(v) for v in nn], fits=fits,
           note='sampling counts are lower bounds (non-saturated accumulation); extrapolation is VERMUTUNG')
json.dump(out, open('../out/growth_fit.json', 'w'), indent=1)
for r in rows:
    print(r)
for k, v in fits.items():
    print(k, v)
