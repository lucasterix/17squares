"""DISCOVERY ONLY: dense-probe float run with a small node limit; prints undecided/feasible cases.
usage: python dense_diag.py M chunk nchunks max_nodes"""
import sys, time
import refined_dense_float as DF
RS = DF.RS; G = DF.G
m, chunk, nch, mx = (int(v) for v in sys.argv[1:5])
pats = RS.patterns(m)
t0 = time.time(); stats = {}
for idx, p in enumerate(pats):
    if idx % nch != chunk:
        continue
    Js = [set(p['P1']), set(p['P2']), set(p['P3'])] + [set(J) for J in p['extras']]
    for a in G.pair_avecs(p['caps'], 17 - m):
        res, bx, nodes = RS.decide(Js, a, max_nodes=mx)
        stats[res] = stats.get(res, 0) + 1
        if res != 'INFEASIBLE':
            print(res, idx, [[RS.C.NAMES[j] for j in J] for J in Js], a, nodes,
                  ['%.6f' % ((l + h) / 2) for l, h in bx], ['%.2g' % (h - l) for l, h in bx], flush=True)
print('diag m', m, 'chunk', chunk, nch, stats, 'secs', round(time.time() - t0), flush=True)
