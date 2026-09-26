"""FLOAT alpha-continuation of constrained class optima (SIX-TILT class C(alpha, 5): at most 5 unsigned tilts > alpha).

Takes an in-class configuration found by run_t1.py (runs/t1_class.jsonl) together with the set of squares that were
constrained in that chain (seed chains: all squares not in 'keep'; blind chains: squares m..16), and re-polishes it
(SLSQP with separating lines, polish_s6.polish_robust) with the angle bounds |t_i - c_i| <= alpha on the constrained
squares, for a sequence of alpha values, warm-starting each step from the previous feasible optimum.
Each output record is a float-feasible in-class witness (upper bound for the FLOAT class minimum at that alpha);
it is re-checked independently by check_s6.py.

Usage: alpha_cont.py OUT.jsonl
"""
import sys, os, json, math, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from polish_s6 import polish_robust
from core_s6 import sep_min, normalize
from engine_s6 import tilts_deg

N = 17
M = 5
HP = math.pi / 2
D = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S6/s6-scout'
U = 4.675530093604550951634
ALERT = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/ALERT_CANDIDATE_BELOW_U.md'


def load_family(pred):
    rows = [json.loads(l) for l in open(D + '/runs/t1_class.jsonl')]
    rows = [r for r in rows if r.get('L') and r.get('X') is not None and pred(r)]
    rows.sort(key=lambda r: r['L'])
    return rows[0]


def constrained_set(r):
    if r['kind'] == 'seed':
        keep = set(int(k) for k in r['keep'])
    else:
        keep = set(range(r['m']))
    return [i for i in range(N) if i not in keep]


def step(X, cons, a):
    ar = math.radians(a)
    t = X[2 * N:3 * N]
    tb = {}
    for i in cons:
        c = HP * math.floor(t[i] / HP + 0.5)
        tb[i] = (c - ar, c + ar)
    res = polish_robust(X, N, tb=tb)
    Xp = res['X']
    ok = res['maxover'] < 1e-11 and sep_min(Xp, N, res['L']) >= -1e-11
    tau = tilts_deg(Xp, N)
    k = int((tau > a + 1e-7).sum())
    # constrained squares must respect the bound (tolerance 1e-7 deg)
    cons_ok = all(tau[i] <= a + 1e-7 for i in cons)
    return Xp, float(res['L']), ok, k, cons_ok, tau


def run(name, r, alphas, f):
    cons = constrained_set(r)
    X = np.array(r['X'], float)
    X, _ = normalize(X, N)
    for a in alphas:
        t0 = time.process_time()
        Xp, L, ok, k, cons_ok, tau = step(X, cons, a)
        rec = dict(family=name, alpha=a, L=L, feasible=bool(ok), k_alpha=k, in_class=bool(k <= M and cons_ok),
                   tau_sorted=sorted([round(float(x), 4) for x in tau], reverse=True)[:9],
                   cpu_s=round(time.process_time() - t0, 2), X=[float(v) for v in Xp])
        f.write(json.dumps(rec) + '\n')
        f.flush()
        print(name, a, round(L, 9), ok, k, cons_ok, rec['tau_sorted'][:8], rec['cpu_s'], flush=True)
        if ok and k <= M and cons_ok:
            X = Xp
            if L < U - 1e-9:
                with open(ALERT, 'a') as g:
                    g.write('# ALERT (p2-s6-scout alpha_cont): float-feasible configuration below U\n')
                    g.write(json.dumps(rec) + '\n')


def main():
    out = sys.argv[1]
    f = open(out, 'a')
    t0 = time.process_time()
    # F1: E1-derived optimum of C(30,5) (L=4.704037)
    r1 = load_family(lambda r: r['alpha'] == 30.0 and r['kind'] == 'seed' and r['L'] < 4.7041)
    up = [30.0, 31.0, 32.0, 33.0, 34.0, 35.0, 36.0, 37.0, 38.0, 39.0, 39.5, 39.7, 39.8, 39.81]
    down = [29.5, 29.0, 28.5, 28.0, 27.5, 27.0, 26.5, 26.0, 25.5, 25.0, 24.0, 23.0, 22.0, 21.0, 20.0]
    run('E1-derived', r1, up, f)
    run('E1-derived', r1, down, f)
    # F2: Burns-derived optimum of C(30,5) (L=4.705239)
    r2 = load_family(lambda r: r['alpha'] == 30.0 and r['kind'] == 'seed' and 4.705 < r['L'] < 4.7053)
    run('Burns-derived', r2, up, f)
    run('Burns-derived', r2, down, f)
    # F3: the non-cross optimum of C(25,5) (L=4.707658, two squares at 42.7 deg, one clamped at 25 deg)
    r3 = load_family(lambda r: r['alpha'] == 25.0 and 4.7070 < r['L'] < 4.7080 and r['tau_sorted'][2] >= 24.9
                     and r['tau_sorted'][3] < 1.0)
    run('C25-noncross', r3, [25.0, 25.5, 26.0, 26.5, 27.0, 27.5, 28.0, 29.0, 30.0, 32.0, 35.0], f)
    run('C25-noncross', r3, [24.5, 24.0, 23.0, 22.0, 21.0, 20.0], f)
    f.write(json.dumps(dict(kind='done', cpu_s=round(time.process_time() - t0, 1))) + '\n')
    f.close()


if __name__ == '__main__':
    main()
