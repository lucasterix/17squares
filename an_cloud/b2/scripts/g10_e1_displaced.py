"""g10 node test on E1 boxes (+-p, +-a) where ONE square is displaced (dx, dy, dang) from E1: can g10 exclude cells next to
(but not containing) E1, i.e. outside the SEMI-E1 ball?"""
import sys, json
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/scripts')
import nodes_b2 as nb, g10_nodebox as gn
from fractions import Fraction as F
B = nb.load_basins(); b = B['E1']
out = open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/runs/g10_e1_displaced.jsonl', 'a')
for spec in sys.argv[1:]:
    i, dx, dy, da, p, a = spec.split(':'); i = int(i); dx, dy, da, p, a = map(float, (dx, dy, da, p, a))
    P = list(b['P']); s = b['L']
    bb = dict(b); x, y, t = P[i]
    import math
    P[i] = [x + dx * b['L'] / float(nb.T), y + dy * b['L'] / float(nb.T), t + math.radians(da)]
    bb['P'] = P
    cls = nb.build_classes(bb, p, a, None, 0)
    r = gn.certify(cls, 'e1disp_%d_%g_%g_%g_p%g_a%g' % (i, dx, dy, da, p, a))
    r['spec'] = spec
    out.write(json.dumps(r, default=str) + '\n'); out.flush()
    print(json.dumps({k: r[k] for k in ('tag', 'ok', 'cpu', 'last_bound')}, default=str), flush=True)
