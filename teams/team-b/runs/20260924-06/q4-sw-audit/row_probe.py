"""q4-sw-audit: row-level differential probe of solver.make_rows (items 1 and 3).

Software test of the master's code (imports solver.py from the byte copy in run/).
For random rational instances (1-3 obstacles, arbitrary rational unit frames in all
four quadrants, unequal sides, moving side != 1, optional possibly degenerate centre
boxes) it compares, at exact rational (q, centre):
  solver rows of the sector containing q  ->  walls/box AND, per-obstacle OR of 8 rows
with the auditor's own vertex-projection SAT (own_exact.py).  Samples include sector
endpoints evaluated with the rows of BOTH adjacent sectors, and exact contact
placements (touching along each of the 8 directed axes, i.e. slack exactly 0).
Sector breakpoints are recomputed independently (roots of n.u(theta)=0) and compared
with the solver's quarter-turn formula (transcribed from solver.py, lines 61-67).
A power check evaluates rows from a WRONG sector and must see disagreements.
Deterministic (random.Random seed); randomness only chooses instances.

Replay: python row_probe.py   (writes ROW_PROBE.json; prints ROW PROBE PASS)
"""
from fractions import Fraction as F
import json, pathlib, random, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'run'))
import solver                                     # master code under audit (byte copy)
from own_exact import (E, full_check, frame_from_q, parse_obstacle, compatible, contained, in_box,
                       vertices, dot, J, pev, need, AuditError)

rng = random.Random(20260924)


def rq(lo, hi, den=60):
    """random rational in [lo, hi]"""
    return lo + (hi - lo) * F(rng.randint(0, den), den)


def rand_frame():
    t = F(rng.randint(0, 24), rng.choice([7, 11, 12, 13, 24]))
    if t > 1:
        t = 1 / t
    c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
    for _ in range(rng.randint(0, 3)):
        c, s = -s, c
    return c, s


def own_breaks(frames):
    """q in [0,1] with n.u(theta(q)) = 0 for an obstacle axis n: n_x(1-q^2)+2 n_y q = 0."""
    out = {F(0), F(1)}
    for (c, s) in frames:
        for n in ((c, s), (-s, c)):
            if n[0] == 0:
                out.add(F(0))
                continue
            for r in ((n[1] + 1) / n[0], (n[1] - 1) / n[0]):
                if 0 <= r <= 1:
                    out.add(r)
    return sorted(out)


def solver_breaks(frames):
    """TRANSCRIBED from solver.py solve(): quarter-turn reduction, split s/(1+c)."""
    b = {F(0), F(1)}
    for c, s in frames:
        for _ in range(4):
            if c >= 0 and s >= 0:
                break
            c, s = -s, c
        need(c >= 0 and s >= 0, 'reduction')
        b.add(s / (1 + c))
    return sorted(b)


CONTACT = {'obstacle_decided_by_zero_slack_only': 0}


def solver_decides(rows, m, q, x, y, count_contacts=True):
    groups = {-1: []}
    per = [[] for _ in range(m)]
    for (nx, ny, rhs, g, tag) in rows:
        v = pev(rhs, q) - pev(nx, q) * x - pev(ny, q) * y     # own evaluation of solver rows
        (groups[-1] if g < 0 else per[g]).append(v)
    for p in per:
        if count_contacts and any(v == 0 for v in p) and not any(v > 0 for v in p):
            CONTACT['obstacle_decided_by_zero_slack_only'] += 1
    return all(v >= 0 for v in groups[-1]), [any(v >= 0 for v in p) for p in per]


def contact_centres(obs, a, q, count):
    """Centres at which the moving square touches obstacle j exactly along a directed axis."""
    u = frame_from_q(q)
    u = (u[0].a, u[1].a)                       # rational q -> rational frame
    out = []
    for _ in range(count):
        j = rng.randrange(len(obs))
        b, uo, k = obs[j]
        axes = [uo, J(uo), (-uo[0], -uo[1]), (uo[1], -uo[0]), u, J(u), (-u[0], -u[1]), (u[1], -u[0])]
        n = axes[rng.randrange(8)]
        hb = max(dot(n, (v[0] - b[0], v[1] - b[1])) for v in vertices(b, uo, k))
        hm = max(dot(n, (v[0], v[1])) for v in vertices((F(0), F(0)), u, a))
        tau = rq(-1, 1, 8)
        # moving centre on the -n side, touching: n.x + hm = n.b - hb
        shift = -(hb + hm)
        x = (b[0] + shift * n[0] + tau * (-n[1]), b[1] + shift * n[1] + tau * n[0])
        out.append(x)
        eps = F(1, 997)
        out.append((x[0] + eps * n[0], x[1] + eps * n[1]))     # pushed slightly inward
    return out


def main():
    stats = {'instances': 0, 'breakpoint_sets_equal': 0, 'samples': 0, 'endpoint_samples': 0,
             'contact_samples': 0, 'disagreements': 0, 'admissible_true': 0, 'admissible_false': 0,
             'per_obstacle_checks': 0, 'wrong_sector_disagreements': 0, 'wrong_sector_samples': 0}
    fails = []
    for it in range(120):
        m = rng.randint(1, 3)
        L = F(rng.choice([3, 4, 5]))
        a = F(rng.choice([1, 1, F(1, 2), F(3, 4), F(5, 4), F(3, 2)]))
        obj = []
        for _ in range(m):
            c, s = rand_frame()
            obj.append({'x': str(rq(0, L)), 'y': str(rq(0, L)), 'cos': str(c), 'sin': str(s),
                        'side': str(F(rng.choice([1, 1, F(1, 2), F(2, 3), F(3, 2), 2])))})
        box = None
        r = rng.random()
        if r < 0.3:
            x0 = rq(0, L); y0 = rq(0, L)
            box = [str(x0), str(x0 + (0 if r < 0.1 else rq(0, 1))), str(y0), str(y0 + (0 if r < 0.15 else rq(0, 1)))]
        inst = {'L': str(L), 'moving_side': str(a), 'obstacles': obj}
        if box:
            inst['centre_box'] = box
        sobs = [solver.parse_square(o) for o in obj]
        own = [parse_obstacle(o) for o in obj]
        frames = [o[1] for o in own]
        ob, sb = own_breaks(frames), solver_breaks(frames)
        need(ob == sb, 'breakpoints differ: %s vs %s' % (ob, sb))
        stats['breakpoint_sets_equal'] += 1
        stats['instances'] += 1
        sectors = list(zip(ob, ob[1:]))
        rows_by = [solver.make_rows(sobs, L, a, (lo + hi) / 2, box) for lo, hi in sectors]
        for si, (lo, hi) in enumerate(sectors):
            qs = [lo, hi, (lo + hi) / 2] + [rq(lo, hi, 97) for _ in range(2)]
            for q in qs:
                cands = [(rq(0, L), rq(0, L)) for _ in range(6)] + contact_centres(own, a, q, 6)
                if box:
                    x0, x1, y0, y1 = map(F, box)
                    cands += [(rq(x0, x1), rq(y0, y1)) for _ in range(3)] + [(x0, y0), (x1, y1)]
                rowsets = [si]
                if q == lo and si > 0:
                    rowsets.append(si - 1)
                if q == hi and si + 1 < len(sectors):
                    rowsets.append(si + 1)
                for (x, y) in cands:
                    u = frame_from_q(q)
                    mv = ((E(x), E(y)), u, a)
                    own_obs = [compatible(mv, o) for o in own]
                    own_hard = contained(mv, L) and in_box((E(x), E(y)), box)
                    for rs in rowsets:
                        hard, per = solver_decides(rows_by[rs], m, q, x, y)
                        stats['samples'] += 1
                        stats['endpoint_samples'] += (q in (lo, hi))
                        stats['per_obstacle_checks'] += m
                        if hard != own_hard or per != own_obs:
                            stats['disagreements'] += 1
                            fails.append({'inst': inst, 'q': str(q), 'x': str(x), 'y': str(y), 'rows_sector': rs,
                                          'solver': [hard, per], 'own': [own_hard, own_obs]})
                        ok = own_hard and all(own_obs)
                        stats['admissible_true' if ok else 'admissible_false'] += 1
                    # power check: rows of a sector that does NOT contain q
                    for rs in range(len(sectors)):
                        slo, shi = sectors[rs]
                        if slo <= q <= shi:
                            continue
                        hard, per = solver_decides(rows_by[rs], m, q, x, y, False)
                        stats['wrong_sector_samples'] += 1
                        if hard != own_hard or per != own_obs:
                            stats['wrong_sector_disagreements'] += 1
        stats['contact_samples'] += 0
    stats['contact_samples'] = 'included: 12 per (instance, q) (6 exact contacts + 6 pushed inward)'
    stats.update(CONTACT)
    out = {'stats': stats, 'first_failures': fails[:5]}
    with open(HERE / 'ROW_PROBE.json', 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps(out, indent=2) + '\n')
    print(json.dumps(stats, indent=1))
    need(stats['disagreements'] == 0, 'row disagreements found')
    need(stats['wrong_sector_disagreements'] > 0, 'power check failed: wrong sector never detected')
    print('ROW PROBE PASS')


if __name__ == '__main__':
    main()
