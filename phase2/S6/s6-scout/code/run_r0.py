"""T2 relaxation R0 (FLOAT): 4 axis corner squares pinned to the corners + 5 free squares.  The 8 edge ring squares are
replaced by the necessary single-square slot condition: the depth of a free square beyond the strip boundary
(distance 1 from a wall) is <= (g/2)|sin 2t|, g = L - 4 (a cap of depth d of a square with tilt phi has width
2d/sin(2 phi) and must fit in one slot of width <= g).  Every FULL-RING configuration satisfies R0, so
min_R0 <= min_FULLRING.  Usage: run_r0.py OUT.jsonl SEED seconds
"""
import sys, json, time, math, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine_r0 import Ctx, minimize_E, squeeze, compress, perturb, scale_to, clamp_class, feasible_start, tilts_deg, FEAS
from core_r0 import sep_min, normalize
from polish_s6 import verts_of

N = 9
HP = math.pi / 2
WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
FREE = list(range(4, 9))
PINS = np.zeros((N, 4), np.int64)
for i, w in [(0, (0, 2)), (1, (1, 2)), (2, (0, 3)), (3, (1, 3))]:
    for k in w:
        PINS[i, k] = 1
CM = np.zeros(N, np.int64)
CM[:4] = 1
SM = np.zeros(N, np.int64)
SM[FREE] = 1


def start(rng, L):
    x = np.zeros(N); y = np.zeros(N); t = np.zeros(N)
    x[0], y[0] = 0.5, 0.5
    x[1], y[1] = L - 0.5, 0.5
    x[2], y[2] = 0.5, L - 0.5
    x[3], y[3] = L - 0.5, L - 0.5
    mode = int(rng.integers(0, 3))
    if mode == 0:
        pts = [(1.5, 1.5), (L - 1.5, 1.5), (1.5, L - 1.5), (L - 1.5, L - 1.5), (L / 2, L / 2)]
        ang = [0, 0, 0, 0, math.pi / 4]
        for k, i in enumerate(FREE):
            x[i], y[i] = pts[k][0] + rng.normal(0, 0.2), pts[k][1] + rng.normal(0, 0.2)
            t[i] = ang[k] + rng.normal(0, 0.4)
    elif mode == 1:
        for i in FREE:
            x[i], y[i] = rng.uniform(1.2, L - 1.2, 2)
            t[i] = rng.uniform(0, HP)
    else:
        for i in FREE:
            side = int(rng.integers(0, 4))
            u = rng.uniform(1.3, L - 1.3)
            v = 1.0 + rng.uniform(0.3, 0.8)
            x[i], y[i] = [(u, v), (u, L - v), (v, u), (L - v, u)][side]
            t[i] = rng.uniform(0.3, 1.2)
    return np.concatenate([x, y, t])


def r0_check(X, L):
    """max violation of the R0 slot condition, of the corner pins, and float SAT feasibility."""
    n = N
    worst = 0.0
    g = L - 4.0
    for i in FREE:
        t = X[2 * n + i]
        h = 0.5 * (abs(math.cos(t)) + abs(math.sin(t)))
        allow = 0.5 * g * abs(math.sin(2 * t))
        for ax in range(2):
            p = X[ax * n + i]
            for dep in (1.0 - (p - h), (p + h) - (L - 1.0)):
                if dep > 0:
                    worst = max(worst, dep - allow)
    pin = 0.0
    for i in range(4):
        for w in range(4):
            if PINS[i, w]:
                p = X[i] if w < 2 else X[n + i]
                pin = max(pin, abs(p - 0.5) if w % 2 == 0 else abs(L - 0.5 - p))
    return worst, pin, float(max(tilts_deg(X, n)[:4]))


def mbh(X, L, ctx, rng, hops, maxfail, dL=1e-5):
    fails = 0
    for h in range(hops):
        Lt = L - dL
        Y, _ = perturb(scale_to(X, N, L, Lt), ctx, Lt, rng, movable=FREE)
        if minimize_E(Y, ctx, Lt) <= FEAS:
            X, L = squeeze(Y, ctx, Lt)
            fails = 0
        else:
            fails += 1
            if fails >= maxfail:
                break
    return X, L


def run_one(rng):
    t0 = time.process_time()
    ctx = Ctx(N, CM, 0.0, PINS, SM)
    L0 = 4.95
    X = start(rng, L0)
    X, L = feasible_start(X, ctx, L0, grow=1.02, tries=30)
    if X is None:
        return dict(L=None, note='no feasible start')
    X, L = compress(X, L, ctx, rng, r0=0.01, rmin=0.00125, stage_fail=80, stage_hops=300, movable=FREE)
    X, L = mbh(X, L, ctx, rng, 2000, 120)
    sat = sep_min(X, N, L)
    viol, pin, rt = r0_check(X, L)
    vx, vy = verts_of(X, N)
    prot = [round(float(max(0.0, 1 - vx[i].min(), 1 - vy[i].min(), vx[i].max() - (L - 1), vy[i].max() - (L - 1))), 6) for i in FREE]
    ok = sat >= -1e-9 and viol <= 1e-9 and pin <= 1e-9 and rt <= 1e-6
    return dict(L=float(L) if ok else None, L_raw=float(L), sat=float(sat), r0_viol=float(viol), pin=float(pin),
                ring_tilt=rt, free_tilts=[round(float(v), 3) for v in tilts_deg(X, N)[FREE]], protrusion=prot,
                valid=bool(ok), X=[float(v) for v in X], cpu_s=round(time.process_time() - t0, 2))


def main():
    out, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
    rng = np.random.default_rng(seed)
    f = open(out, 'a')
    t0 = time.process_time(); w0 = time.time(); n = 0; best = None
    while time.process_time() - t0 < secs and time.time() - w0 < 2.5 * secs:
        try:
            rec = run_one(rng)
        except Exception as e:
            rec = dict(err=repr(e)[:300])
        n += 1
        f.write(json.dumps(rec) + '\n'); f.flush()
        if rec.get('L') is not None and (best is None or rec['L'] < best):
            best = rec['L']
    f.write(json.dumps(dict(kind='done', chains=n, best=best, cpu_s=round(time.process_time() - t0, 1))) + '\n')


if __name__ == '__main__':
    main()
