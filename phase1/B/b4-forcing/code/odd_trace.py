import sys, json, math
import numpy as np
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/src'); sys.path.insert(0, '.')
from cclib import normalize, best_straight_chain, signed_tilt_deg
import turnbudget as TB
from multichain import direction_set
rows = [json.loads(l) for l in open('../runs/chainbreak_w0.jsonl')]
odd = [r for r in rows if r.get('maxover', 1) < 1e-11 and abs(r['L'] - 4.6881034) < 1e-6 and r.get('c3p2', 0) > 1e-6]
r = odd[-1]
P, L, w, h = normalize(np.array(r['P'], float))
print('L', L, 'tilts', [round(signed_tilt_deg(t), 4) for t in P[:, 2]])
print('D', direction_set(P))
st = best_straight_chain(P, L, step_deg=0.05)
print('straight bound', st['bound'], 'phi', st['phi'], 'mirror', st['mirror'])
print('trace', st['trace'])
for k in (1, 2, 3):
    q = TB.budget_chain(P, L, k)
    print('k', k, 'slack %.3e' % q['slack'], 'dir', q['dir'], 'sq', q['squares'], 'nexact', q['n_exact'])
