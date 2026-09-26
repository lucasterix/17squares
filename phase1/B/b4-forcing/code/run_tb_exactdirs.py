"""[exact face-normal directions added to the direction set] Apply grammar C3+k (k = 0,1,2,3; turnbudget.py) to every catalogued basin below 4.70 (b2 items), FLOAT.
Writes runs/tb.json and prints a table.  Sanity: k=0 must reproduce b2's C3 slack up to the slop-free propagation;
k large must approach b2's C4 slack (out/c4.json)."""
import sys, os, json, time, math
import numpy as np
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
B2 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census'
sys.path.insert(0, os.path.join(B2, 'src'))
sys.path.insert(0, HERE)
from run_census import load_items  # noqa: E402
from cclib import normalize  # noqa: E402
import turnbudget as TB  # noqa: E402

U = 4.675530093604550951634
cen = {r['id']: r for r in json.load(open(os.path.join(B2, 'census.json')))['records']}
c4 = {r['id']: r for r in json.load(open(os.path.join(B2, 'out', 'c4.json')))}
items = [it for it in load_items(4.70) if it['id'] in cen]
out = []
t0 = time.time()
for it in items:
    P, L, w, h = normalize(np.array(it['P'], float))
    EX = sorted({round(math.degrees(t) % 90.0, 9) for t in P[:, 2] if min(math.degrees(t) % 90.0, 90 - math.degrees(t) % 90.0) > 0.05})
    EX = tuple(EX + [x + 90.0 for x in EX])
    rec = dict(id=it['id'], L=L, cls=cen[it['id']]['mechanism'], c3_b2=cen[it['id']]['best_chain_slack'],
               c4_b2=c4.get(it['id'], {}).get('slack'))
    for k in (0, 1, 2, 3):
        r = TB.budget_chain(P, L, k, extra_deg=EX)
        rec['k%d' % k] = r['slack']
        rec['k%d_nsq' % k] = len(r['squares'])
        rec['k%d_nexact' % k] = r['n_exact']
        rec['k%d_conv' % k] = r['converged']
        if k == 1:
            rec['k1_turns'] = r['turns']
            rec['k1_squares'] = r['squares']
    out.append(rec)
json.dump(out, open(os.path.join(HERE, '..', 'runs', 'tb_exactdirs.json'), 'w'), indent=1)
print('items', len(out), 'time %.1f s' % (time.time() - t0))
print('%-8s %-10s %-3s %-9s %-9s %-9s %-9s %-9s %-9s %s' % ('id', 'L', 'cls', 'C3(b2)', 'k0', 'k1', 'k2', 'k3', 'C4(b2)', 'margin L-U'))
for r in out:
    f = lambda x: ('%.2e' % x) if x is not None else '-'
    print('%-8s %.7f %-3s %-9s %-9s %-9s %-9s %-9s %-9s %.4f' % (r['id'], r['L'], r['cls'], f(r['c3_b2']), f(r['k0']), f(r['k1']),
                                                                f(r['k2']), f(r['k3']), f(r['c4_b2']), r['L'] - U))
