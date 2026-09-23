"""DISCOVERY ONLY (floats): point search in the refined positional system (line budgets +
gap probes + pins + chain + J-membership + wall-coupled widths) for m = 8, row F1, at a FIXED
phase c.  For every combinatorial survivor (pinned J filtered by pins) and every pair vector a,
random restarts + Hooke-Jeeves pattern search minimise the total squared violation over
(c, x_1..x_8).  A point with all slacks > 0 is a feasible point of the relaxation used by
certify_refined.py, i.e. evidence that the refined abstraction does NOT exclude m = 8.
usage: python m8_point_search.py [restarts] [chunk nchunks]"""
import sys, random, math, json
from itertools import product, combinations_with_replacement
from fractions import Fraction as F
import refined_m6_float as RF
import refined_gap_float as G
import certify_m5 as C

V = RF.V; H = RF.H; R = RF.R; S = RF.S; b = RF.b; wb = RF.wb; wd = RF.wd
CL, CH = RF.cl, RF.ch


def lines(c):
    q = [c + j * S for j in range(4)]; r = [V - x for x in q]
    return [q[0], r[3], q[1], r[2], q[2], r[1], q[3], r[0]]


def gfun(W, u):
    if u >= 0.5:
        return 0.0
    return min(1.0, max(0.0, (W - 2 * u) / (W * W - 1)))


def Wx(x):
    return min(wb, 2 * x, 2 * (V - x))


def slacks(c, xs, Js, a):
    out = []
    out.append(c - CL); out.append(CH - c)
    Ls = lines(c)
    nA = [0] * 8
    for k, v in enumerate(a):
        nA[k] += v; nA[k + 1] += v
    for i, (x, J) in enumerate(zip(xs, Js)):
        out.append(x - wd / 2); out.append(V - wd / 2 - x)
        if i < 3:
            out.append(x - RF.Pm[i]); out.append(RF.Pp[i] - x)
        for L in range(8):
            d = abs(x - Ls[L])
            out.append(RF.lRin - d if L in J else d - RF.lRout)
    out.append(xs[1] - xs[0] - b); out.append(xs[2] - xs[1] - b)
    for L in range(8):
        tot = H * nA[L]
        for x, J in zip(xs, Js):
            v = gfun(Wx(x), abs(x - Ls[L]))
            if L in J:
                v = max(v, R)
            tot += v
        out.append(V - tot)
    for (i1, i2) in ((0, 1), (1, 2)):
        mu = (xs[i1] + xs[i2]) / 2
        k = None
        for kk in range(7):
            if Ls[kk] < mu < Ls[kk + 1]:
                k = kk
        if k is None:
            continue
        tot = H * a[k] + 2 * gfun(wb, (xs[i2] - xs[i1]) / 2)
        for i, x in enumerate(xs):
            if i not in (i1, i2):
                tot += gfun(Wx(x), abs(x - mu))
        out.append(V - tot)
    return out


def pen(v, margin=1e-4):
    return sum((margin - s) ** 2 for s in v if s < margin)


def local(c, xs, Js, a, rng, steps=4000):
    cur = pen(slacks(c, xs, Js, a))
    st = [0.02] * (len(xs) + 1)
    for it in range(steps):
        i = rng.randrange(len(xs) + 1)
        d = rng.choice((-1, 1)) * st[i] * rng.random()
        if i == 0:
            nc, nxs = c + d * 0.01, xs
        else:
            nc, nxs = c, list(xs); nxs[i - 1] += d
        v = pen(slacks(nc, nxs, Js, a))
        if v <= cur:
            c, xs, cur = nc, nxs, v
            st[i] = min(0.1, st[i] * 1.5)
        else:
            st[i] = max(1e-7, st[i] * 0.7)
        if cur == 0.0:
            break
    return cur, c, xs


def init_boxes(Js):
    out = []
    for i, J in enumerate(Js):
        lo, hi = wd / 2, V - wd / 2
        if i < 3:
            lo, hi = max(lo, RF.Pm[i]), min(hi, RF.Pp[i])
        for L in J:
            lo = max(lo, RF.LINT[L][0] - RF.lRin); hi = min(hi, RF.LINT[L][1] + RF.lRin)
        out.append((lo, hi))
    return out


if __name__ == '__main__':
    restarts = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    chunk, nch = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1)
    m = 8; nAtot = 17 - m
    Hf = F(RF.row['H']); Rf = C.V - 4 * Hf
    def pin_ok(k, I):
        lo, hi = RF.Pm[k], RF.Pp[k]
        for L in range(8):
            llo, lhi = RF.LINT[L]
            dmin = max(0, llo - hi, lo - lhi); dmax = max(abs(hi - llo), abs(lhi - lo))
            if L in I and dmin >= RF.lRin: return False
            if L not in I and dmax < RF.lRout: return False
        return True
    pin_opts = {P: [I for I in C.INTS if C.PIN_R[P] <= set(I) and pin_ok(k, I)] for k, P in enumerate(['P1', 'P2', 'P3'])}
    pats = []
    for J1, J2, J3 in product(pin_opts['P1'], pin_opts['P2'], pin_opts['P3']):
        for ex in combinations_with_replacement(C.INTS, m - 3):
            caps = []
            for L in range(8):
                nH = sum(1 for P in C.PIN_H if L in C.PIN_H[P])
                nR = sum(1 for P, J in (('P1', J1), ('P2', J2), ('P3', J3)) if L in J and L not in C.PIN_H[P])
                nR += sum(1 for J in ex if L in J)
                caps.append(C.line_cap(Hf, Rf, nH, nR))
            if C.max_A(caps) >= nAtot:
                pats.append({'P1': J1, 'P2': J2, 'P3': J3, 'extras': ex, 'caps': caps})
    only = None
    if len(sys.argv) > 4 and sys.argv[4] == 'logonly':
        import ast
        only = set()
        for line in open('refined_gap_m8.log').read().splitlines()[3:]:
            parts = ast.literal_eval('[' + line.split(' [(')[0].replace('] [', '], [') + ']')
            P1, P2, P3, ex = parts[0], parts[1], parts[2], parts[3]
            key = (tuple(C.NAMES.index(n) for n in P1), tuple(C.NAMES.index(n) for n in P2),
                   tuple(C.NAMES.index(n) for n in P3), tuple(sorted(tuple(C.NAMES.index(n) for n in J) for J in ex)))
            only.add(key)
        print('log patterns', len(only), flush=True)
    rng = random.Random(12345 + chunk)
    found = []; best_overall = []
    for idx, p in enumerate(pats):
        if idx % nch != chunk:
            continue
        if only is not None and (p['P1'], p['P2'], p['P3'], tuple(sorted(p['extras']))) not in only:
            continue
        Js = [set(p['P1']), set(p['P2']), set(p['P3'])] + [set(J) for J in p['extras']]
        bx = init_boxes(Js)
        if any(lo > hi for lo, hi in bx):
            continue
        for a in G.pair_avecs(p['caps'], nAtot):
            best = (float('inf'), None, None)
            for r in range(restarts):
                c = rng.uniform(CL, CH)
                xs = [rng.uniform(lo, hi) for lo, hi in bx]
                v, c2, xs2 = local(c, xs, Js, a, rng)
                if v < best[0]:
                    best = (v, c2, xs2)
                if v == 0.0:
                    break
            best_overall.append((best[0], idx, a))
            if best[0] == 0.0:
                sl = min(slacks(best[1], best[2], Js, a))
                rec = {'idx': idx, 'P1': [C.NAMES[j] for j in p['P1']], 'P2': [C.NAMES[j] for j in p['P2']],
                       'P3': [C.NAMES[j] for j in p['P3']], 'extras': [[C.NAMES[j] for j in J] for J in p['extras']],
                       'caps': p['caps'], 'a': list(a), 'c': best[1], 'x': best[2], 'min_slack': sl}
                found.append(rec)
                print('FEASIBLE', json.dumps(rec), flush=True)
    best_overall.sort()
    print('chunk', chunk, 'feasible cases', len(found), 'closest infeasible:', best_overall[:5], flush=True)
    json.dump(found, open('m8_point_found_c%d.json' % chunk, 'w'), indent=1)
