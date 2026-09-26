# survivor_types.py -- g9: type-count vectors of g8 6x6 survivors (FLOAT sampling statistics).
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from collections import Counter
from stats import survivors_6x6, random_patterns
TYPES = ['corner', 'e1', 'e2', 'diag', 'ring', 'centre']
def type_of(k, n=6):
    i, j = k % n, k // n
    a, b = min(i, n - 1 - i), min(j, n - 1 - j)
    a, b = min(a, b), max(a, b)
    return {(0, 0): 0, (0, 1): 1, (0, 2): 2, (1, 1): 3, (1, 2): 4, (2, 2): 5}[(a, b)]
TY = np.array([type_of(k) for k in range(36)])
def counts(P):
    C = np.zeros((len(P), 6), np.int64)
    for t in range(6):
        C[:, t] = (TY[P] == t).sum(1)
    return C
if __name__ == '__main__':
    tag = sys.argv[1]; S = int(sys.argv[2]); out = sys.argv[3]
    rng = np.random.default_rng(12345)
    t0 = time.time()
    A, tried, nsh = survivors_6x6(S, rng, tag=tag)
    C = counts(A)
    cnt = Counter(map(tuple, C.tolist()))
    R = random_patterns(36, 17, S, rng); CR = counts(R)
    cntR = Counter(map(tuple, CR.tolist()))
    json.dump(dict(tag=tag, S=S, tried=tried, accept=len(A) / tried, nshapes=nsh, types=TYPES,
                   survivors=[[list(k), v] for k, v in cnt.most_common()],
                   uniform=[[list(k), v] for k, v in cntR.most_common()]), open(out, 'w'))
    np.save(out.replace('.json', '_patterns.npy'), A.astype(np.int8))
    print('accept', round(len(A) / tried, 4), 'distinct survivor vectors', len(cnt), 'uniform', len(cntR), 't', round(time.time() - t0, 1))
    print('top survivors', cnt.most_common(8))
    print('mean survivor counts', C.mean(0).round(2), 'uniform', CR.mean(0).round(2))
