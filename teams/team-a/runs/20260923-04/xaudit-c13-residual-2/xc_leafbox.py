"""xc_leafbox.py -- independent replay of the producer's '17-deg leaf boxes (resolution artefact)' witness.
Reads the 16 unrefuted leaf boxes of the producer's exploration shard (read-only data file; only the
exact box data are used, no code), and runs the AUDITOR's certifier (xc_cert.py, fold mode, unranked:
the slots are the corner labels of the symmetric root, so no rank order is used) on each leaf box as a
root, with ALL container-allowed site tuples (no inherited refutations), at minexp 9, tau width 1/16000.
If every leaf box closes, the leaves contain no configuration satisfying P3 + FOLD-HM + SIDE + distinct
sites + container (valid under PIN', tilts <= 17 deg) -- i.e. the leaves were a resolution effect.
Caveat: these boxes lie in [16.9, 17.0x] deg (the producer's outward-rounded tau); PIN' is certified up to
the rotation 2 atan(tau_upper(17)) (xc_facts.py) and its inequalities have margin (d cos + s sin <= 0.9941).
usage: python3 xc_leafbox.py SHARD.json OUT.json"""
import sys, json, time
from fractions import Fraction as Fr
import xc_cert as X
from xc_trig import tau_upper

J = json.load(open(sys.argv[1]))
X.set_grid('A')
res = []
t0 = time.time()
tmax = tau_upper(17)
for li, L in enumerate(J['leaves']):
    node = [X.deser(o) for o in L['opts']]
    over = max(Fr(o[1]) for o in L['opts']) - tmax
    S = X.Search('fold', False, Fr(1, 2 ** 9), Fr(1, 16000))
    stack = [(node, X.all_sites(node, 0), X.all_sites(node, 1))]
    while stack:
        nd, XS, YS = stack.pop(); S.nodes += 1
        ok, XS, YS = S.refute(nd, XS, YS)
        if ok:
            continue
        ch = S.split(nd)
        if ch is None:
            S.leaves.append([o.ser() for o in nd]); continue
        for c in ch:
            stack.append((c, XS, YS))
    res.append({'leaf': li, 'nodes': S.nodes, 'stat': S.stat, 'n_leaves': len(S.leaves),
                'tau1_minus_tau_upper17': str(over)})
    print('leaf', li, 'nodes', S.nodes, 'stat', S.stat, 'open leaves', len(S.leaves),
          'tau1 - tau_upper(17) = %.3g' % float(over), flush=True)
allc = all(r['n_leaves'] == 0 for r in res)
json.dump({'source': sys.argv[1], 'results': res, 'all_closed': allc, 'code': X.code_hash(),
           'elapsed': time.time() - t0}, open(sys.argv[2], 'w'))
print('XC_LEAFBOX', 'ALL CLOSED' if allc else 'NOT ALL CLOSED', 'elapsed %.1f' % (time.time() - t0))
