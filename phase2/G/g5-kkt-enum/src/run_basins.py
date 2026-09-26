"""Stress/framework census of all catalogued n=17 KKT basins (basins_all.json).  FLOAT."""
import json, sys, time
import numpy as np
import frame

src = '../data/basins_all.json'
d = json.load(open(src))
out = open('../out/basins_frames.jsonl', 'w')
t0 = time.process_time()
for idx, b in enumerate(d):
    P = np.array(b['sq'], float)
    L = float(b['L'])
    a = frame.analyse(P, L, tol=1e-7)
    if a.get('kkt'):
        a['canon'] = frame.canonical_hashes(P, L, tol=1e-7)
    a['id'] = 'B%03d' % idx
    a['b_n_stressed'] = b.get('n_stressed')
    a['b_n_rattler'] = b.get('n_rattler')
    out.write(json.dumps(a) + '\n')
    out.flush()
out.close()
print('cpu', time.process_time() - t0)
