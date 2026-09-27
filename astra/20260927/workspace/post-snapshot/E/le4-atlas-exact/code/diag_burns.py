"""FLOAT diagnosis: Burns variants that are in the S4.2 pocket (h-word) type but not in the full 11-square S4.2 type.
Given the verified pocket embedding (roles of 3,14,11,10,4,9,13,16), choose the chain squares 1, 6, 8 among the remaining
squares maximising the smallest chain-link margin (L2 14->1, L3 1->4, L4 4->6, L5 6->8) with angle windows relaxed to 1 deg,
and report which condition fails."""
import sys, json, math, itertools, collections
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact/code')
from lib import *
T = make_types(); t = T['BURNS11']
A = load_atlas()
MA = json.load(open(ME + '/runs/member_arb.json'))['records']
cnt = collections.Counter(); rows = []
for r in MA:
    if r['level'] != '4.677648':
        continue
    if any(e['type'] == 'BURNS11' and e['ok_r0'] for e in r['emb']):
        continue
    pe = [e for e in r['emb'] if e['type'] == 'POCKET8' and e['ok_r0']][0]
    v = A[r['idx']]; g = tuple(pe['g'])
    Pg = d4_float(v['P'], v['L'], g)
    base = {int(k): x for k, x in pe['roles'].items()}
    rest = [i for i in range(17) if i not in base.values()]
    best = None
    for a, b, c in itertools.permutations(rest, 3):
        roles = dict(base); roles[1] = a; roles[6] = b; roles[8] = c
        sl, ph = slacks_f(t, Pg, roles, t['domains'][0])
        m = min(sl['T2'], sl['T3'], sl['T4'] * 10)
        if best is None or m > best[0]:
            best = (m, sl, roles)
    m, sl, roles = best
    bad = {k: round(x, 4) for k, x in sl['T4_by_link'].items() if x <= 1e-9}
    key = ('T2<=0 ' if sl['T2'] <= 0 else '') + ('T3<=0 ' if sl['T3'] <= 0 else '') + 'cells<=0: ' + ','.join(sorted(bad))
    cnt[key] += 1
    rows.append(dict(idx=r['idx'], id0=r['id0'], T2=sl['T2'], T3=sl['T3'], bad=bad))
for k, c in cnt.items():
    print(c, k)
print('examples', rows[:3])
json.dump(dict(counts=cnt, rows=rows), open(ME + '/runs/diag_burns.json', 'w'), indent=1)
