"""FLOAT: minimal-clamp continuation from every catalogued low basin (work/probe-structure/basins_all.json, L < LMAX,
E1 and Burns excluded because they are covered by e1_clamp.py / alpha_cont2.py / burns_clamp.py).
For a basin with sorted tilts t_(1) >= t_(2) >= ..., the five largest stay free, all other squares are constrained to
unsigned tilt <= alpha; continuation (warm-started SLSQP, polish_s6) from alpha just below t_(6) down to 20 deg.
Records are in-class float witnesses for C(alpha,5).  Processes basins in increasing L and stops at a wall-clock deadline.
Usage: basin_clamp.py OUT.jsonl LMAX DEADLINE_SECONDS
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
WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
U = 4.675530093604550951634
ALERT = WS + '/phase2/ALERT_CANDIDATE_BELOW_U.md'
GRID = [38.0, 36.0, 34.0, 32.0, 30.0, 28.0, 27.0, 26.0, 25.5, 25.0, 24.0, 22.0, 20.0]


def main():
    out, lmax, dl = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    wall_end = time.time() + dl
    basins = json.load(open(WS + '/work/probe-structure/basins_all.json'))
    basins.sort(key=lambda r: r['L'])
    seen = set()
    f = open(out, 'a')
    t00 = time.process_time()
    nb = 0
    for b in basins:
        if b['L'] >= lmax or time.time() > wall_end:
            break
        key = round(b['L'], 5)
        if key in seen or abs(b['L'] - U) < 1e-6 or abs(b['L'] - 4.677648295) < 1e-6:
            seen.add(key)
            continue
        seen.add(key)
        sq = np.array(b['sq'], float)
        X0 = np.concatenate([sq[:, 0], sq[:, 1], sq[:, 2]])
        X0, L0 = normalize(X0, N)
        tau0 = tilts_deg(X0, N)
        order = list(np.argsort(-tau0))
        free = order[:M]
        cons = [i for i in range(N) if i not in free]
        t6 = float(tau0[order[M]])
        alphas = [a for a in GRID if a < t6 - 0.25]
        if t6 - 0.25 > 20 and (not alphas or alphas[0] < t6 - 2.5):
            alphas = [round(t6 - 0.5, 2)] + alphas
        nb += 1
        print('basin', round(b['L'], 6), 'tau', [round(float(x), 1) for x in sorted(tau0, reverse=True)[:9]], 'alphas',
              alphas[:3], '...', flush=True)
        X = X0.copy()
        for a in alphas:
            if time.time() > wall_end:
                break
            t0 = time.process_time()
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
            cons_ok = all(tau[i] <= a + 1e-7 for i in cons)
            rec = dict(family='basin-clamp', basin_L=float(b['L']), alpha=a, L=float(res['L']), feasible=bool(ok),
                       k_alpha=k, in_class=bool(k <= M and cons_ok),
                       tau_sorted=sorted([round(float(x), 4) for x in tau], reverse=True)[:9],
                       cpu_s=round(time.process_time() - t0, 2), X=[float(v) for v in Xp])
            f.write(json.dumps(rec) + '\n')
            f.flush()
            print('  ', a, round(res['L'], 6), ok, k, cons_ok, rec['tau_sorted'][:7], flush=True)
            if ok and k <= M and cons_ok:
                X = Xp
                if res['L'] < U - 1e-9:
                    with open(ALERT, 'a') as g:
                        g.write('# ALERT (p2-s6-scout basin_clamp): float-feasible configuration below U\n')
                        g.write(json.dumps(rec) + '\n')
    f.write(json.dumps(dict(kind='done', basins=nb, cpu_s=round(time.process_time() - t00, 1))) + '\n')


if __name__ == '__main__':
    main()
