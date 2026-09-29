"""FLOAT prototype of a g10 handover test for bnb2 nodes.
A node (17 classes, n=1, at side T) is handed to a g10 CHAIN certificate B0 (anchored, target U_hi, all 17 squares) if for
some D4 element g (acting on [0,T]^2) and a bijection class->square: for all L in [L_min, T] the scaled class box
(L/T) g(box) lies in [X_ref-rx, X_ref+rx] x [Y_ref-ry, Y_ref+ry] and the class angle set g(Theta) lies in
phi_ref + [elo, ehi] (mod pi/2).  L_min = 4.66001 (Kleddamag, EXTERN).  Reports per node: best D4, number of classes
that cannot be matched, and the worst excess (in length units / rad) of the best bottleneck assignment."""
import sys, json, math
from fractions import Fraction as F
import numpy as np
from scipy.optimize import linear_sum_assignment
T = 4675530093604551 / 10**15; LMIN = 4.66001
G10 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g10-local-tables/certs/reach/'


def kang(k):
    return 2 * math.atan(min(k / 6000, 20711 / 50000))


def class_geom(c):
    x0, x1, y0, y1 = (float(F(v)) for v in c['box'])
    a, b = kang(c['k0']), kang(c['k1'])
    # angle set (mod pi/2) as a list of intervals: sign + -> [a,b], sign - -> [-b,-a]; both signs: [-b,b] if a == 0,
    # [a, pi/2 - a] if b reaches 45 deg (k1 = 2486), else the two pieces separately
    if len(c['signs']) == 1:
        ivs = [(a, b)] if c['signs'][0] > 0 else [(-b, -a)]
    elif c['k0'] == 0:
        ivs = [(-b, b)]
    elif c['k1'] >= 2486:
        ivs = [(a, math.pi / 2 - a)]
    else:
        ivs = [(a, b), (-b, -a)]
    return (x0, x1, y0, y1), ivs


def d4_box(box, ivs, gi):
    x0, x1, y0, y1 = box
    refl, rot = gi // 4, gi % 4
    if refl:
        x0, x1 = T - x1, T - x0; ivs = [(-hi, -lo) for lo, hi in ivs]
    for _ in range(rot):   # (x,y) -> (T-y, x)
        x0, x1, y0, y1 = T - y1, T - y0, x0, x1
    return (x0, x1, y0, y1), ivs


def angle_excess(lo, hi, ref, elo, ehi):
    """smallest excess of [lo,hi] (shifted by multiples of pi/2) beyond ref+[elo,ehi]"""
    best = 1e9
    for m in range(-2, 3):
        a, b = lo + m * math.pi / 2, hi + m * math.pi / 2
        best = min(best, max(0.0, (ref + elo) - a, b - (ref + ehi)))
    return best


def check(classes, cert):
    B0 = json.load(open(G10 + cert))['B0']
    R = [(float(F(x)), float(F(y)), 2 * math.atan(float(F(t))), float(F(rx)), float(F(ry)), float(F(lo)), float(F(hi)))
         for x, y, t, rx, ry, lo, hi in zip(B0['X'], B0['Y'], B0['t'], B0['rx'], B0['ry'], B0['elo'], B0['ehi'])]
    geo = [class_geom(c) for c in classes]
    best = None
    for gi in range(8):
        cost = np.zeros((len(geo), len(R)))
        for i, (box, ang) in enumerate(geo):
            (x0, x1, y0, y1), ivs = d4_box(box, ang, gi)
            for j, (X, Y, ph, rx, ry, elo, ehi) in enumerate(R):
                ex = max(0.0, (X - rx) - x0 * LMIN / T, x1 - (X + rx), (Y - ry) - y0 * LMIN / T, y1 - (Y + ry))
                ea = max(angle_excess(lo, hi, ph, elo, ehi) for lo, hi in ivs)
                cost[i, j] = max(ex, ea)
        ri, ci = linear_sum_assignment(cost)
        worst = cost[ri, ci].max(); nbad = int((cost[ri, ci] > 0).sum())
        if best is None or (nbad, worst) < (best[0], best[1]):
            best = (nbad, worst, gi)
    return dict(n_bad=best[0], worst_excess=best[1], g=best[2], inside=best[0] == 0)


if __name__ == '__main__':
    rd, cert = sys.argv[1], sys.argv[2]
    root = json.load(open(rd + '/root.json'))
    nodes = {'r': dict(id='r', depth=0, classes=root['classes'])}; res = {}
    for line in open(rd + '/events.jsonl'):
        e = json.loads(line)
        if e['kind'] == 'node':
            nodes[e['node']['id']] = e['node']
        else:
            res[e['res']['id']] = e['res']
    out = []
    for nid in sorted(nodes, key=lambda n: nodes[n]['depth']):
        cl = nodes[nid]['classes']
        if len(cl) != 17 or any(c['n'] != 1 for c in cl):
            continue
        r = check(cl, cert); r.update(id=nid[:40], depth=nodes[nid]['depth'], status=res.get(nid, {}).get('status', 'open'))
        out.append(r)
    ins = [r for r in out if r['inside']]
    print('nodes checked', len(out), 'inside g10 box', len(ins), 'shallowest inside depth', min((r['depth'] for r in ins), default=None))
    for r in out[:3] + out[-3:]:
        print(r)
    json.dump(out, open(rd + '/g10_check_%s.json' % cert.replace('.json', ''), 'w'))
