"""FLOAT: adversarial minimum over the angle box (positions FREE, full single-normal separation type of the record, all 136
pairs typed) of the exact fixed-angle LP value.  Upper estimate of the type-fixed box minimum (true value can only be lower).
Also the LP value at the record's own angles.  usage: advbox.py <perm_seed> <start> <stop> <w_list_rad> <out.jsonl>"""
import sys, os, json, time, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lpbox import Word, adv_min, full_type, U, n
from nlp import normalize, min_gap

ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit'
seed, A, B = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
WL = [float(v) for v in sys.argv[4].split(',')]
OUT = sys.argv[5]
d = np.load(ME + '/data/transit663.npz')
perm = np.random.default_rng(seed).permutation(len(d['L']))
done = set()
if os.path.exists(OUT):
    for line in open(OUT):
        done.add(json.loads(line)['k'])
for k in perm[A:B]:
    k = int(k)
    if k in done:
        continue
    t0 = time.process_time()
    Xr = d['X'][k]
    X0, L0 = normalize(np.concatenate([Xr[:, 0], Xr[:, 1], Xr[:, 2]]))
    th = X0[2 * n:]
    W = Word([a[:3] for a in full_type(X0)])
    row = dict(k=k, L0=L0, v0=W.value(th), adv={}, genuine={})
    rng = np.random.default_rng(k)
    for w in WL:
        b, x, ne = adv_min(W, th, w, rng)
        v, z = W.value(th + x, want_x=True)
        mg = min_gap(np.concatenate([z[:n], z[n:2 * n], th + x])) if z is not None else None
        row['adv']['%.6f' % w] = b
        row['genuine']['%.6f' % w] = mg
        if b < U - 1e-9 and mg is not None and mg > -1e-9:
            row['ALERT'] = True
    row['cpu'] = time.process_time() - t0
    with open(OUT, 'a') as f:
        f.write(json.dumps(row) + '\n')
