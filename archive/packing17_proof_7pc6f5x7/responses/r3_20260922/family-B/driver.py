"""Adaptive exact certification driver. For each cell (k,r), tiles the orientation square u in [-UMAX,UMAX]^2 (u=tan(theta/2))
by dyadic boxes; each leaf is certified by exact_core.robust_test (exact rationals). Output: cert_k{k}r{r}.jsonl.
Every leaf line records the exact dyadic box, status, and float margin (eye only). A leaf that cannot be certified down to
MINW is recorded as status UNRESOLVED (the run then prints done/total honestly; no success is claimed)."""
import sys, json, time
from fractions import Fraction as Fr
from multiprocessing import Pool
from exact_core import robust_test, UMAX, D

START_W = Fr(1, 16)     # initial box width in u
MINW = Fr(1, 4096)      # minimum width before giving up

def grid_start():
    # dyadic grid from -1/2 to 1/2 (covers [-UMAX,UMAX] since UMAX<1/2), then clip to [-UMAX,UMAX]
    xs = []
    x = Fr(-1, 2)
    while x < Fr(1, 2):
        xs.append((max(x, -UMAX), min(x + START_W, UMAX)))
        x += START_W
    return [(a, b) for (a, b) in xs if a < b]

def work(task):
    k, r, (u1lo, u1hi), (u2lo, u2hi) = task
    stack = [(u1lo, u1hi, u2lo, u2hi)]
    leaves = []; unresolved = 0; tests = 0
    while stack:
        a, b, c, e = stack.pop()
        ok, info = robust_test(k, r, a, b, c, e)
        tests += 1
        if ok:
            leaves.append({'k': k, 'r': r, 'u1': [str(a), str(b)], 'u2': [str(c), str(e)], 'status': info['status'],
                           'margin': (float(info['worst'][0]) if 'worst' in info else None)})
        else:
            w1 = b - a; w2 = e - c
            if max(w1, w2) <= MINW:
                unresolved += 1
                leaves.append({'k': k, 'r': r, 'u1': [str(a), str(b)], 'u2': [str(c), str(e)], 'status': 'UNRESOLVED',
                               'margin': float(info['worst'][0])})
                continue
            if w1 >= w2:
                m = (a + b)/2; stack.append((a, m, c, e)); stack.append((m, b, c, e))
            else:
                m = (c + e)/2; stack.append((a, b, c, m)); stack.append((a, b, m, e))
    return k, r, leaves, unresolved, tests

if __name__ == "__main__":
    cells = [(int(x[0]), int(x[1])) for x in sys.argv[1:]] if len(sys.argv) > 1 else [(k, r) for k in range(4) for r in range(4)]
    g = grid_start()
    tasks = [(k, r, b1, b2) for (k, r) in cells for b1 in g for b2 in g]
    print(f"cells {cells}: {len(tasks)} start boxes of width {START_W}", flush=True)
    t0 = time.time()
    out = {cell: open(f"cert_k{cell[0]}r{cell[1]}.jsonl", "w") for cell in cells}
    stats = {cell: [0, 0, 0] for cell in cells}   # leaves, unresolved, tests
    with Pool(10) as pool:
        for i, (k, r, leaves, unres, tests) in enumerate(pool.imap_unordered(work, tasks, chunksize=1)):
            for L in leaves: out[(k, r)].write(json.dumps(L) + "\n")
            out[(k, r)].flush()
            st = stats[(k, r)]; st[0] += len(leaves); st[1] += unres; st[2] += tests
            if (i+1) % 50 == 0 or i+1 == len(tasks):
                print(f"[{time.time()-t0:8.1f}s] done {i+1}/{len(tasks)} start boxes; per-cell (leaves,unresolved,tests): { {f'{c[0]}{c[1]}': v for c, v in stats.items()} }", flush=True)
    for f in out.values(): f.close()
    print("FINISHED", {f'{c[0]}{c[1]}': v for c, v in stats.items()})
    print("TOTAL unresolved:", sum(v[1] for v in stats.values()), "of leaves", sum(v[0] for v in stats.values()))
