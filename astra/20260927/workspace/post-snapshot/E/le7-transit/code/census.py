"""Transit census (FLOAT).  For a seeded random sample of the 663 transit records:
  free polish (basin level of the record itself), typed box minima m_tau(w), free box minima m_free(w).
usage: census.py <nsample> <seed> <out.jsonl>   (appends; skips records already done)"""
import sys, os, json, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nlp import n, U, normalize, polish_free_robust, polish_typed, single_type, tilts_deg, min_gap

ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit'
NS, SEED, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
d = np.load(ME + '/data/transit663.npz')
rng = np.random.default_rng(SEED)
order = rng.permutation(len(d['L']))[:NS]
done = set()
if os.path.exists(OUT):
    for line in open(OUT):
        done.add(json.loads(line)['k'])
W_T = [0.0, 0.003, float(np.radians(0.5)), float(np.radians(1.0)), float(np.radians(2.0))]
W_F = [float(np.radians(1.0)), float(np.radians(2.0))] if os.environ.get('CENSUS_FREE','1') == '1' else []
t_all = time.process_time()
for k in order:
    k = int(k)
    if k in done:
        continue
    t0 = time.process_time()
    Xr = d['X'][k]
    X0, L0 = normalize(np.concatenate([Xr[:, 0], Xr[:, 1], Xr[:, 2]]))
    th = X0[2 * n:].copy()
    row = dict(k=k, idx=int(d['idx'][k]), L0=L0, mingap0=min_gap(X0))
    o = polish_free_robust(X0)
    row['Lpol'] = o['L']; row['pol_over'] = o['maxover']
    dth = np.degrees(o['X'][2 * n:] - th)
    row['pol_dtheta_max_deg'] = float(np.abs(dth).max()); row['pol_dtheta_l1_deg'] = float(np.abs(dth).sum())
    row['Xpol'] = [float(v) for v in o['X']]
    typ = single_type(X0)
    row['ntyp'] = len(typ)
    row['m_typed'] = {}
    for w in W_T:
        ot = polish_typed(X0, typ, th - w, th + w)
        row['m_typed']['%.6f' % w] = [ot['L'], ot['maxviol'], ot['genuine_maxover']]
    row['m_free'] = {}
    for w in W_F:
        of = polish_free_robust(X0, th - w, th + w)
        row['m_free']['%.6f' % w] = [of['L'], of['maxover']]
    row['cpu'] = time.process_time() - t0
    with open(OUT, 'a') as f:
        f.write(json.dumps(row) + '\n')
print('done cpu', time.process_time() - t_all)
