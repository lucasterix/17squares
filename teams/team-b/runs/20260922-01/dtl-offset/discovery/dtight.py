# DISCOVERY ONLY (floats): R_off witnesses for the Pythagorean tilts of tight_tilts.py (within ~1e-8 deg of
# E1's signed tilts), started from a previous discovery run.
import sys, json, os, random
import dgeom as G, dopt, tight_tilts as TT


def main():
    start = sys.argv[1]
    Lmin = float(sys.argv[2]) if len(sys.argv) > 2 else 4.66
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    tag = sys.argv[4] if len(sys.argv) > 4 else 'tight'
    random.seed(seed)
    tilts = [(float(c), float(s)) for (c, s, _, _) in TT.tight_tilts()]
    d = json.load(open(start))
    L0, X = d['L'], d['X']
    M = dopt.Model(tilts, L0)
    X, F = dopt.lbfgs(M, X, iters=2000)
    print('start L', L0, 'F', F, flush=True)
    Lcur = L0
    while F > 1e-18:
        Lcur += 5e-5
        M = dopt.Model(tilts, Lcur)
        X, F = dopt.lbfgs(M, dopt.scale_to(X, Lcur - 5e-5, Lcur), iters=2000)
        print('raise L', Lcur, 'F', F, flush=True)
    best = dopt.descend(tilts, X, Lcur, Lmin, dL=0.002, iters=1000, seed=seed, restarts=6, jit=0.004, dLmin=6e-5)
    out = os.path.join(G.HERE, 'runs', '%s_%d.json' % (tag, seed))
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'L': best[0], 'X': best[1], 'keys': ['O', 'Z', 'D'], 'tilts': 'tight_tilts.py'}, f)
    print('BEST', best[0], 'saved', out, flush=True)


if __name__ == '__main__':
    main()
