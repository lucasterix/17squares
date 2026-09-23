# DISCOVERY ONLY (floats): multi-start jittered searches for R_wall (and, as a control, R_off)
# configurations in E1's signed tilt class theta#.
import sys, os, json, random, multiprocessing as mp
import dwall as D

def run(args):
    tag, seed, jit, L0, wall = args[:5]
    types = args[5] if len(args) > 5 else None
    start = args[6] if len(args) > 6 else None
    solid = args[7] if len(args) > 7 else ()
    gr = args[8] if len(args) > 8 else 2e-4
    rnd = random.Random(seed)
    tilts = D.tilts_sharp()
    if start:
        d = json.load(open(start))
        X = D.scale_to(d['X'], d['L'], L0)
    else:
        U, e1 = D.load_e1()
        X = D.scale_to([[q[0], q[1]] for q in e1], U, L0)
    M = D.Model(tilts, L0, wall=wall, types=types, solid=solid, gap_round=gr)
    Fv = None
    for attempt in range(10):
        Y = [[p[0] + rnd.gauss(0, jit), p[1] + rnd.gauss(0, jit)] for p in X]
        Y, Fv = D.lbfgs(M, Y, iters=1200)
        if Fv <= 1e-18:
            break
    if Fv > 1e-18:
        return (tag, seed, None, Fv)
    lines = []
    best = D.descend(tilts, Y, L0, 4.60, dL=0.003, iters=700, seed=seed, restarts=6, jit=0.005,
                     dLmin=1.2e-4, log=lines.append, wall=wall, types=types, solid=solid, gap_round=gr)
    out = os.path.join(D.HERE, 'runs', 'm_%s_%d.json' % (tag, seed))
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'L': best[0], 'X': best[1], 'wall': wall, 'log': lines}, f)
    return (tag, seed, best[0], 0.0)

if __name__ == '__main__':
    os.makedirs(os.path.join(D.HERE, 'runs'), exist_ok=True)
    which = sys.argv[1]
    n = int(sys.argv[2])
    jobs = []
    for s in range(n):
        if which == 'wallfine':
            jobs.append(('wallfine', 600 + s, 0.002 + 0.006 * (s % 4) / 3, 4.68, True, None, None, (), 1e-5))
        if which == 'solid5':
            jobs.append(('solid5', 400 + s, 0.002 + 0.006 * (s % 4) / 3, 4.68, False, None, None, (5,)))
        if which == 'solid3':
            jobs.append(('solid3', 500 + s, 0.002 + 0.006 * (s % 4) / 3, 4.68, False, None, None, (3,)))
        if which == 'bigjit':
            jobs.append(('bigjit', 100 + s, [0.01, 0.02, 0.03][s % 3], 4.69, True))
        if which == 'axdg':
            jobs.append(('axdg', 200 + s, 0.002 + 0.006 * (s % 4) / 3, 4.68, True, ('AX', 'DG')))
        if which == 'fromroff':
            f = os.path.join(D.HERE, 'runs', 'm_nowall_%d.json' % (s % 3))
            jobs.append(('fromroff', 300 + s, 0.001 * (s // 3), 4.6745, True, None, f))
        if which in ('wall', 'both'):
            jobs.append(('wall', s, 0.002 + 0.006 * (s % 4) / 3, 4.68, True))
        if which in ('nowall', 'both'):
            jobs.append(('nowall', s, 0.002 + 0.006 * (s % 4) / 3, 4.68, False))
    npool = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    with mp.Pool(min(npool, len(jobs))) as pool:
        for r in pool.imap_unordered(run, jobs):
            print(r, flush=True)
