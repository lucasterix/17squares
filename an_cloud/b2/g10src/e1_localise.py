"""
Localisation certificates around E1 (primary code path).

Statement certified (Lemma TIGHT iterated, Theorem CHAIN without final node):  every packing of the 17 squares
(E1 labelling) in [0,L]^2 with L <= U_hi whose centres/angles lie in the box B0 lies in the tightened box B_k.
The final record 'localised' claims: in B_k every CORE square (LOCAL-E1's core {0,1,3,5,6,7,8,10,11,12,14,15,16})
deviates from E1's exact pose by at most rho (sup norm on the centre, angle mod pi/2) with rho < 1/100.
With LOCAL-E1 Theorem A (S3, anchored chart, D4 = identity, labelling = E1's):  no packing in B0 has L < U, and a
packing in B0 with L = U has its core exactly at E1.

usage: e1_localise.py r w [w9 r9] [rounds]    (w9, r9: angle / position half-width of the rattler 9)
"""
import os
import sys
import json
import math
import time
from fractions import Fraction as F
from flint import arb, fmpq, ctx
import configs
import assemble
import tighten
assemble.Node.PARVER = 2
ctx.prec = 200
U = 4.675530093604551
U_hi = F(6516737830346070288263373431971037812025159, 1393796574908163946345982392040522594123776)
BASE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/g10work'
CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]


def e1_poses():
    """arb enclosures of E1's exact centres and angles from e1_exact.json (K = Q[t]/(P_t), t0 isolated)"""
    d = json.load(open(configs.E1_JSON))
    a, b = [F(v) for v in d['t0_isolating_interval']]
    t0 = arb(fmpq((a + b).numerator, (a + b).denominator) / 2, fmpq((b - a).numerator, (b - a).denominator) / 2)

    def ev(coefs):
        s = arb(0)
        p = arb(1)
        for c in coefs:
            q = F(c)
            s += arb(fmpq(q.numerator, q.denominator)) * p
            p *= t0
        return s
    out = []
    for sq in d['squares']:
        x, y, c, s = ev(sq['x']), ev(sq['y']), ev(sq['cos']), ev(sq['sin'])
        th = 2 * (s / (1 + c)).atan()        # angle in (-pi, pi)
        out.append((x, y, th))
    return out


def arb_q(q):
    q = F(q)
    return arb(fmpq(q.numerator, q.denominator))


def core_deviation(cfg, rx, ry, elo, ehi, poses):
    """upper bound (float) of the max core deviation over the box"""
    worst = 0.0
    halfpi = arb.pi() / 2
    for i in CORE:
        x, y, th = poses[i]
        for (c, r, e) in ((cfg.X[i], rx[i], x), (cfg.Y[i], ry[i], y)):
            dev = max(abs(arb_q(c - r) - e), abs(arb_q(c + r) - e))
            worst = max(worst, float(dev.upper()))
        phi0 = 2 * arb_q(cfg.t[i]).atan()
        for e_ in (elo[i], ehi[i]):
            dd = phi0 + arb_q(e_) - th
            k = round(float(dd.mid()) / (math.pi / 2))
            dd = dd - k * halfpi
            worst = max(worst, float(abs(dd).upper()))
    return worst


def main():
    r, w = F(sys.argv[1]), F(sys.argv[2])
    w9 = F(sys.argv[3]) if len(sys.argv) > 3 else w
    r9 = F(sys.argv[4]) if len(sys.argv) > 4 else r
    rounds = int(sys.argv[5]) if len(sys.argv) > 5 else 12
    sq, L = configs.get('E1')
    cfg = assemble.Config('E1', sq, L)
    n = cfg.n
    rx = [r] * n; ry = [r] * n; elo = [-w] * n; ehi = [w] * n
    rx[9] = r9; ry[9] = r9; elo[9] = -w9; ehi[9] = w9
    poses = e1_poses()
    wm = lambda a, b: [max(abs(x), abs(y)) for x, y in zip(a, b)]
    cert = {'kind': 'chain', 'name': 'E1-localise', 'n': n, 'target': str(U_hi), 'parver': 2, 'choices': [],
            'B0': {'X': [str(v) for v in cfg.X], 'Y': [str(v) for v in cfg.Y], 't': [str(v) for v in cfg.t],
                   'rx': [str(v) for v in rx], 'ry': [str(v) for v in ry], 'w': [str(v) for v in wm(elo, ehi)],
                   'elo': [str(v) for v in elo], 'ehi': [str(v) for v in ehi]},
            'steps': []}
    t0 = time.time()
    c = cfg
    dev0 = core_deviation(c, rx, ry, elo, ehi, poses)
    hist = [{'round': 0, 'core_dev': dev0}]
    print('round 0 core deviation <= %.5f' % dev0, flush=True)
    ok = False
    for rd in range(1, rounds + 1):
        step, nxt = tighten.tighten_round(c, rx, ry, elo, ehi, U_hi)
        cert['steps'].append(step)
        if nxt is None:
            print('closed?!', step['closed']['kind'], flush=True)
            cert['final'] = None
            break
        c, rx, ry, elo, ehi = nxt
        dev = core_deviation(c, rx, ry, elo, ehi, poses)
        mw = max(float(ehi[i] - elo[i]) / 2 for i in CORE)
        mp = max(float(max(rx[i], ry[i])) for i in CORE)
        hist.append({'round': rd, 'core_dev': dev, 'core_max_pos_halfwidth': mp, 'core_max_ang_halfwidth': mw,
                     'time': time.time() - t0})
        print('round %d core deviation <= %.6f (core max half-widths pos %.5f ang %.5f) %.1fs' % (
            rd, dev, mp, mw, time.time() - t0), flush=True)
        if dev < 0.0099:
            ok = True
            break
    rec = {'r': str(r), 'w': str(w), 'w9': str(w9), 'r9': str(r9), 'ok': ok, 'hist': hist, 'time': time.time() - t0}
    if ok:
        cert['final'] = {'localised': {'core': CORE, 'radius': '1/100', 'reference': 'E1 exact (e1_exact.json)',
                                       'claimed_core_dev_float': dev}}
        fn = BASE + '/certs/chain2/localise_E1_r%s_w%s_w9%s_r9%s.json' % tuple(
            str(v).replace('/', '_') for v in (r, w, w9, r9))
        json.dump(cert, open(fn, 'w'))
        rec['cert'] = fn
    with open(BASE + '/logs/e1_localise.jsonl', 'a') as f:
        f.write(json.dumps(rec) + '\n')
    print(json.dumps({k: v for k, v in rec.items() if k != 'hist'}))


if __name__ == '__main__':
    main()
