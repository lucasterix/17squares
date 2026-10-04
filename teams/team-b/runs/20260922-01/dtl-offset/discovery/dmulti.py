# DISCOVERY ONLY (floats): multi-start searches for R_off witnesses (E1 signed tilts).
import sys, json, os, random, math, multiprocessing as mp
import dgeom as G, dopt

KEYS = ('O', 'Z', 'D')


def run(args):
    tag, seed, jitter, L0, start = args
    random.seed(seed)
    U, e1 = G.load_e1()
    tilts = dopt.tilts_E1class()
    if start == 'e1':
        X = [[q[0], q[1]] for q in e1]
        X = dopt.scale_to(X, U, L0)
    else:
        d = json.load(open(start))
        X = dopt.scale_to(d['X'], d['L'], L0)
    M = dopt.Model(tilts, L0, piece_keys=KEYS)
    for attempt in range(20):
        Y = [[p[0] + random.gauss(0, jitter), p[1] + random.gauss(0, jitter)] for p in X]
        Y, F = dopt.lbfgs(M, Y, iters=1500)
        if F <= 1e-18:
            break
    X = Y
    lines = []
    if F > 1e-18:
        return (tag, seed, None, F)
    best = dopt.descend(tilts, X, L0, 4.60, dL=0.003, iters=800, seed=seed, log=lines.append, piece_keys=KEYS,
                        restarts=8, jit=0.006, dLmin=1.2e-4)
    out = os.path.join(G.HERE, 'runs', 'r_%s_%d.json' % (tag, seed))
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'L': best[0], 'X': best[1], 'keys': list(KEYS), 'log': lines}, f)
    return (tag, seed, best[0], 0.0)


if __name__ == '__main__':
    os.makedirs(os.path.join(G.HERE, 'runs'), exist_ok=True)
    jobs = []
    which = sys.argv[1]
    n = int(sys.argv[2])
    if which == 'jit':
        for s in range(n):
            jobs.append(('jit', s, [0.005, 0.01, 0.02, 0.04][s % 4], 4.6756, 'e1'))
    elif which == 'big':
        for s in range(n):
            jobs.append(('big', s, [0.05, 0.08, 0.12][s % 3], 4.70, 'e1'))
    elif which == 'fromperp':
        for s in range(n):
            jobs.append(('perp', s, [0.0, 0.01, 0.02][s % 3], [4.66, 4.67, 4.68][(s // 3) % 3], os.path.join(G.HERE, 'best_O.json')))
    with mp.Pool(min(14, len(jobs))) as pool:
        for r in pool.imap_unordered(run, jobs):
            print(r, flush=True)
