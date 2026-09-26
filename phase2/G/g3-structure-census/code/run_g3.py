"""G3 violation-class searches (FLOAT): minimise the container side L over packings that VIOLATE a candidate
structure lemma.  Class conditions refer to the container walls; squares are unlabelled, so constraining chosen
labels is WLOG (we try several labelings).  Seeds: catalogued basins (D4-transformed so that the target corner /
wall is SW / W) and blind random starts.

Classes (spec 'NAME:p1:p2:...:seconds[:mode]', mode in mix|seed|blind):
  band:t1:t2:k        >= k squares with unsigned tilt in [t1,t2] deg          (violates TILT-DICHOTOMY(t1,t2;k-1))
  corner:tau:delta    corner SW holds no square with tilt <= tau within Chebyshev distance delta
                      (violates CORNER-AXIS(tau,delta)); every square: tilt>=tau or gapW>=delta or gapS>=delta
  wall:k:tau:delta    wall W has <= k-1 squares with tilt <= tau within delta (k-1 allowed labels)
                      (violates WALL-AXIS-MIN(k,tau,delta))
  frame:k:tau:delta   <= k-1 squares with tilt <= tau within delta of some wall (violates FRAME(k,tau,delta))
  cempty:r            no square within Euclidean distance r of corner SW (violates CORNER-OCCUPIED(r))
  tge:k:t             >= k squares with tilt >= t  (violates TILTED-MAX(k-1,t))
  central:tau:rho     some square with tilt <= tau has its centre within rho of the container centre
  cpoint:tau:r        every square has tilt <= tau or signed distance >= r from the container centre point
                      (violates CENTRE-STEEP(tau): the centre point lies inside a square of tilt > tau)
  afar:tau:delta      some square with tilt <= tau has all four wall gaps >= delta (violates AXIS-ON-FRAME(tau,delta))
  csteep:tau:delta    some square with tilt >= tau within Chebyshev distance delta of corner SW
                      (violates NO-STEEP-IN-CORNER(tau,delta))
Usage: run_g3.py OUT.jsonl SEED 'spec,spec,...'
"""
import sys, json, time, math, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine_g3 import (Ctx, minimize_E, squeeze, compress, mbh, clamp_class, feasible_start, tilts_deg,
                       container_feasible, wall_gaps, energy, FEAS)
from core_s6 import normalize, sep_min

N = 17
HP = math.pi / 2
WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
ALERT = WS + '/phase2/ALERT_CANDIDATE_BELOW_U.md'
U = 4.675530093604550951634
D2R = math.pi / 180


def load_seeds(Lmax=4.75):
    seeds, seen = [], set()
    for l in open(WS + '/phase1/C/catalogue.jsonl'):
        r = json.loads(l)
        b = r['basin']
        if b in seen or r['L'] > Lmax:
            continue
        seen.add(b)
        seeds.append(('cat:' + b, np.array(r['X'], float), r['L']))
    for r in json.load(open(WS + '/work/probe-structure/basins_all.json')):
        if r['L'] > Lmax:
            continue
        sq = np.array(r['sq'], float)
        X = np.concatenate([sq[:, 0], sq[:, 1], sq[:, 2]])
        k = 'ba:%.6f:%s' % (r['L'], r.get('tau_sorted', '')[:60])
        if k in seen:
            continue
        seen.add(k)
        seeds.append((k, X, r['L']))
    seeds.sort(key=lambda s: s[2])
    out, cnt = [], {}
    for s_ in seeds:                      # at most 2 seeds per level (L rounded to 1e-5)
        lv = round(s_[2], 5)
        if cnt.get(lv, 0) < 2:
            out.append(s_)
            cnt[lv] = cnt.get(lv, 0) + 1
    return out


def d4(X, L, g):
    """apply D4 element g in 0..7 to a configuration in [0,L]^2 (rotation by g%4 quarter turns, then reflection)."""
    x, y, t = X[:N].copy(), X[N:2 * N].copy(), X[2 * N:].copy()
    for _ in range(g % 4):     # rotate +90 deg about the centre: (x,y) -> (L-y, x)
        x, y = L - y, x
        t = t + HP
    if g >= 4:                 # reflect x -> L-x
        x = L - x
        t = -t
    return np.concatenate([x, y, t])


def build_ctx(cls, P, X, L, rng, trial):
    """returns (ctx, meta) for class cls with params P, labels chosen from configuration X (container [0,L]^2)."""
    ctx = Ctx(N)
    tau = tilts_deg(X)
    g = wall_gaps(X, L)
    meta = {}
    if cls == 'band':
        t1, t2, k = P[0], P[1], int(P[2])
        mid = 0.5 * (t1 + t2)
        # distance of each tilt to the band; prefer squares already in/near the band
        dist = np.where(tau < t1, t1 - tau, np.where(tau > t2, tau - t2, 0.0))
        if trial == 0:
            pick = list(np.argsort(dist + 1e-3 * rng.random(N))[:k])
        else:
            w = np.exp(-dist / 8.0)
            pick = list(rng.choice(N, k, replace=False, p=w / w.sum()))
        for i in pick:
            ctx.tge[i] = t1 * D2R
            ctx.tle[i] = t2 * D2R
        meta['pick'] = [int(i) for i in pick]
    elif cls == 'tge':
        k, t = int(P[0]), P[1]
        order = np.argsort(-tau + 1e-3 * rng.random(N))
        pick = list(order[:k]) if trial == 0 else list(rng.choice(N, k, replace=False, p=(tau + 5) / (tau + 5).sum()))
        for i in pick:
            ctx.tge[i] = t * D2R
        meta['pick'] = [int(i) for i in pick]
    elif cls == 'corner':
        tt, dl = P[0], P[1]
        for i in range(N):
            ctx.dj[i] = 1
            ctx.djtau[i] = tt * D2R
            ctx.djdel[i] = dl
            ctx.djw[i, 0] = 1
            ctx.djw[i, 2] = 1
            ctx.djmode[i] = 0
    elif cls == 'wall':
        k, tt, dl = int(P[0]), P[1], P[2]
        cand = [i for i in np.argsort(g[0]) if tau[i] <= tt + 1.0]
        allowed = []
        if k - 1 > 0:
            if trial == 0 or len(cand) <= k - 1:
                allowed = cand[:k - 1]
            else:
                allowed = list(rng.choice(cand[:max(k + 2, 4)], k - 1, replace=False))
        for i in range(N):
            if i in allowed:
                continue
            ctx.dj[i] = 1
            ctx.djtau[i] = tt * D2R
            ctx.djdel[i] = dl
            ctx.djw[i, 0] = 1
            ctx.djmode[i] = 0
        meta['allowed'] = [int(i) for i in allowed]
    elif cls == 'frame':
        k, tt, dl = int(P[0]), P[1], P[2]
        mg = g.min(0)
        cand = [i for i in np.argsort(mg) if tau[i] <= tt + 1.0]
        if trial == 0:
            allowed = cand[:k - 1]
        else:
            allowed = list(rng.choice(cand[:min(len(cand), k + 3)], min(k - 1, len(cand)), replace=False))
        for i in range(N):
            if i in allowed:
                continue
            ctx.dj[i] = 1
            ctx.djtau[i] = tt * D2R
            ctx.djdel[i] = dl
            ctx.djw[i, :] = 1
            ctx.djmode[i] = 1
        meta['allowed'] = [int(i) for i in allowed]
    elif cls == 'cempty':
        ctx.cemp[0] = 1
        ctx.crad = P[0]
    elif cls == 'afar':
        tt, dl = P[0], P[1]
        mgap = g.min(0)
        cand = [i for i in np.argsort(-mgap) if tau[i] <= max(tt, 10.0) + 1.0]
        if not cand:
            cand = list(np.argsort(tau))
        i = cand[0] if trial == 0 else int(rng.choice(cand[:5]))
        ctx.tle[i] = tt * D2R
        ctx.dj[i] = 1
        ctx.djtau[i] = 46.0 * D2R
        ctx.djdel[i] = dl
        ctx.djw[i, :] = 1
        ctx.djmode[i] = 1
        meta['pick'] = [int(i)]
    elif cls == 'cpoint':
        ctx.cp[:] = 1
        ctx.cptau = P[0] * D2R
        ctx.cpr = P[1]
    elif cls == 'csteep':
        tt, dl = P[0], P[1]
        cheb = np.maximum(g[0], g[2])
        order = list(np.argsort(cheb))
        i = order[0] if trial == 0 else int(rng.choice(order[:3]))
        ctx.tge[i] = tt * D2R
        ctx.nearw[i, 0] = 1
        ctx.nearw[i, 2] = 1
        ctx.neardel = dl
        meta['pick'] = [int(i)]
    elif cls == 'central':
        tt, rho = P[0], P[1]
        dc = np.hypot(X[:N] - L / 2, X[N:2 * N] - L / 2)
        cand = [i for i in np.argsort(dc) if tau[i] <= max(tt, 20.0)]
        if not cand:
            cand = list(np.argsort(dc))
        i = cand[0] if trial == 0 else int(rng.choice(cand[:4]))
        ctx.tle[i] = tt * D2R
        ctx.cen[i] = 1
        ctx.crho = rho
        meta['pick'] = [int(i)]
    else:
        raise ValueError(cls)
    return ctx, meta


def signed_dist_centre(X, L):
    x, y, t = X[:N], X[N:2 * N], X[2 * N:]
    c, s = np.cos(t), np.sin(t)
    dx, dy = L / 2 - x, L / 2 - y
    u = np.abs(c * dx + s * dy)
    w = np.abs(-s * dx + c * dy)
    inside = (u <= 0.5) & (w <= 0.5)
    out = np.hypot(np.maximum(u - 0.5, 0), np.maximum(w - 0.5, 0))
    return np.where(inside, np.maximum(u, w) - 0.5, out)


def in_class(cls, P, X, L, tol=1e-7):
    """independent (non-penalty) evaluation of the violation-class condition in the container frame."""
    tau = tilts_deg(X)
    g = wall_gaps(X, L)
    if cls == 'band':
        t1, t2, k = P[0], P[1], int(P[2])
        return int(((tau >= t1 - tol) & (tau <= t2 + tol)).sum()) >= k
    if cls == 'tge':
        return int((tau >= P[1] - tol).sum()) >= int(P[0])
    if cls == 'corner':
        tt, dl = P[0], P[1]
        hold = (tau < tt - tol) & (g[0] < dl - tol) & (g[2] < dl - tol)
        return not hold.any()
    if cls == 'wall':
        k, tt, dl = int(P[0]), P[1], P[2]
        near = (tau < tt - tol) & (g[0] < dl - tol)
        return int(near.sum()) <= k - 1
    if cls == 'frame':
        k, tt, dl = int(P[0]), P[1], P[2]
        near = (tau < tt - tol) & (g.min(0) < dl - tol)
        return int(near.sum()) <= k - 1
    if cls == 'central':
        tt, rho = P[0], P[1]
        dc = np.hypot(X[:N] - L / 2, X[N:2 * N] - L / 2)
        return bool(((tau <= tt + tol) & (dc <= rho + tol)).any())
    if cls == 'afar':
        tt, dl = P[0], P[1]
        return bool(((tau <= tt + tol) & (g.min(0) >= dl - tol)).any())
    if cls == 'cpoint':
        tt, r = P[0], P[1]
        sd = signed_dist_centre(X, L)
        return bool(((tau <= tt + tol) | (sd >= r - tol)).all())
    if cls == 'csteep':
        tt, dl = P[0], P[1]
        return bool(((tau >= tt - tol) & (g[0] <= dl + tol) & (g[2] <= dl + tol)).any())
    if cls == 'cempty':
        r = P[0]
        x, y, t = X[:N], X[N:2 * N], X[2 * N:]
        c, s = np.cos(t), np.sin(t)
        u = c * (-x) + s * (-y)
        w = -s * (-x) + c * (-y)
        d = np.hypot(np.maximum(np.abs(u) - 0.5, 0), np.maximum(np.abs(w) - 0.5, 0))
        return bool((d >= r - tol).all())
    raise ValueError(cls)


def finish(X, L, ctx, cls, P, t0, meta):
    rec = dict(meta)
    feas = bool(container_feasible(X, L, tol=1e-10))
    inc = bool(in_class(cls, P, X, L))
    rec.update(cls=cls, P=list(P), L=float(L), feasible=feas, in_class=inc,
               tau_sorted=sorted([round(float(v), 3) for v in tilts_deg(X)], reverse=True),
               cpu_s=round(time.process_time() - t0, 2))
    if feas and inc:
        rec['X'] = [float(v) for v in X]
        if L < U - 1e-9:
            with open(ALERT, 'a') as f:
                f.write('# ALERT (g3-structure-census run_g3): float-feasible configuration below U\n')
                f.write(json.dumps(rec) + '\n')
    else:
        rec['X'] = [float(v) for v in X]
        rec['L_invalid'] = rec.pop('L')
        rec['L'] = None
    return rec


def seed_chain(seed, cls, P, rng, trial, hops, maxfail, deadline):
    name, X0, Lseed = seed
    t0 = time.process_time()
    X, L0 = normalize(np.asarray(X0, float), N)
    g = int(rng.integers(0, 8)) if trial > 0 or cls in ('corner', 'wall', 'cempty', 'csteep') else 0
    if name.startswith('extra:') and trial == 0:
        g = 0                               # continuation seeds keep their frame
    X = d4(X, L0, g)
    ctx, meta = build_ctx(cls, P, X, L0, rng, trial)
    Y = clamp_class(X, ctx)
    Y, L = feasible_start(Y, ctx, L0, grow=1.01, tries=60)
    if Y is None:
        return dict(kind='seed', seed=name, trial=trial, L=None, note='no feasible start')
    Y, L = compress(Y, L, ctx, rng, r0=0.01, rmin=0.0025, stage_fail=60, stage_hops=200, deadline=deadline)
    Y, L, acc = mbh(Y, L, ctx, rng, hops, maxfail, deadline=deadline)
    meta.update(kind='seed', seed=name, L_seed=float(Lseed), trial=trial, d4=g, acc=acc)
    return finish(Y, L, ctx, cls, P, t0, meta)


def blind_chain(cls, P, rng, hops, maxfail, deadline):
    t0 = time.process_time()
    L0 = 5.1
    x = rng.uniform(0.5, L0 - 0.5, N)
    y = rng.uniform(0.5, L0 - 0.5, N)
    mode = int(rng.integers(0, 3))
    t = np.zeros(N)
    if mode == 0:
        t = rng.uniform(0, HP, N) * (rng.random(N) < 0.4)
    elif mode == 1:
        a = rng.uniform(0.6, 0.78)
        t[:7] = a + rng.normal(0, 0.03, 7)
    else:
        t = rng.normal(0, 0.05, N)
        t[:6] = math.pi / 4 + rng.normal(0, 0.1, 6)
    X = np.concatenate([x, y, t])
    ctx, meta = build_ctx(cls, P, X, L0, rng, 1)
    X = clamp_class(X, ctx)
    X, L = feasible_start(X, ctx, L0, grow=1.03, tries=30)
    if X is None:
        return dict(kind='blind', L=None, note='no feasible start')
    X, L = compress(X, L, ctx, rng, deadline=deadline)
    X, L, acc = mbh(X, L, ctx, rng, hops, maxfail, deadline=deadline)
    meta.update(kind='blind', acc=acc)
    return finish(X, L, ctx, cls, P, t0, meta)


def main():
    out, seed, specs = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    maxseedL = float(sys.argv[4]) if len(sys.argv) > 4 else 4.70
    rng = np.random.default_rng(seed)
    seeds = [s for s in load_seeds() if s[2] <= maxseedL]
    if len(sys.argv) > 5:                 # extra seed file (records with X, L): used first, in file order
        extra = []
        for k, l in enumerate(open(sys.argv[5])):
            r = json.loads(l)
            if r.get('X') is not None and r.get('L') is not None:
                extra.append(('extra:%d:%.6f' % (k, r['L']), np.array(r['X'], float), r['L']))
        if len(sys.argv) > 6 and sys.argv[6] == 'only':
            seeds = extra
        else:
            seeds = extra + seeds
    f = open(out, 'a')
    for spec in specs.split(','):
        parts = spec.split(':')
        cls = parts[0]
        nump = {'band': 3, 'tge': 2, 'corner': 2, 'wall': 3, 'frame': 3, 'cempty': 1, 'central': 2, 'cpoint': 2, 'csteep': 2, 'afar': 2}[cls]
        P = [float(v) for v in parts[1:1 + nump]]
        secs = float(parts[1 + nump])
        mode = parts[2 + nump] if len(parts) > 2 + nump else 'mix'
        tstart = time.process_time()
        wall0 = time.time()
        si, trial, nch, best = 0, 0, 0, None
        while time.process_time() - tstart < secs and time.time() - wall0 < 2.0 * secs:
            deadline = time.time() + 90
            use_seed = (mode == 'seed') or (mode == 'mix' and nch % 3 != 2)
            try:
                if use_seed:
                    rec = seed_chain(seeds[si], cls, P, rng, trial, 1200, 100, deadline)
                    si += 1
                    if si >= len(seeds):
                        si = 0
                        trial += 1
                else:
                    rec = blind_chain(cls, P, rng, 2500, 120, deadline)
            except Exception as e:
                rec = dict(kind='error', err=repr(e)[:300])
            nch += 1
            rec['spec'] = spec
            f.write(json.dumps(rec) + '\n')
            f.flush()
            if rec.get('L') is not None and (best is None or rec['L'] < best):
                best = rec['L']
        f.write(json.dumps(dict(kind='spec_done', spec=spec, chains=nch, best=best,
                                cpu_s=round(time.process_time() - tstart, 1))) + '\n')
        f.flush()


if __name__ == '__main__':
    main()
