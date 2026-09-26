"""FLOAT: how fast does E1 leave the SIX-TILT class boundary?  Class C(alpha, 5) = at most 5 unsigned tilts > alpha.
E1 has six squares at 39.805 deg and one at 36.624 deg.  For alpha < 39.805 one of the six (square j) must be clamped
to tilt <= alpha; for alpha < 36.624 the 36.6-deg square is clamped as well (it is always in the constrained set; the
bound is inactive while alpha >= 36.624).  Continuation in alpha (warm start) for each choice of j, SLSQP polish with
separating lines (polish_s6.polish_robust).  Output: in-class float witnesses L_j(alpha); the minimum over j is an
upper bound for the FLOAT class minimum and locates alpha_V (crossing with V = 11689/2500) and the crossing with
4 + 1/sqrt2.
Usage: e1_clamp.py OUT.jsonl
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


def load_e1():
    for l in open(WS + '/phase1/C/catalogue.jsonl'):
        r = json.loads(l)
        if abs(r['L'] - U) < 1e-9 and r['basin'].startswith('4.6755301|37,40,40,40,40,40,40'):
            return np.array(r['X'], float)
    raise SystemExit('E1 not found')


def main():
    out = sys.argv[1]
    f = open(out, 'a')
    X0 = load_e1()
    X0, L0 = normalize(X0, N)
    tau0 = tilts_deg(X0, N)
    six = [i for i in range(N) if abs(tau0[i] - 39.805) < 0.01]
    s37 = [i for i in range(N) if abs(tau0[i] - 36.624) < 0.01]
    assert len(six) == 6 and len(s37) == 1, (tau0, six, s37)
    print('E1 L', L0, 'six', six, 's37', s37, flush=True)
    alphas = [39.8, 39.75, 39.7, 39.6, 39.5, 39.3, 39.0, 38.5, 38.0, 37.5, 37.0, 36.5, 36.0, 35.0, 34.0, 33.0, 32.0,
              31.0, 30.0, 29.0, 28.0]
    t00 = time.process_time()
    for j in six:
        free = [i for i in six if i != j]
        cons = [i for i in range(N) if i not in free]
        X = X0.copy()
        for a in alphas:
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
            rec = dict(family='E1-clamp', j=j, alpha=a, L=float(res['L']), feasible=bool(ok), k_alpha=k,
                       in_class=bool(k <= M and cons_ok),
                       tau_sorted=sorted([round(float(x), 4) for x in tau], reverse=True)[:9],
                       cpu_s=round(time.process_time() - t0, 2), X=[float(v) for v in Xp])
            f.write(json.dumps(rec) + '\n')
            f.flush()
            print(j, a, round(res['L'], 9), ok, k, cons_ok, rec['tau_sorted'][:8], rec['cpu_s'], flush=True)
            if ok and k <= M and cons_ok:
                X = Xp
                if res['L'] < U - 1e-9:
                    with open(ALERT, 'a') as g:
                        g.write('# ALERT (p2-s6-scout e1_clamp): float-feasible configuration below U\n')
                        g.write(json.dumps(rec) + '\n')
    f.write(json.dumps(dict(kind='done', cpu_s=round(time.process_time() - t00, 1))) + '\n')


if __name__ == '__main__':
    main()
