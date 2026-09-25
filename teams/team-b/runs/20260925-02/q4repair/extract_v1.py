"""q4repair extract_v1: frozen P2-019 state -> exact fixed-obstacle instance at V.

Deterministic, stdlib only, exact Fractions for every geometric decision.
Never run with python -O (explicit raises are used anyway).

Steps
 1. Read BEST_P2.json and records/P2-019.json from the released pilot commit
    76525b12 via `git show` (read-only) and confirm they denote the same state.
 2. Rational representation.  Centres: the frozen decimal strings, read
    exactly (Fraction(str)); no change.  Frames: phi = theta mod pi/2 in
    [0, pi/2) (a unit square is invariant under quarter turns), computed in
    decimal at 60 digits; t = round_half_even(tan(phi/2) * 10^9) / 10^9;
    (cos, sin) = ((1-t^2)/(1+t^2), 2t/(1+t^2)) is exactly unit.
    |angle change| <= 2 |t - tan(phi/2)| (atan is 1-Lipschitz), recorded.
 3. V = 11689/2500, container [0, V]^2, centre convention (corners are
    centre + R(phi)(+-1/2, +-1/2)).  Discard every square not exactly
    contained (closed containment).
 4. Exact overlap graph (interiors intersect) on the kept squares by the
    separating-axis test over the 4 edge normals with STRICT interval overlap.
 5. Lexicographically first maximum independent subset: vertices ordered by
    their record index 0..16; among all independent sets of maximum
    cardinality choose the one whose ascending index tuple is
    lexicographically smallest.
 6. Write INSTANCE.json (solver input embedded under "q4_input").
"""
import hashlib, json, os, subprocess, sys
from decimal import Decimal, getcontext, ROUND_HALF_EVEN
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
PILOT_COMMIT = '76525b120834d6d7d3cbc2a3adeb1a0b07164866'
STAGEP = 'teams/team-b/runs/20260925-01/snredock/stages/stageP'
BEST_PATH = STAGEP + '/BEST_P2.json'
REC_PATH = STAGEP + '/records/P2-019.json'
V = F(11689, 2500)
T_DEN = 10 ** 9
getcontext().prec = 60


def git_bytes(commit, path):
    p = subprocess.run(['git', '-C', REPO, 'show', commit + ':' + path], capture_output=True)
    if p.returncode != 0:
        raise RuntimeError('git show failed for %s:%s' % (commit, path))
    return p.stdout


def sha(b):
    return hashlib.sha256(b).hexdigest()


def dec_pi():
    getcontext().prec += 2
    three = Decimal(3)
    lasts, t, s, n, na, d, da = 0, three, 3, 1, 0, 0, 24
    while s != lasts:
        lasts = s
        n, na = n + na, na + 8
        d, da = d + da, da + 32
        t = (t * n) / d
        s += t
    getcontext().prec -= 2
    return +s


def dec_sin(x):
    getcontext().prec += 2
    i, lasts, s, fact, num, sign = 1, 0, x, 1, x, 1
    while s != lasts:
        lasts = s
        i += 2
        fact *= i * (i - 1)
        num *= x * x
        sign *= -1
        s += num / fact * sign
    getcontext().prec -= 2
    return +s


def dec_cos(x):
    getcontext().prec += 2
    i, lasts, s, fact, num, sign = 0, 0, Decimal(1), 1, Decimal(1), 1
    while s != lasts:
        lasts = s
        i += 2
        fact *= i * (i - 1)
        num *= x * x
        sign *= -1
        s += num / fact * sign
    getcontext().prec -= 2
    return +s


def corners(sq):
    x, y, c, s = sq
    out = []
    for a in (F(-1, 2), F(1, 2)):
        for b in (F(-1, 2), F(1, 2)):
            out.append((x + c * a - s * b, y + s * a + c * b))
    return out


def contained(sq):
    return all(F(0) <= px <= V and F(0) <= py <= V for px, py in corners(sq))


def interiors_intersect(A, B):
    """SAT: interiors of two convex polygons are disjoint iff some edge normal
    of one of them gives projection intervals overlapping in at most a point."""
    ca, cb = corners(A), corners(B)
    for (c, s) in ((A[2], A[3]), (-A[3], A[2]), (B[2], B[3]), (-B[3], B[2])):
        pa = [c * px + s * py for px, py in ca]
        pb = [c * px + s * py for px, py in cb]
        if max(min(pa), min(pb)) >= min(max(pa), max(pb)):
            return False
    return True


def main():
    best_b = git_bytes(PILOT_COMMIT, BEST_PATH)
    rec_b = git_bytes(PILOT_COMMIT, REC_PATH)
    best = json.loads(best_b.decode('utf-8'))
    rec = json.loads(rec_b.decode('utf-8'))
    bb = best['best']
    same = {
        'best_id_is_P2_019': bb['id'] == 'P2-019',
        'best_record_path': bb['record'],
        'best_record_sha256_equals_record_bytes': bb['record_sha256'] == sha(rec_b),
        'record_job_id': rec['job']['id'],
        'key_energy_equals_record_best_E': bb['key'][1] == float(rec['best']['E']),
        'key_L_equals_job_L': bb['key'][2] == float(rec['job']['L']),
        'config_for_admission_equals_best_expanded': [[q['x'], q['y'], q['theta']] for q in rec['config_for_admission']['squares']] == rec['best']['expanded'],
    }
    if not (same['best_id_is_P2_019'] and same['best_record_sha256_equals_record_bytes'] and same['record_job_id'] == 'P2-019'
            and same['key_energy_equals_record_best_E'] and same['config_for_admission_equals_best_expanded']):
        raise RuntimeError('BEST_P2 and P2-019 do not denote the same state: %r' % same)
    frozen = rec['best']['expanded']
    if len(frozen) != 17:
        raise RuntimeError('expected 17 squares')
    half_pi = dec_pi() / 2
    sqs, changes = [], []
    for i, (xs, ys, ths) in enumerate(frozen):
        th = Decimal(ths)
        k = int((th / half_pi).to_integral_value(rounding='ROUND_FLOOR'))
        phi = th - k * half_pi
        if not (Decimal(0) <= phi < half_pi):
            raise RuntimeError('reduction failed')
        tan_half = dec_sin(phi / 2) / dec_cos(phi / 2)
        tq = (tan_half * T_DEN).quantize(Decimal(1), rounding=ROUND_HALF_EVEN)
        t = F(int(tq), T_DEN)
        c = (1 - t * t) / (1 + t * t)
        s = 2 * t / (1 + t * t)
        if c * c + s * s != 1 or c < 0 or s < 0:
            raise RuntimeError('frame not exactly unit / not reduced')
        dt = abs(Decimal(t.numerator) / Decimal(t.denominator) - tan_half)
        sq = (F(xs), F(ys), c, s)
        sqs.append(sq)
        changes.append({'index': i, 'x': xs, 'y': ys, 'theta_frozen': ths, 'quarter_turns_removed': k,
                        'phi_reduced_decimal': format(phi, '.25f'), 't': str(t), 'cos': str(c), 'sin': str(s),
                        'abs_t_minus_tan_half_phi': format(dt, '.3e'),
                        'angle_change_bound_rad': format(2 * dt, '.3e'),
                        'centre_change': '0 (frozen decimal string read exactly)'})
    kept = [i for i in range(17) if contained(sqs[i])]
    discarded = []
    for i in range(17):
        if i not in kept:
            cs = corners(sqs[i])
            discarded.append({'index': i, 'min_x': float(min(p[0] for p in cs)), 'max_x': float(max(p[0] for p in cs)),
                              'min_y': float(min(p[1] for p in cs)), 'max_y': float(max(p[1] for p in cs)),
                              'note': 'float values for display only; decision is exact'})
    edges = [(i, j) for a, i in enumerate(kept) for j in kept[a + 1:] if interiors_intersect(sqs[i], sqs[j])]
    adj = {i: set() for i in kept}
    for i, j in edges:
        adj[i].add(j)
        adj[j].add(i)
    best_set = [None]

    def rec_mis(pos, chosen, banned):
        # enumerate all independent sets, keep max size then lexicographically smallest
        if pos == len(kept):
            cand = tuple(chosen)
            b = best_set[0]
            if b is None or len(cand) > len(b) or (len(cand) == len(b) and cand < b):
                best_set[0] = cand
            return
        v = kept[pos]
        if v not in banned:
            rec_mis(pos + 1, chosen + [v], banned | adj[v])
        rec_mis(pos + 1, chosen, banned)
    rec_mis(0, [], frozenset())
    mis = list(best_set[0])
    alpha = len(mis)
    # count maximum independent sets (for the record)
    count = [0]

    def cnt(pos, size, banned):
        if pos == len(kept):
            if size == alpha:
                count[0] += 1
            return
        v = kept[pos]
        if v not in banned:
            cnt(pos + 1, size + 1, banned | adj[v])
        cnt(pos + 1, size, banned)
    cnt(0, 0, frozenset())
    for a, i in enumerate(mis):
        if not contained(sqs[i]):
            raise RuntimeError('containment')
        for j in mis[a + 1:]:
            if interiors_intersect(sqs[i], sqs[j]):
                raise RuntimeError('independence')
    obstacles = [{'x': str(sqs[i][0]), 'y': str(sqs[i][1]), 'cos': str(sqs[i][2]), 'sin': str(sqs[i][3]), 'side': '1'} for i in mis]
    inst = {
        'schema': 'q4repair_instance_v1',
        'task': 'B-20260925-012 rev 1',
        'source': {'commit': PILOT_COMMIT, 'best_p2': {'path': BEST_PATH, 'sha256': sha(best_b)},
                   'record': {'path': REC_PATH, 'sha256': sha(rec_b)}, 'same_state_checks': same,
                   'state_used': 'record.best.expanded (== config_for_admission.squares); centre (x, y), angle theta in rad, unit squares',
                   'engine_search_L': rec['job']['L'], 'engine_E': rec['best']['E']},
        'V': str(V), 'container': '[0, V]^2, closed',
        'rationalization_rule': 'centres = frozen decimal strings exactly; phi = theta mod pi/2 in [0, pi/2) (decimal, prec 60); t = round_half_even(tan(phi/2)*10^9)/10^9; (cos, sin) = ((1-t^2)/(1+t^2), 2t/(1+t^2))',
        'float_to_rational_changes': changes,
        'max_angle_change_bound_rad': format(max(Decimal(c['angle_change_bound_rad']) for c in changes), '.3e'),
        'distinct_t': sorted(set(c['t'] for c in changes), key=F),
        'containment': {'kept': kept, 'discarded': discarded},
        'overlap_graph': {'vertices': kept, 'edges': [list(e) for e in edges],
                          'test': 'interiors intersect iff all 4 edge-normal projections overlap with positive length (exact)'},
        'mis': {'order': 'record index ascending (0..16)', 'tie_rule': 'among all maximum-cardinality independent sets, the lexicographically smallest ascending index tuple',
                'alpha': alpha, 'number_of_maximum_independent_sets': count[0], 'chosen_indices': mis,
                'removed_by_mis': [i for i in kept if i not in mis]},
        'q4_input': {'L': str(V), 'moving_side': '1', 'obstacles': obstacles},
        'q4_obstacle_to_record_index': mis,
    }
    out = os.path.join(HERE, 'INSTANCE.json')
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(inst, indent=1) + '\n')
    with open(os.path.join(HERE, 'q4_input.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(inst['q4_input'], indent=1) + '\n')
    print(json.dumps({'kept': kept, 'discarded': [d['index'] for d in discarded], 'edges': edges, 'alpha': alpha,
                      'n_mis': count[0], 'mis': mis, 'distinct_t': inst['distinct_t'],
                      'max_angle_change': inst['max_angle_change_bound_rad']}))


if __name__ == '__main__':
    main()
