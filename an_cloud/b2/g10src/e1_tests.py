"""E1-type assembly tests with tightening (FLOAT diagnostics + chain certificates for annulus boxes).
(a) localisation: tightening rounds on E1 boxes with T = U_hi (cannot close: E1 lies in the box); record the
    tightened box and the plain node bound on it (loss = U - bound).
(b) annulus: E1 box with square 7 (or the 6-square tilted block) rotated away by d: its angle interval is
    [phi + d/2, phi + 3d/2] (sign s = +-1), all other squares +-w0, positions +-r; try chain_certify.
usage: e1_tests.py a|b out.jsonl"""
import sys
import os
import json
import math
import time
import copy
from fractions import Fraction as F
import configs
import assemble
import tighten
from ratgeom import pyth, rat_t
assemble.Node.PARVER = 2
U = 4.675530093604551
U_hi = F(6516737830346070288263373431971037812025159, 1393796574908163946345982392040522594123776)
BASE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/g10work'
BLOCK = [0, 3, 4, 5, 8, 13]


def e1cfg():
    sq, L = configs.get('E1')
    return assemble.Config('E1', sq, L)


def shifted(cfg, idx, d):
    c = copy.copy(cfg)
    c.t = list(cfg.t); c.cs = list(cfg.cs); c.phi0 = list(cfg.phi0)
    t_new = rat_t(cfg.phi0[idx[0]] + d)
    for i in idx:
        c.t[i] = t_new; c.cs[i] = pyth(t_new); c.phi0[i] = 2 * math.atan(float(t_new))
    c.name = 'E1shift'
    return c


def test_a(out):
    cfg = e1cfg()
    n = cfg.n
    for (r, w) in [(F(1, 20), F(1, 100)), (F(1, 10), F(1, 100)), (F(1, 20), F(1, 30)), (F(1, 100), F(1, 100))]:
        rx = [r] * n; ry = [r] * n; elo = [-w] * n; ehi = [w] * n
        c = cfg
        t0 = time.time()
        hist = []
        for rd in range(9):
            ww = [max(abs(a), abs(b)) for a, b in zip(elo, ehi)]
            res = assemble.node_bound(c, rx, ww, target=None, max_nodes=150, rx=rx, ry=ry, elo=elo, ehi=ehi)
            b = res['bound_f']
            hist.append({'round': rd, 'max_rx': float(max(rx)), 'max_ry': float(max(ry)), 'max_w': float(max(ww)),
                         'mean_pos': float(sum(rx) + sum(ry)) / (2 * n), 'mean_w': float(sum(b - a for a, b in zip(elo, ehi))) / (2 * n),
                         'bound_minus_U': (b - U) if b is not None else None, 'nodes': res.get('nodes'),
                         'rx': [float(v) for v in rx], 'ry': [float(v) for v in ry],
                         'elo': [float(v) for v in elo], 'ehi': [float(v) for v in ehi]})
            print('a r=%s w=%s round %d max_rx %.4f max_ry %.4f max_w %.4f mean_pos %.4f mean_w %.4f loss %s' % (
                r, w, rd, max(rx), max(ry), max(ww), hist[-1]['mean_pos'], hist[-1]['mean_w'],
                (U - b) if b is not None else None), flush=True)
            if rd == 8:
                break
            step, nxt = tighten.tighten_round(c, rx, ry, elo, ehi, U_hi)
            if nxt is None:
                print('CLOSED?! (unexpected for a box containing E1)', step.get('closed'), flush=True)
                break
            c, rx, ry, elo, ehi = nxt
        with open(out, 'a') as f:
            f.write(json.dumps({'test': 'a', 'r': str(r), 'w': str(w), 'hist': hist, 'time': time.time() - t0}) + '\n')


def test_b(out):
    cfg = e1cfg()
    n = cfg.n
    for which, idx in (('sq7', [7]), ('block', BLOCK)):
        for (r, w0) in [(F(1, 100), F(1, 200)), (F(1, 100), F(1, 100)), (F(3, 100), F(1, 100))]:
            for sgn in (1, -1):
                for d in (F(1, 100), F(1, 50), F(3, 100), F(1, 20), F(1, 10)):
                    c = shifted(cfg, idx, float(sgn * d))
                    ww = [w0] * n
                    for i in idx:
                        ww[i] = d / 2
                    t0 = time.time()
                    res = tighten.chain_certify(c, r, ww, U_hi, rounds=10, max_nodes=150)
                    last = res['hist'][-1] if res['hist'] else {}
                    rec = {'test': 'b', 'which': which, 'r': str(r), 'w0': str(w0), 'sign': sgn, 'd': str(d),
                           'ok': res['ok'], 'rounds': res['rounds'], 'time': time.time() - t0,
                           'last_bound_minus_U': (last.get('bound') - U) if last.get('bound') is not None else None}
                    if res['ok']:
                        fn = BASE + '/certs/annulus_%s_r%s_w%s_s%d_d%s.json' % (
                            which, str(r).replace('/', '_'), str(w0).replace('/', '_'), sgn, str(d).replace('/', '_'))
                        json.dump(res['cert'], open(fn, 'w'))
                        rec['cert'] = fn
                    print(json.dumps(rec), flush=True)
                    with open(out, 'a') as f:
                        f.write(json.dumps(rec) + '\n')


if __name__ == '__main__':
    if sys.argv[1] == 'a':
        test_a(sys.argv[2])
    else:
        test_b(sys.argv[2])
