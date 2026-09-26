"""T2 (FULL-RING with protrusions), FLOAT.  12 ring squares: axis-parallel (tilt penalty, tau=0), each pinned to its wall(s):
0 BL, 1 BR, 2 TL, 3 TR (two walls each), 4,5 bottom, 6,7 top, 8,9 left, 10,11 right; 12..16 free.
Minimise L over ring slides + free poses.  mode 'prot': free squares unrestricted (protrusion into slots allowed);
mode 'inner': free squares additionally pinned away from the ring strips (control; must give 4+1/sqrt2 = s(5)+2).
Usage: run_t2.py OUT.jsonl SEED seconds mode
"""
import sys, json, time, math, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine_s6 import Ctx, minimize_E, squeeze, compress, mbh, clamp_class, feasible_start, tilts_deg, perturb, scale_to, FEAS
from core_s6 import sep_min, normalize
from polish_s6 import polish_robust, verts_of

N = 17
HP = math.pi / 2
WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
ALERT = WS + '/phase2/ALERT_CANDIDATE_BELOW_U.md'
U = 4.675530093604550951634
RING = list(range(12))
FREE = list(range(12, 17))
PINS = np.zeros((N, 4), np.int64)
for i, w in [(0, (0, 2)), (1, (1, 2)), (2, (0, 3)), (3, (1, 3)), (4, (2,)), (5, (2,)), (6, (3,)), (7, (3,)),
             (8, (0,)), (9, (0,)), (10, (1,)), (11, (1,))]:
    for k in w:
        PINS[i, k] = 1
CM = np.zeros(N, np.int64)
CM[RING] = 1


def ring_start(rng, L):
    x = np.zeros(N)
    y = np.zeros(N)
    t = np.zeros(N)
    x[0], y[0] = 0.5, 0.5
    x[1], y[1] = L - 0.5, 0.5
    x[2], y[2] = 0.5, L - 0.5
    x[3], y[3] = L - 0.5, L - 0.5

    def mids():
        g = rng.dirichlet([1, 1, 1]) * (L - 4)
        return 1 + g[0] + 0.5, 1 + g[0] + 1 + g[1] + 0.5
    a, b = mids(); x[4], x[5], y[4], y[5] = a, b, 0.5, 0.5
    a, b = mids(); x[6], x[7], y[6], y[7] = a, b, L - 0.5, L - 0.5
    a, b = mids(); y[8], y[9], x[8], x[9] = a, b, 0.5, 0.5
    a, b = mids(); y[10], y[11], x[10], x[11] = a, b, L - 0.5, L - 0.5
    mode = int(rng.integers(0, 3))
    if mode == 0:    # s(5)-like start, perturbed
        s = L - 2
        pts = [(1.5, 1.5), (L - 1.5, 1.5), (1.5, L - 1.5), (L - 1.5, L - 1.5), (L / 2, L / 2)]
        ang = [0, 0, 0, 0, math.pi / 4]
        for k, i in enumerate(FREE):
            x[i], y[i] = pts[k][0] + rng.normal(0, 0.15), pts[k][1] + rng.normal(0, 0.15)
            t[i] = ang[k] + rng.normal(0, 0.3)
    elif mode == 1:  # uniform
        for i in FREE:
            x[i], y[i] = rng.uniform(1.2, L - 1.2, 2)
            t[i] = rng.uniform(0, HP)
    else:            # tilted squares hugging the walls near slots
        for i in FREE:
            side = int(rng.integers(0, 4))
            u = rng.uniform(1.3, L - 1.3)
            v = 1.0 + rng.uniform(0.3, 0.8)
            if side == 0:
                x[i], y[i] = u, v
            elif side == 1:
                x[i], y[i] = u, L - v
            elif side == 2:
                x[i], y[i] = v, u
            else:
                x[i], y[i] = L - v, u
            t[i] = rng.uniform(0.3, 1.2)
    return np.concatenate([x, y, t])


def ring_perturb(X, ctx, L, rng):
    n = N
    if rng.random() < 0.35:
        Y = X.copy()
        for i in rng.choice(np.arange(4, 12), int(rng.integers(1, 3)), replace=False):
            if i in (4, 5, 6, 7):
                Y[i] += rng.normal(0, 0.15)
            else:
                Y[n + i] += rng.normal(0, 0.15)
        Y[FREE] += rng.normal(0, 0.02, 5)
        Y[n + np.array(FREE)] += rng.normal(0, 0.02, 5)
        return Y
    Y, _ = perturb(X, ctx, L, rng, movable=FREE)
    return Y


def ring_mbh(X, L, ctx, rng, hops, maxfail, dL=1e-5):
    fails = 0
    for h in range(hops):
        Lt = L - dL
        Y = ring_perturb(scale_to_ring(X, L, Lt), ctx, Lt, rng)
        if minimize_E(Y, ctx, Lt) <= FEAS:
            X, L = squeeze(Y, ctx, Lt)
            fails = 0
        else:
            fails += 1
            if fails >= maxfail:
                break
    return X, L


def scale_to_ring(X, L_from, L_to):
    return scale_to(X, N, L_from, L_to)


def protrusion(X, L):
    vx, vy = verts_of(X, N)
    out = []
    for i in FREE:
        d = max(0.0, 1 - vx[i].min(), 1 - vy[i].min(), vx[i].max() - (L - 1), vy[i].max() - (L - 1))
        out.append(round(float(d), 6))
    return out


def run_one(rng, mode):
    t0 = time.process_time()
    pins = PINS.copy()
    ctx = Ctx(N, CM, 0.0, pins)
    L0 = 4.95
    X = ring_start(rng, L0)
    X = clamp_class(X, ctx)
    X, L = feasible_start(X, ctx, L0, grow=1.02, tries=30)
    if X is None:
        return dict(L=None, note='no feasible start')
    X, L = compress(X, L, ctx, rng, r0=0.01, rmin=0.00125, stage_fail=80, stage_hops=300, movable=FREE)
    X, L = ring_mbh(X, L, ctx, rng, 2000, 120)
    tb = {}
    t = X[2 * N:]
    for i in RING:
        c = HP * math.floor(t[i] / HP + 0.5)
        tb[i] = (c, c)
    out = polish_robust(X, N, tb=tb, pins=pins)
    Xp, Lp = out['X'], out['L']
    okp = out['maxover'] < 1e-11 and sep_min(Xp, N, Lp) >= -1e-11
    # pin residuals and ring tilts after polish
    res = 0.0
    for i in RING:
        for w in range(4):
            if pins[i, w]:
                p = Xp[i] if w < 2 else Xp[N + i]
                res = max(res, abs(p - 0.5) if w % 2 == 0 else abs(Lp - 0.5 - p))
    ringtilt = float(max(tilts_deg(Xp, N)[RING]))
    Xn, Ln = normalize(X, N)
    rec = dict(mode=mode, L_squeeze=float(Ln), L_polish=float(Lp), feas_polish=bool(okp), pin_res=res,
               ring_tilt_max_deg=ringtilt, free_tilts=[round(float(v), 3) for v in tilts_deg(Xp, N)[FREE]],
               protrusion=protrusion(Xp, Lp), cpu_s=round(time.process_time() - t0, 2))
    good = okp and res < 1e-9 and ringtilt < 1e-7
    rec['valid'] = bool(good)
    rec['L'] = float(Lp) if good else None
    rec['X'] = [float(v) for v in Xp]
    if good and Lp < U - 1e-9:
        with open(ALERT, 'a') as f:
            f.write('# ALERT (p2-s6-scout run_t2): float-feasible ring configuration below U\n' + json.dumps(rec) + '\n')
    return rec


def main():
    out, seed, secs, mode = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    rng = np.random.default_rng(seed)
    f = open(out, 'a')
    t0 = time.process_time()
    w0 = time.time()
    n = 0
    best = None
    while time.process_time() - t0 < secs and time.time() - w0 < 2.5 * secs:
        try:
            rec = run_one(rng, mode)
        except Exception as e:
            rec = dict(err=repr(e)[:300])
        n += 1
        f.write(json.dumps(rec) + '\n')
        f.flush()
        if rec.get('L') is not None and (best is None or rec['L'] < best):
            best = rec['L']
    f.write(json.dumps(dict(kind='done', mode=mode, chains=n, best=best, cpu_s=round(time.process_time() - t0, 1))) + '\n')


if __name__ == '__main__':
    main()
