"""Cheap funnel label for ALL 663 transit records (FLOAT): nearest catalogued basin (levels <= U+0.0075, all variants) by the
D4 x permutation matching cost of passes.match (centres + wrapped angles).  Validated against the polished basin of the
51 census records.  -> runs/label_all.json"""
import sys, os, json, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from passes import to_X, match, BAS, U
from nlp import normalize

ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit'
n = 17
bas = [b for b in json.load(open(BAS)) if b['L'] <= U + 0.0075]
refs = [('%.6f' % b['L'], to_X(b['sq'])) for b in bas]
d = np.load(ME + '/data/transit663.npz')
lab = []
for k in range(len(d['L'])):
    Xr = d['X'][k]
    X0, L0 = normalize(np.concatenate([Xr[:, 0], Xr[:, 1], Xr[:, 2]]))
    best = None
    for lv, R in refs:
        c, _ = match(X0, R)
        if best is None or c < best[0]:
            best = (c, lv)
    lab.append(dict(k=k, L0U=float(L0 - U), label=best[1], cost=float(best[0])))
cen = {json.loads(l)['k']: '%.6f' % json.loads(l)['Lpol'] for l in open(ME + '/runs/census.jsonl')}
agree = sum(1 for x in lab if x['k'] in cen and x['label'] == cen[x['k']])
cnt = collections.Counter(x['label'] for x in lab)
below = collections.Counter(x['label'] for x in lab if x['L0U'] < 0.01)
out = dict(n=len(lab), validation_agree=agree, validation_n=len(cen), counts=cnt.most_common(), counts_below_U_plus_0p01=below.most_common(),
           n_below=sum(1 for x in lab if x['L0U'] < 0.01), labels=lab)
json.dump(out, open(ME + '/runs/label_all.json', 'w'))
print('validation', agree, '/', len(cen)); print('all', cnt.most_common()); print('below U+0.01', sum(below.values()), below.most_common())
