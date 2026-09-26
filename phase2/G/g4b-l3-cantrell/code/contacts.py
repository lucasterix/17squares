"""List contacts of L3 (B004) and Cantrell (B006); full-contact word LP at the basin angles and its duals. FLOAT."""
import sys, math, json
import numpy as np
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code')
from wlib import *

out = {}
for name, idx in (('L3', IDX_L3), ('C', IDX_C)):
    P, L, rec = load_basin(idx)
    pc, wc = contacts(P, L, tol=1e-6)
    print('=====', name, 'L=%.10f' % L)
    print('angles(deg):', ' '.join('%d:%.4f' % (i, math.degrees(P[i, 2])) for i in range(17)))
    print('walls:', ' '.join('%d%s(%.0e)' % (i, s, g) for i, s, g in wc))
    links = []
    for k, c in enumerate(pc):
        links.append(('c%d' % k, c['A'], c['B'], c['kind'], c['psi']))
        print('  c%-2d %2d->%2d %s psi=%8.3f gap=%.1e ndirs=%d' % (k, c['A'], c['B'], c['kind'], math.degrees(c['psi']) % 360, c['gap'], c['ndirs']))
    sq = sorted(set([c['A'] for c in pc] + [c['B'] for c in pc] + [w[0] for w in wc]))
    W = Word(sq, links)
    ang = {q: P[q, 2] for q in sq}
    walls = set((i, s) for i, s, g in wc)
    for cells in (False, True):
        v, res, tags = W.lp(ang, branch={}, cells=cells, full=True)
        v2, res2, tags2 = W.lp(ang, branch={}, cells=cells, walls=walls, full=True)
        print('  full-contact LP (all walls) cells=%s: %.12f   (touching walls only) %.12f' % (cells, v, v2))
    v, res, tags = W.lp(ang, branch={}, cells=False, walls=walls, full=True)
    duals = -res.ineqlin.marginals
    st = [(tags[i], duals[i]) for i in range(len(tags)) if duals[i] > 1e-9]
    print('  duals (walls-only LP, no cells):')
    for t, d in st:
        print('     ', t, '%.6f' % d)
    out[name] = dict(L=L, contacts=[dict(A=c['A'], B=c['B'], kind=c['kind'], psi_deg=math.degrees(c['psi']), gap=c['gap'], ndirs=c['ndirs']) for c in pc],
                     walls=[(i, s, g) for i, s, g in wc], duals=[(list(map(str, t)), d) for t, d in st])
json.dump(out, open(DIR + '/runs/contacts.json', 'w'), indent=1)
