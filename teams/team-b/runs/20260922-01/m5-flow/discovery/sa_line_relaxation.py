"""DISCOVERY ONLY (floating point, not a certificate).

Searches the x-only "line-load relaxation" R1 of a 17-square packing:
  * 17 squares with tilts; A-type tilt in [0, delta], T-type tilt in (delta, beta];
  * x-centres with w/2 <= x <= V - w/2;
  * a five-chain: chain members 0..4 with x_{k+1}-x_k >= (h_k+h_{k+1})/2, h=1/w,
    the three interior members of type T;
  * for EVERY vertical line x=s the sum of the open interior chord lengths of all
    squares is <= V.
Every actual packing in [0,V]^2 satisfies R1 (chords on a line are disjoint).
Objective = integral of max(0, load(s)-V) over a grid; 0 means (grid-)feasible.

usage: python sa_line_relaxation.py SEED NT CHAINENDS STEPS
  NT = number of T squares (4 or 5); CHAINENDS in {AA, TA, TT}
"""
import math, random, sys, json

V = 11689 / 2500
DELTA = 1 / 64
BETA = math.radians(8.28)
STEP = 0.002
GRID = [i * STEP for i in range(int(V / STEP) + 1)]
NG = len(GRID)


def profile(t, u):
    a = abs(u)
    if t == 0:
        return 1.0 if a < 0.5 else 0.0
    c, s = math.cos(t), math.sin(t)
    if a <= (c - s) / 2:
        return 1 / c
    if a < (c + s) / 2:
        return ((c + s) / 2 - a) / (c * s)
    return 0.0


def width(t):
    return math.cos(t) + math.sin(t)


def contrib(t, x):
    w = width(t)
    lo = max(0, int((x - w / 2) / STEP) - 1)
    hi = min(NG - 1, int((x + w / 2) / STEP) + 2)
    return lo, [profile(t, GRID[i] - x) for i in range(lo, hi + 1)]


def run(seed, nt, ends, steps):
    rng = random.Random(seed)
    # squares: dicts with type, tilt, x, chain index or None
    sq = []
    # chain members
    types = {'AA': 'ATTTA', 'TA': 'TTTTA', 'TT': 'TTTTT'}[ends]
    for k in range(5):
        sq.append({'type': types[k], 'tilt': BETA if types[k] == 'T' else 0.0, 'chain': k})
    nT_chain = types.count('T')
    for _ in range(nt - nT_chain):
        sq.append({'type': 'T', 'tilt': rng.uniform(DELTA * 1.01, BETA), 'chain': None})
    while len(sq) < 17:
        sq.append({'type': 'A', 'tilt': 0.0, 'chain': None})
    # initial x: chain tight from left
    x = 0
    for k in range(5):
        w = width(sq[k]['tilt']); h = 1 / w
        if k == 0:
            sq[k]['x'] = w / 2
        else:
            hp = 1 / width(sq[k - 1]['tilt'])
            sq[k]['x'] = sq[k - 1]['x'] + (hp + h) / 2
    for q in sq[5:]:
        w = width(q['tilt'])
        q['x'] = rng.uniform(w / 2, V - w / 2)

    load = [0.0] * NG
    cache = []
    for q in sq:
        lo, vals = contrib(q['tilt'], q['x'])
        cache.append((lo, vals))
        for j, v in enumerate(vals):
            load[lo + j] += v

    def excess():
        return sum(max(0.0, l - V) for l in load) * STEP

    def chain_ok():
        for k in range(5):
            q = sq[k]; w = width(q['tilt'])
            if q['x'] < w / 2 - 1e-12 or q['x'] > V - w / 2 + 1e-12:
                return False
        for k in range(4):
            a, b = sq[k], sq[k + 1]
            if b['x'] - a['x'] < (1 / width(a['tilt']) + 1 / width(b['tilt'])) / 2 - 1e-12:
                return False
        return True

    cur = excess()
    T0 = 0.02
    best = (cur, None)
    for it in range(steps):
        temp = T0 * (1 - it / steps) + 1e-7
        i = rng.randrange(17)
        q = sq[i]
        old = (q['x'], q['tilt'])
        sigma = 0.3 * (1 - it / steps) + 0.003
        if rng.random() < 0.8 or q['type'] == 'A':
            q['x'] += rng.gauss(0, sigma)
            if q['type'] == 'A' and rng.random() < 0.1:
                q['tilt'] = rng.uniform(0, DELTA)
        else:
            q['tilt'] = min(BETA, max(DELTA * 1.0001, q['tilt'] + rng.gauss(0, 0.02)))
        w = width(q['tilt'])
        if q['x'] < w / 2 or q['x'] > V - w / 2 or (q['chain'] is not None and not chain_ok()):
            q['x'], q['tilt'] = old
            continue
        lo0, v0 = cache[i]
        lo1, v1 = contrib(q['tilt'], q['x'])
        idx = set(range(lo0, lo0 + len(v0))) | set(range(lo1, lo1 + len(v1)))
        before = sum(max(0.0, load[j] - V) for j in idx)
        for j, v in enumerate(v0):
            load[lo0 + j] -= v
        for j, v in enumerate(v1):
            load[lo1 + j] += v
        after = sum(max(0.0, load[j] - V) for j in idx)
        delta_e = (after - before) * STEP
        if delta_e <= 0 or rng.random() < math.exp(-delta_e / temp):
            cache[i] = (lo1, v1)
            cur += delta_e
            if cur < best[0] - 1e-12:
                best = (cur, [(p['type'], p['tilt'], p['x'], p['chain']) for p in sq])
        else:
            for j, v in enumerate(v1):
                load[lo1 + j] -= v
            for j, v in enumerate(v0):
                load[lo0 + j] += v
            q['x'], q['tilt'] = old
    return best, excess()


if __name__ == '__main__':
    seed, nt, ends, steps = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4])
    best, final = run(seed, nt, ends, steps)
    print('seed', seed, 'nT', nt, 'ends', ends, 'best excess', best[0], 'final', final)
    if best[1] is not None:
        out = sorted(best[1], key=lambda r: r[2])
        for r in out:
            print('  %s tilt=%.5f deg x=%.5f chain=%s' % (r[0], math.degrees(r[1]), r[2], r[3]))
        with open('sa_best_%d_%d_%s.json' % (seed, nt, ends), 'w') as f:
            json.dump({'excess': best[0], 'squares': best[1]}, f)
