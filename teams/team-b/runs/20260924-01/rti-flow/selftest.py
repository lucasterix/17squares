"""selftest.py -- randomized tests of the exact kernel (worker rti-flow).  Tests of proved statements
and of the implementation; NOT part of any proof.

Replay (from this directory; Python 3.12 stdlib; never -O):
    python selftest.py            -> last line  SELFTEST: PASS
Writes logs/selftest.json.  Deterministic (random.Random(20260924)).

T1  fast K sign (flowgeo.ksign) == kfield's own K.sign on 3000 random K elements built from E1's
    coordinates (including exact zeros and tiny differences).
T2  projections vs brute force: random admissible rational configurations of 2..6 tilted squares
    (Pythagorean frames) in [0, L]^2, random b in {1, 64/65, 9/10, 1 - 1/50}, random side a in
    {1, 15/16}, random closed strip: every grid centre (step 1/32 in x, 1/128 in y) that is free
    by an independent separating-axis test (core vs obstacle vertex projections on e_x, e_y, u, v)
    has its height in the computed projection Y; every witness point returned with Y is free by
    the separating-axis test.
T3  flow >= actual: random greedy placements of disjoint b-cores (sampled centres, SAT-free) never
    exceed the flow bound, for 4 random phase pairs per configuration.
T4  Jets vs points: for random rational translation families (sigma in (0, 1/1024]), the Jet
    projection Y(sigma) evaluated at 3 random rational sigma equals the exact rational projection
    computed directly at that sigma (end points compared exactly).  A family whose Jet computation
    raises StructureBreak is skipped and counted; families are drawn until 12 are compared (at
    most 80 draws).
"""
import json
import os
import random
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kfield  # noqa: E402
from flowgeo import (Jet, Obstacle, Region, flow_bound, ksign, sgn, le, lt, half,  # noqa: E402
                     StructureBreak)

RNG = random.Random(20260924)
FAIL = []
OUT = {}
FRAMES = [(Fr(3, 5), Fr(4, 5)), (Fr(4, 5), Fr(3, 5)), (Fr(5, 13), Fr(12, 13)), (Fr(12, 13), Fr(5, 13)),
          (Fr(8, 17), Fr(15, 17)), (Fr(20, 29), Fr(21, 29)), (Fr(7, 25), Fr(24, 25)), (Fr(1), Fr(0))]


def ok(c, m):
    if not c:
        FAIL.append(m)
        print('  FAILED:', m, flush=True)
    return c


def t1():
    E = kfield.e1_exact()
    pool = [E['L'], E['c'], E['s'], E['c7'], E['s7']] + [q[0] for q in E['sq']] + [q[1] for q in E['sq']]
    n = bad = zeros = 0
    for _ in range(3000):
        k = RNG.randint(1, 4)
        x = kfield.K.const(Fr(RNG.randint(-50, 50), RNG.randint(1, 20)))
        for _ in range(k):
            x = x + RNG.choice(pool) * Fr(RNG.randint(-9, 9), RNG.randint(1, 9))
        if RNG.random() < 0.1:
            y = x - x
        elif RNG.random() < 0.2:
            y = x - kfield.K.const(Fr(round(float(x) * 10 ** 12), 10 ** 12))   # tiny value
        else:
            y = x
        s1, s2 = ksign(y), y.sign()
        n += 1
        zeros += s2 == 0
        if s1 != s2:
            bad += 1
    ok(bad == 0, f'T1 ksign == K.sign on {n} elements')
    OUT['T1'] = {'n': n, 'zeros': zeros, 'mismatches': bad}
    print(f'T1: {n} K elements, {zeros} exact zeros, mismatches {bad}', flush=True)


def sat_free(core_c, b, ob):
    """interiors of the axis core (centre core_c, side b) and obstacle ob disjoint?  (SAT)"""
    x, y = core_c
    h = half(b)
    P = [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)]
    Q = ob.verts()
    axes = [(1, 0), (0, 1), (ob.c, ob.s), (-ob.s, ob.c)]
    for (nx, ny) in axes:
        p = [nx * u + ny * v for (u, v) in P]
        q = [nx * u + ny * v for (u, v) in Q]
        if max(p) <= min(q) or max(q) <= min(p):
            return True
    return False


def random_config():
    for _ in range(200):
        L = Fr(RNG.randint(300, 500), 100)
        n = RNG.randint(2, 6)
        a = RNG.choice([Fr(1), Fr(15, 16)])
        obs = []
        tries = 0
        while len(obs) < n and tries < 400:
            tries += 1
            c, s = RNG.choice(FRAMES)
            w = (c + s) * a / 2
            zx = Fr(RNG.randint(0, 1000), 1000) * (L - 2 * w) + w
            zy = Fr(RNG.randint(0, 1000), 1000) * (L - 2 * w) + w
            ob = Obstacle(zx, zy, c, s, len(obs), a)
            if all(disjoint(ob, o) for o in obs):
                obs.append(ob)
        if len(obs) >= 2:
            return L, obs
    raise RuntimeError('no configuration')


def disjoint(o1, o2):
    P, Q = o1.verts(), o2.verts()
    for R in (P, Q):
        for k in range(4):
            (x1, y1), (x2, y2) = R[k], R[(k + 1) % 4]
            n = (y2 - y1, x1 - x2)
            p = [n[0] * u + n[1] * v for (u, v) in P]
            q = [n[0] * u + n[1] * v for (u, v) in Q]
            if max(p) <= min(q) or max(q) <= min(p):
                return True
    return False


def in_Y(Y, y):
    return any(a <= y <= e for (a, e) in Y)


def t2(ncfg=40):
    npts = nfree = nwit = 0
    for it in range(ncfg):
        L, obs = random_config()
        b = RNG.choice([Fr(1), Fr(64, 65), Fr(9, 10), Fr(49, 50)])
        reg = Region(obs, L, b)
        x0 = Fr(RNG.randint(0, int(100 * (L - 1))), 100)
        x1 = x0 + b
        Y, wit = reg.projection(x0, x1)
        for w in wit:
            if w[0] == 'point':
                yy, xx = w[1], w[2]
            else:
                yy, xx = w[3], w[4]
            nwit += 1
            ok(all(sat_free((xx, yy), b, o) for o in obs) and le(x0, xx) and le(xx, x1),
               f'T2 cfg {it}: witness ({float(xx):.4f}, {float(yy):.4f}) free')
        xa, xb = max(x0, b / 2), min(x1, L - b / 2)
        if xa > xb:
            continue
        gx = [xa + (xb - xa) * Fr(i, 32) for i in range(33)]
        ny = int((L - b) * 128)
        gy = [b / 2 + Fr(j, 128) for j in range(ny + 1)] + [L - b / 2]
        for y in gy:
            for x in gx:
                npts += 1
                if all(sat_free((x, y), b, o) for o in obs):
                    nfree += 1
                    if not in_Y(Y, y):
                        ok(False, f'T2 cfg {it}: free grid centre ({float(x):.4f},{float(y):.4f}) not in Y')
                        break
    OUT['T2'] = {'configs': ncfg, 'grid_points': npts, 'free_points': nfree, 'witnesses': nwit}
    print(f'T2: {ncfg} configurations, {npts} grid centres ({nfree} free, all inside Y), {nwit} witnesses free',
          flush=True)


def t3(ncfg=25):
    worst = 0
    for it in range(ncfg):
        L, obs = random_config()
        b = RNG.choice([Fr(1), Fr(64, 65), Fr(9, 10)])
        placed = []
        for _ in range(1500):
            x = b / 2 + Fr(RNG.randint(0, 10 ** 4), 10 ** 4) * (L - b)
            y = b / 2 + Fr(RNG.randint(0, 10 ** 4), 10 ** 4) * (L - b)
            if all(sat_free((x, y), b, o) for o in obs) and \
                    all(abs(x - u) >= b or abs(y - v) >= b for (u, v) in placed):
                placed.append((x, y))
        rv = Region(obs, L, b)
        rh = Region([o.transposed() for o in obs], L, b)
        for _ in range(4):
            al, be = Fr(RNG.randint(0, 99), 100) * b, Fr(RNG.randint(0, 99), 100) * b
            f = flow_bound(rv, rh, al, be)
            ok(f >= len(placed), f'T3 cfg {it}: flow {f} >= placed {len(placed)}')
            worst = max(worst, len(placed) - f)
    OUT['T3'] = {'configs': ncfg, 'max(placed - flow)': worst}
    print(f'T3: {ncfg} configurations x 4 phases: flow >= greedy placement always (max placed-flow {worst})',
          flush=True)


def t4(nfam=12, max_tries=80):
    done = skipped = 0
    it = -1
    while done < nfam and it + 1 < max_tries:
        it += 1
        L, obs = random_config()
        s0 = Fr(1, 1024)
        v = [(Fr(RNG.randint(-20, 20), 10), Fr(RNG.randint(-20, 20), 10)) for _ in obs]
        dL = Fr(RNG.randint(-10, 0), 10)
        b = RNG.choice([Fr(1), Fr(64, 65)])
        jobs = [Obstacle(Jet(o.zx, dx, s0), Jet(o.zy, dy, s0), o.c, o.s, o.label, o.side)
                for o, (dx, dy) in zip(obs, v)]
        JL = Jet(L, dL, s0)
        x0 = Fr(RNG.randint(0, int(100 * (L - 1))), 100)
        try:
            Yj, _ = Region(jobs, JL, b).projection(Jet(x0, 0, s0), Jet(x0 + b, 0, s0))
        except StructureBreak:
            skipped += 1
            continue
        for _ in range(3):
            sg = Fr(RNG.randint(1, 1000), 1000) * s0
            pobs = [Obstacle(o.zx + dx * sg, o.zy + dy * sg, o.c, o.s, o.label, o.side)
                    for o, (dx, dy) in zip(obs, v)]
            Yp, _ = Region(pobs, L + dL * sg, b).projection(x0, x0 + b)
            def at(x):
                return x.at(sg) if isinstance(x, Jet) else x
            same = len(Yp) == len(Yj) and all(at(a) == a2 and at(e) == e2
                                              for ((a, e), (a2, e2)) in zip(Yj, Yp))
            ok(same, f'T4 family {it}: Jet projection at sigma = {sg} equals the direct projection')
        done += 1
    OUT['T4'] = {'families': nfam, 'compared': done, 'skipped_structure_break': skipped}
    print(f'T4: {done} random affine families compared at 3 points each ({skipped} skipped: structure break)',
          flush=True)


def main():
    t0 = time.time()
    t1()
    t2()
    t3()
    t4()
    with open(os.path.join(HERE, 'logs', 'selftest.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'results': OUT, 'fail': FAIL, 'seconds': round(time.time() - t0, 1)}, f, indent=1)
    print(f'time {time.time() - t0:.1f} s')
    if FAIL:
        print('SELFTEST: FAIL', FAIL[:5])
        sys.exit(1)
    print('SELFTEST: PASS')


if __name__ == '__main__':
    main()
