# mc_check.py -- g8: independent Monte Carlo check of the survivor fraction + survivor statistics.
# Independent of occ_driver/occ_count: placements are regenerated here from the verified shapes (no
# minimality reduction), random 17-subsets of the 36 tiles are tested by direct containment (float32
# matmul of 0/1 matrices, exact for these small integers).  Rejection sampling => the accepted patterns
# are UNIFORM samples of the survivors; statistics below are FLOAT (sampling).
import sys, os, json, math
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def d4(cells):
    out = set()
    for sx in (1, -1):
        for sy in (1, -1):
            for sw in (False, True):
                T = [((b if sw else a) * sx, (a if sw else b) * sy) for a, b in cells]
                ma = min(x for x, y in T); mb = min(y for x, y in T)
                out.add(tuple(sorted((x - ma, y - mb) for x, y in T)))
    return out

def main():
    n, N = 6, 17
    files = sys.argv[1].split(',')
    S = int(sys.argv[2]); seed = int(sys.argv[3]); refs = json.load(open(sys.argv[4])); out = sys.argv[5]
    shapes = []
    for f in files:
        shapes += [[tuple(c) for c in r['cells']] for r in json.load(open(f))['minimal']]
    rows = []
    for sh in shapes:
        for T in d4(sh):
            wa = max(a for a, b in T) + 1; hb = max(b for a, b in T) + 1
            for oa in range(n - wa + 1):
                for ob in range(n - hb + 1):
                    v = np.zeros(n * n, np.float32)
                    for a, b in T:
                        v[(a + oa) * n + (b + ob)] = 1
                    rows.append(v)
    Mm = np.unique(np.array(rows), axis=0)
    sizes = Mm.sum(1)
    rng = np.random.default_rng(seed)
    acc = []
    tot = 0; surv = 0
    B = 20000
    while tot < S:
        X = np.zeros((B, n * n), np.float32)
        idx = np.argsort(rng.random((B, n * n)), axis=1)[:, :N]
        np.put_along_axis(X, idx, 1.0, axis=1)
        C = X @ Mm.T
        killed = (C == sizes[None, :]).any(1)
        tot += B; surv += int((~killed).sum())
        acc.append(X[~killed].astype(np.uint8))
    A = np.concatenate(acc)
    p = surv / tot
    se = math.sqrt(p * (1 - p) / tot)
    res = dict(samples=tot, survivors=surv, p=p, se=se, placements=int(len(Mm)),
               est_total=p * math.comb(36, 17), est_total_se=se * math.comb(36, 17))
    # survivor statistics
    def grid_imgs(cells):
        imgs = []
        for f in [lambda a, b: (a, b), lambda a, b: (5 - a, b), lambda a, b: (a, 5 - b), lambda a, b: (5 - a, 5 - b),
                  lambda a, b: (b, a), lambda a, b: (5 - b, a), lambda a, b: (b, 5 - a), lambda a, b: (5 - b, 5 - a)]:
            v = np.zeros(36, np.uint8)
            for a, b in cells:
                x, y = f(a, b); v[x * 6 + y] = 1
            imgs.append(v)
        return np.array(imgs)
    st = {}
    for name, cells in refs.items():
        I = grid_imgs([tuple(c) for c in cells]).astype(np.int32)
        ov = (A.astype(np.int32) @ I.T).max(1)
        st[name] = {int(k): int((ov == k).sum()) for k in range(18) if (ov == k).sum()}
    res['max_overlap_hist'] = st
    # ring vs interior, corners
    ring = np.array([1 if (a in (0, 5) or b in (0, 5)) else 0 for a in range(6) for b in range(6)], np.int32)
    corner = np.array([1 if (a in (0, 5) and b in (0, 5)) else 0 for a in range(6) for b in range(6)], np.int32)
    rc = A.astype(np.int32) @ ring; cc = A.astype(np.int32) @ corner
    res['ring_hist'] = {int(k): int((rc == k).sum()) for k in range(21) if (rc == k).sum()}
    res['corner_hist'] = {int(k): int((cc == k).sum()) for k in range(5) if (cc == k).sum()}
    json.dump(res, open(out, 'w'), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k not in ('max_overlap_hist',)}))
    for k, v in st.items():
        print(k, v)

if __name__ == '__main__':
    main()
