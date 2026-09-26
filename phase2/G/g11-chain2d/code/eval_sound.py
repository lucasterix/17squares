"""soundness + tightness of the universal candidates on genuine packings:
basins (194), catalogue (all), stratified sample of C path records.
usage: python eval_sound.py OUT.jsonl NPATH NFULL
  NPATH = number of path records (stratified by L-U), NFULL = how many configurations also get b1 and uv (slow)."""
import sys, json, glob, math, time, random
import numpy as np
from g11core import normalize, min_sep
from data import load_basins, load_catalogue, X_to_P, BASE, U
from candidates import evaluate

out = sys.argv[1]; NPATH = int(sys.argv[2]); NFULL = int(sys.argv[3])
random.seed(20260926)
items = []
for k, (P, L) in enumerate(load_basins()):
    items.append(('basin', k, P, L))
for k, (P, L, r) in enumerate(load_catalogue()):
    items.append(('cat', k, P, L))
# path records: reservoir by L bins
bins = [0, 0.001, 0.003, 0.01, 0.03, 0.1, 0.3, 10]
res = {b: [] for b in range(len(bins) - 1)}
cnt = {b: 0 for b in range(len(bins) - 1)}
cap = max(1, NPATH // (len(bins) - 1))
for fn in sorted(glob.glob(BASE + '/phase1/C/runs/*_path.jsonl')):
    for ln, line in enumerate(open(fn)):
        try:
            r = json.loads(line)
        except Exception:
            continue
        d = r['Lsq'] - U
        b = next((t for t in range(len(bins) - 1) if bins[t] <= d < bins[t + 1]), None)
        if b is None:
            continue
        cnt[b] += 1
        if len(res[b]) < cap:
            res[b].append((fn.split('/')[-1], ln, r['X']))
        else:
            q = random.randrange(cnt[b])
            if q < cap:
                res[b][q] = (fn.split('/')[-1], ln, r['X'])
for b in res:
    for (fn, ln, X) in res[b]:
        P, L = normalize(X_to_P(X))
        items.append(('path:' + fn, ln, P, L))
print('items', len(items), 'path bin counts', cnt, flush=True)
full_idx = set(random.sample(range(len(items)), min(NFULL, len(items))))   # these get b1 and uv
b1_idx = set(range(194)) | set(random.sample(range(194, len(items)), min(150, len(items) - 194)))
t0 = time.time()
with open(out, 'w') as fo:
    for idx, (src, k, P, L) in enumerate(items):
        which = ('ac_sat', 'ac_dplus', 'lp_sat', 'lp_dplus')
        if idx in full_idx:
            which = which + ('b1', 'uv')
        elif idx in b1_idx:
            which = which + ('b1',)
        ms = min_sep(P, L)
        try:
            ev = evaluate(P, L, which)
        except Exception as e:
            ev = {'error': repr(e)}
        rec = {'src': src, 'k': k, 'L': L, 'minsep': ms}
        rec.update({a: (float(b) if b is not None else None) for a, b in ev.items() if a != 'error'})
        if 'error' in ev:
            rec['error'] = ev['error']
        fo.write(json.dumps(rec) + '\n')
        if idx % 20 == 0:
            fo.flush()
            print(idx, round(time.time() - t0, 1), flush=True)
print('done', time.time() - t0, flush=True)
