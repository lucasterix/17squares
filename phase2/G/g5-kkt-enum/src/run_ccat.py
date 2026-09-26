"""Framework census of campaign-C catalogue entries (n=17; X = [x_0..x_16, y_0..y_16, t_0..t_16]).  FLOAT."""
import json, time
import numpy as np
import frame
out = open('../out/ccat_frames.jsonl', 'w')
t0 = time.process_time()
for idx, l in enumerate(open('../data/c_catalogue.jsonl')):
    r = json.loads(l)
    n = 17
    X = np.array(r['X'], float)
    P = np.stack([X[:n], X[n:2 * n], X[2 * n:3 * n]], 1)
    L = float(r['L'])
    a = frame.analyse(P, L, tol=1e-7, want_hash=False)
    rec = dict(idx=idx, L=L, graph=r.get('graph'), dedup=r.get('dedup'))
    for k in ('kkt', 'kkt_all_selections', 'n_stressed', 'n_rattler', 'm_support', 'dim_flex1', 'dim_stress'):
        rec[k] = a.get(k)
    if a.get('kkt'):
        rec['canon'] = frame.canonical_hashes(P, L, tol=1e-7)
    out.write(json.dumps(rec) + '\n'); out.flush()
print('cpu', time.process_time() - t0)
