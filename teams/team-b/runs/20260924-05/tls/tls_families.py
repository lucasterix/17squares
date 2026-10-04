"""tls_families.py -- worker tls (B-20260924-009, session 1): EXACT structured evader search.

Deliverable 2 of the prompt: exact rational configurations of four actual obstacle squares in the named
families, checked EXACTLY (Fractions) for disjointness, containment and TRUE capacity (with x-positions)
of every tight quadruple in BOTH directions, at L in {461300/99853, 4675530093/10^9, 11689/2500}.
Families:
  dom    two edge-adjacent pairs (dominoes), tilts in [38, 45] deg
  perp   perpendicular dominoes (one pair adjacent along u, the other along u'), tilts in [9, 45] deg
  hole   hole-placed seeds (4 distinct cells of the 4x4 grid, as in Team A's actual 14+2 packings),
         tilts in [9, 30] deg
  sliver anti-monotone window slivers (centres at gap centres shifted by (lambda - gap)/2), [9, 45] deg
Search: exact hill climbing on rational grids (steps k/400 in position, k/1000 in t = tan(theta/2)),
objective lexicographic (excess = max(0, lossH-3) + max(0, lossV-3), loss area), pinned seeds.
Budget (fixed before execution, recorded in TLS.tex Sec. 1): 4 families x 3 L x 6 seeds x 250 exact
evaluations.  Any configuration reaching excess 0 is an EXACT evader (re-checked by tls_evader.py).
Accepted necessary conditions (tau1 > 9, tau2 > 5.79, tau3 > 2.9415 deg, FC1-RANK) are enforced exactly.
Replay: python tls_families.py  (writes evaders/*.json and families/families_result.json)
"""
import json
import os
import random
import sys
import time
from fractions import Fraction as Fr

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tls_exact as X      # noqa: E402
import tls_evader as EV    # noqa: E402

LS = [('EXT461', X.EXT461), ('U_BELOW', X.U_BELOW), ('V', X.V)]
SEEDS = 6
EVALS = 250
TB = {d: EV.tan_half_deg_bounds(d) for d in (9, 30, 38, 45)}
T9, T579, T29415 = EV.tan_half_deg_bounds(9)[1], EV.tan_half_deg_bounds(Fr(579, 100))[1], \
    EV.tan_half_deg_bounds(Fr(29415, 10000))[1]


def trange(lo_deg, hi_deg):
    return EV.tan_half_deg_bounds(lo_deg)[1], EV.tan_half_deg_bounds(hi_deg)[0]


def accepted_ok(L, obst):
    ts = sorted((EV.t_eff(o['t']) for o in obst), reverse=True)
    if not (ts[0] > T9 and ts[1] > T579 and ts[2] > T29415):
        return False
    ws = [EV.width_of(o) for o in obst]
    if not all(w > X.W0_DESIGN for w in ws):
        return False
    return EV.fc1_rank_ok(L, ws)


def evaluate(L, obst):
    """(excess, area, H, V) exactly, or None if inadmissible / outside the accepted-open region."""
    if not accepted_ok(L, obst):
        return None
    P = X.polys_from_config(obst)
    try:
        X.check_admissible(P, L)
    except AssertionError:
        return None
    h = X.min_capacity(P, L, X.W0_TEST, want_witness=False)
    v = X.min_capacity([p.transposed() for p in P], L, X.W0_TEST, want_witness=False)
    lh, lv = 16 - h['min'], 16 - v['min']
    return (max(0, lh - 3) + max(0, lv - 3), h['loss_area'] + v['loss_area'], lh, lv)


def unit(t):
    return X.rot_from_t(t)


def rq(rng, lo, hi, den):
    return Fr(rng.randint(int(lo * den), int(hi * den)), den)


def seed_config(fam, rng, L):
    if fam == 'dom' or fam == 'perp':
        lo_t, hi_t = trange(38, 45) if fam == 'dom' else trange(9, 45)
        out = []
        for p in range(2):
            t = rq(rng, lo_t, hi_t, 1000) * (1 if rng.random() < 0.5 else -1)
            c, s = unit(t)
            along = (rng.random() < 0.5) if fam == 'dom' else (p == 0)
            dx, dy = (c, s) if along else (-s, c)
            x, y = rq(rng, 1, L - 1, 400), rq(rng, 1, L - 1, 400)
            out += [{'cx': x - dx / 2, 'cy': y - dy / 2, 't': t, 'pair': p, 'along': along},
                    {'cx': x + dx / 2, 'cy': y + dy / 2, 't': t, 'pair': p, 'along': along}]
        return out
    if fam == 'hole':
        lo_t, hi_t = trange(9, 30)
        cells = rng.sample(range(16), 4)
        return [{'cx': (k % 4 + Fr(1, 2)) * L / 4 + Fr(rng.randint(-20, 20), 400),
                 'cy': (k // 4 + Fr(1, 2)) * L / 4 + Fr(rng.randint(-20, 20), 400),
                 't': rq(rng, lo_t, hi_t, 1000) * (1 if rng.random() < 0.5 else -1)} for k in cells]
    if fam == 'sliver':
        lo_t, hi_t = trange(9, 45)
        A, l, T = X.consts(L, X.W0_TEST)
        gap = l - T
        G = [L / 2 - l, L / 2, L / 2 + l]
        out = []
        for i in range(4):
            t = rq(rng, lo_t, hi_t, 1000) * (1 if rng.random() < 0.5 else -1)
            c, s = unit(t)
            w = abs(c) + abs(s)
            lam = w - (L - 4) * 2 * abs(s) * c
            sh = (lam - gap) / 2
            out.append({'cx': rng.choice(G) + rng.choice((-sh, sh)), 'cy': rng.choice(G) + rng.choice((-sh, sh)), 't': t})
        return out
    raise ValueError(fam)


def mutate(fam, rng, obst, L):
    new = [dict(o) for o in obst]
    r = rng.random()
    if fam in ('dom', 'perp') and r < 0.5:
        # rigid pair move (translation) or pair rotation (keeps edge adjacency exactly)
        p = rng.randint(0, 1)
        idx = [i for i, o in enumerate(new) if o.get('pair') == p]
        if rng.random() < 0.7:
            dx, dy = Fr(rng.randint(-12, 12), 400), Fr(rng.randint(-12, 12), 400)
            for i in idx:
                new[i]['cx'] += dx
                new[i]['cy'] += dy
        else:
            t = new[idx[0]]['t'] + Fr(rng.randint(-10, 10), 1000)
            c, s = unit(t)
            along = new[idx[0]]['along']
            dx, dy = (c, s) if along else (-s, c)
            mx = (new[idx[0]]['cx'] + new[idx[1]]['cx']) / 2
            my = (new[idx[0]]['cy'] + new[idx[1]]['cy']) / 2
            new[idx[0]].update(cx=mx - dx / 2, cy=my - dy / 2, t=t)
            new[idx[1]].update(cx=mx + dx / 2, cy=my + dy / 2, t=t)
        return new
    i = rng.randrange(4)
    k = rng.random()
    if k < 0.6:
        new[i]['cx'] += Fr(rng.randint(-12, 12), 400)
        new[i]['cy'] += Fr(rng.randint(-12, 12), 400)
    elif k < 0.9:
        new[i]['t'] += Fr(rng.randint(-10, 10), 1000)
    else:
        new[i]['cx'] = rq(rng, 1, L - 1, 400)
        new[i]['cy'] = rq(rng, 1, L - 1, 400)
    return new


def search(fam, Lname, L, seed):
    rng = random.Random('%s|%s|%d|20260924' % (fam, Lname, seed))
    best, bestv, n = None, None, 0
    tries = 0
    while best is None and tries < 400:
        tries += 1
        cfg = seed_config(fam, rng, L)
        n += 1
        v = evaluate(L, cfg)
        if v is not None:
            best, bestv = cfg, v
    if best is None:
        return None
    while n < EVALS:
        cand = mutate(fam, rng, best, L)
        n += 1
        v = evaluate(L, cand)
        if v is None:
            continue
        if (v[0], v[1]) <= (bestv[0], bestv[1]):
            best, bestv = cand, v
        if bestv[0] == 0:
            break
    return best, bestv, n


def dump(cfg, L):
    return [{'cx': str(o['cx']), 'cy': str(o['cy']), 't': str(o['t'])} for o in cfg]


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'evaders'), exist_ok=True)
    os.makedirs(os.path.join(HERE, 'families'), exist_ok=True)
    fams = sys.argv[1].split(',') if len(sys.argv) > 1 else ['dom', 'perp', 'hole', 'sliver']
    res = []
    t0 = time.time()
    for fam in fams:
        for Lname, L in LS:
            for sd in range(SEEDS):
                r = search(fam, Lname, L, sd)
                if r is None:
                    print('%s %s seed %d: no admissible seed' % (fam, Lname, sd))
                    continue
                cfg, v, n = r
                rec = {'family': fam, 'L': str(L), 'Lname': Lname, 'seed': sd, 'evals': n, 'excess': v[0],
                       'loss_area': str(v[1]), 'lossH': v[2], 'lossV': v[3],
                       'tilts_deg': [round(EV.tilt_deg(o['t']), 3) for o in cfg], 'obstacles': dump(cfg, L)}
                res.append(rec)
                tag = ''
                if v[0] == 0:
                    fn = os.path.join(HERE, 'evaders', 'fam_%s_%s_s%d.json' % (fam, Lname, sd))
                    with open(fn, 'w', encoding='utf-8', newline='\n') as f:
                        json.dump({'L': str(L), 'family': fam, 'provenance': 'tls_families.py seed %d' % sd,
                                   'obstacles': rec['obstacles']}, f, indent=1)
                        f.write('\n')
                    tag = ' EXACT EVADER -> ' + os.path.basename(fn)
                print('%-6s %-7s seed %d: evals %3d lossH %d lossV %d tilts %s (%.0fs)%s' % (
                    fam, Lname, sd, n, v[2], v[3], rec['tilts_deg'], time.time() - t0, tag))
                sys.stdout.flush()
    fn = os.path.join(HERE, 'families', 'families_result_%s.json' % '_'.join(fams))
    with open(fn, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
        f.write('\n')
    print('TLS FAMILIES DONE')
