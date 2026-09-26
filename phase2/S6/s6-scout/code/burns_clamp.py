"""FLOAT: Burns-type configurations with ONE tilted square clamped (class C(alpha,5) = at most 5 unsigned tilts > alpha).
For several catalogued Burns variants (L = L_B = 4.677648...) and each tilted square j (tilt > 30 deg): constrained set
= {j} + every square with tilt < 30 deg + (if more than 6 squares are tilted > 30 deg) the extra tilted squares with the
smallest tilts, so that exactly 5 squares stay free.  Continuation in alpha (warm-started SLSQP, polish_s6) from 39 deg
down to 20 deg.  Records are in-class float witnesses (upper bounds for the class minimum).
Usage: burns_clamp.py OUT.jsonl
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
VARIANTS = ['4.6776483|40,40,40,40,40,44', '4.6776483|40,40,40,40,40,40', '4.6776483|40,40,40,40,40,40,40',
            '4.6776483|3,40,40,40,40,40,44']
ALPHAS = [39.0, 37.0, 35.0, 33.0, 31.0, 30.0, 29.0, 28.0, 27.0, 26.0, 25.5, 25.0, 24.5, 24.0, 23.0, 22.0, 21.0, 20.0]


def load(basin):
    for l in open(WS + '/phase1/C/catalogue.jsonl'):
        r = json.loads(l)
        if r['basin'] == basin:
            return np.array(r['X'], float)
    return None


def main():
    out = sys.argv[1]
    f = open(out, 'a')
    t00 = time.process_time()
    for vb in VARIANTS:
        X0 = load(vb)
        if X0 is None:
            print('missing', vb)
            continue
        X0, L0 = normalize(X0, N)
        tau0 = tilts_deg(X0, N)
        tilted = [i for i in range(N) if tau0[i] > 30.0]
        print('variant', vb, 'L', L0, 'tilted', [(i, round(float(tau0[i]), 2)) for i in tilted], flush=True)
        for j in tilted:
            others = sorted([i for i in tilted if i != j], key=lambda i: -tau0[i])
            free = others[:M]
            cons = [i for i in range(N) if i not in free]
            X = X0.copy()
            for a in ALPHAS:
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
                rec = dict(family='Burns-clamp', variant=vb, j=j, alpha=a, L=float(res['L']), feasible=bool(ok),
                           k_alpha=k, in_class=bool(k <= M and cons_ok),
                           tau_sorted=sorted([round(float(x), 4) for x in tau], reverse=True)[:9],
                           cpu_s=round(time.process_time() - t0, 2), X=[float(v) for v in Xp])
                f.write(json.dumps(rec) + '\n')
                f.flush()
                print(vb[10:], j, a, round(res['L'], 6), ok, k, cons_ok, rec['tau_sorted'][:7], flush=True)
                if ok and k <= M and cons_ok:
                    X = Xp
                    if res['L'] < U - 1e-9:
                        with open(ALERT, 'a') as g:
                            g.write('# ALERT (p2-s6-scout burns_clamp): float-feasible configuration below U\n')
                            g.write(json.dumps(rec) + '\n')
    f.write(json.dumps(dict(kind='done', cpu_s=round(time.process_time() - t00, 1))) + '\n')


if __name__ == '__main__':
    main()
