import sys, math
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine')
import numpy as np
from test_engine import random_tree, exact_knuth_mean
from estimator import build_children, _knuth_many
rng = np.random.default_rng(3)
for t in range(2):
    par = random_tree(rng, nmax=400, maxdepth=8, choices=(1, 2, 2, 3))
deg, ptr, ch = build_children(par)
em, em2 = exact_knuth_mean(deg, ptr, ch, second=True); sd1 = math.sqrt(em2 - em * em)
zs = [(_knuth_many(deg, ptr, ch, 20000, 12 + 7919 * r).mean() - em) / (sd1 / math.sqrt(20000)) for r in range(10)]
print('T3b batches tree1 z:', np.round(zs, 2), 'combined', round(sum(zs) / math.sqrt(10), 2))
# fresh: 40 combined T3b-style tests (10 batches each) with seed bases 1000+t
comb = []
for b in range(40):
    z = [(_knuth_many(deg, ptr, ch, 20000, 50000 + 97 * b + 7919 * r).mean() - em) / (sd1 / math.sqrt(20000)) for r in range(10)]
    comb.append(sum(z) / math.sqrt(10))
comb = np.array(comb)
print('40 fresh combined z: mean %.3f sd %.3f min %.2f max %.2f' % (comb.mean(), comb.std(ddof=1), comb.min(), comb.max()))
