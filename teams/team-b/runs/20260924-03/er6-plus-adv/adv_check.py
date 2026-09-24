"""adv_check.py -- non-author exact audit checker for ER6PLUS (TEAM-B-R03-ER6PLUS).

Team B worker er6-plus-adv.  Uses only adv_geom.py (written in this audit) and
the Python standard library.  Producer / master JSON files are read as DATA for
equality comparison only; no producer, master or er6-audit code is imported.

Usage (from this directory, Python 3.12, never with -O):
  python adv_check.py main       # data, lemmas, all 13 cases by methods C and S, witnesses, E1V control
  python adv_check.py compare    # exact equality with producer out_main.json and master ER6 json
  python adv_check.py lemma      # Lemma 2/5 random exact tests + sensitivity, E1 60-digit tilt count
  python adv_check.py probe      # grid/random SAT probe + gap-height SAT probe (projection not too small)
  python adv_check.py mutations  # rho, drop-one, strip/obstacle conventions, phase scans
  python adv_check.py all
"""
import sys
import os
import json
import hashlib
import itertools
import random
import time
from fractions import Fraction as Q

import adv_geom as G
from adv_geom import need, AuditError

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
E1V_PATH = os.path.join(ROOT, 'research', 'master', 'new-routes-20260924', 'inputs', 'e1v.json')
E1V_SHA = '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70'
E1_PATH = os.path.join(ROOT, 'archive', 'legacy_workspace', 'candidate_data.json')
PROD_MAIN = os.path.join(HERE, '..', 'er6-plus', 'out_main.json')
MASTER_ER6 = os.path.join(ROOT, 'research', 'master', 'new-routes-20260924', 'robust_erosion_result.json')

S = (0, 3, 4, 5, 7, 8, 13)
# Transcribed by the auditor from ER6PLUS.tex (Table 1, Table 2) / claim.json.
CASES = [
    ('A', (3, 5, 7, 8, 13), 'V', Q(1, 4), [4, 1, 2, 3]),
    ('A', (3, 4, 5, 7, 13), 'V', Q(1, 4), [4, 1, 2, 3]),
    ('A', (3, 4, 5, 7, 8), 'V', Q(1, 4), [4, 1, 2, 3]),
    ('A', (0, 3, 5, 7, 13), 'V', Q(1, 4), [4, 1, 2, 3]),
    ('A', (0, 3, 4, 5, 7), 'V', Q(1, 4), [4, 1, 2, 3]),
    ('A', (0, 3, 4, 7, 8), 'V', Q(1, 4), [4, 1, 2, 3]),
    ('A', (0, 3, 4, 7, 13), 'V', Q(0), [4, 1, 1, 1, 3]),
    ('B', (0, 3, 4), 'V', Q(144, 325), [4, 2, 1, 3]),
    ('B', (0, 3, 5, 13), 'V', Q(144, 325), [4, 2, 1, 3]),
    ('B', (0, 4, 8, 13), 'V', Q(144, 325), [4, 2, 1, 3]),
    ('B', (0, 5, 8, 13), 'V', Q(144, 325), [4, 2, 1, 3]),
    ('B', (3, 4, 5, 7), 'V', Q(16, 65), [4, 1, 2, 3]),
    ('B', (5, 7, 8, 13), 'H', Q(16, 65), [4, 2, 1, 3]),
]
ER6 = [(0, Q(1, 4)), (4, Q(1, 4)), (5, Q(0)), (8, Q(0)), (13, Q(1, 4))]
TEX_FRAME = (Q(320868544865, 501219115393), Q(385050618168, 501219115393))
TEX_FRAME7 = (Q(376373021103, 468959811665), Q(279761780704, 468959811665))
TEX_CENTRES = {
    0: (Q(323953503, 100000000), Q(338809409, 100000000)),
    3: (Q(20605337, 12500000), Q(105527819, 50000000)),
    4: (Q(155200601, 50000000), Q(209517403, 100000000)),
    5: (Q(99284683, 25000000), Q(270424259, 100000000)),
    7: (Q(143047777, 100000000), Q(337254429, 100000000)),
    8: (Q(29837341, 12500000), Q(279681897, 100000000)),
    13: (Q(58752181, 25000000), Q(13904737, 10000000)),
}


def fs(x):
    if isinstance(x, Q):
        return str(x)
    if isinstance(x, (list, tuple)):
        return [fs(v) for v in x]
    if isinstance(x, dict):
        return {str(k): fs(v) for k, v in x.items()}
    return x


def dump(name, obj):
    with open(os.path.join(HERE, name), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(fs(obj), fh, indent=1)
        fh.write('\n')


def log(*a):
    print(*a, flush=True)


# ------------------------------------------------------------------ data
def load_e1v():
    with open(E1V_PATH, 'rb') as fh:
        raw = fh.read()
    need(hashlib.sha256(raw).hexdigest() == E1V_SHA, 'e1v sha256 mismatch')
    d = json.loads(raw.decode('utf-8'))
    need(Q(d['L']) == G.V, 'e1v L != V')
    sq = []
    for e in d['squares']:
        z = (Q(e['x']), Q(e['y']))
        c, t = Q(e['cos']), Q(e['sin'])
        need(c * c + t * t == 1, 'e1v frame not unit')
        sq.append((z, c, t))
    need(len(sq) == 17, 'e1v not 17 squares')
    tilted = tuple(i for i, (_, c, t) in enumerate(sq) if min(abs(c), abs(t)) != 0)
    need(tilted == S, 'tilted set != S: %s' % (tilted,))
    for i in S:
        need(sq[i][0] == TEX_CENTRES[i], 'centre %d differs from tex' % i)
        need((sq[i][1], sq[i][2]) == (TEX_FRAME7 if i == 7 else TEX_FRAME), 'frame %d differs' % i)
    return sq


def e1v_admissible(sq):
    polys = [G.sq_corners(z, c, t, 1) for z, c, t in sq]
    for P in polys:
        for v in P:
            need(0 <= v[0] <= G.V and 0 <= v[1] <= G.V, 'e1v square outside [0,V]^2')
    n = 0
    for i, j in itertools.combinations(range(17), 2):
        need(not G.interiors_meet(polys[i], polys[j]), 'e1v overlap %d %d' % (i, j))
        n += 1
    return n


# ------------------------------------------------------------------ lemmas
SQRT2_UP = Q(99, 70)   # (99/70)^2 = 9801/4900 > 2


def lemma_bounds(sq, rho):
    a = 1 - 8 * rho
    need((SQRT2_UP) ** 2 > 2, 'sqrt2 upper bound')
    res = {}
    for i in S:
        z, c, t = sq[i]
        K = G.sq_corners(z, c, t, a)
        normals = [(c, t), (-c, -t), (-t, c), (t, -c)]
        worst2 = worst_s = None
        for p in K:
            d = (p[0] - z[0], p[1] - z[1])
            l1 = abs(d[0]) + abs(d[1])
            for n0 in normals:
                base = n0[0] * d[0] + n0[1] * d[1] + rho * l1
                v2 = base + 2 * rho          # ||n||_1 <= 2 (master / producer)
                vs = base + SQRT2_UP * rho   # ||n||_1 <= sqrt 2
                worst2 = v2 if worst2 is None else max(worst2, v2)
                worst_s = vs if worst_s is None else max(worst_s, vs)
        need(worst2 < Q(1, 2), 'inner-obstacle bound fails for %d' % i)
        m = min(c, t)
        need(c - rho > 0 and t - rho > 0, 'sign of frame not fixed for %d' % i)
        need(m - rho > Q(1, 64), 'tilt separation fails for %d' % i)
        res[i] = {'worst_bound_norm1_le_2': worst2, 'worst_bound_norm1_le_sqrt2': worst_s,
                  'margin_to_half': Q(1, 2) - worst2, 'min_ct_minus_rho': m - rho}
    seps = {}
    for i, j in itertools.combinations(S, 2):
        dd = max(abs(sq[i][0][0] - sq[j][0][0]), abs(sq[i][0][1] - sq[j][0][1]))
        need(dd > 2 * rho, 'neighbourhoods %d %d may meet' % (i, j))
        seps[(i, j)] = dd
    return res, min(seps.values()), min(seps, key=seps.get)


def check_octagon_formula(sq, labels, a, b):
    """The hull of the 16 vertex sums (our octagon) has 8 vertices and support
    values equal to the producer's Lemma 5 formula along all 8 normals."""
    for i in labels:
        z, c, t = sq[i]
        P = G.octagon(z, c, t, a, b)
        need(len(P) == 8, 'octagon of %d has %d vertices' % (i, len(P)))
        s = abs(c) + abs(t)
        for n, H in (((1, 0), a * s / 2 + b / 2), ((0, 1), a * s / 2 + b / 2),
                     ((c, t), a / 2 + b * s / 2), ((-t, c), a / 2 + b * s / 2)):
            for sg in (1, -1):
                nn = (sg * n[0], sg * n[1])
                need(G.support(P, nn) - (nn[0] * z[0] + nn[1] * z[1]) == H,
                     'support formula mismatch for %d' % i)
        # every edge of P has a normal parallel to one of e_x, e_y, u, u_perp
        for f in G.edge_forms(P):
            A, B = f[0], f[1]
            need(A * 0 - B * 1 == 0 or A * 1 - B * 0 == 0 or A * t - B * c == 0 or A * c + B * t == 0,
                 'octagon edge normal not in the 4 directions for %d' % i)


# ------------------------------------------------------------------ one case
def work_data(sq, direction):
    """Data in the working frame.  'V': as is.  'H': transposed (x,y)->(y,x)
    (used ONLY by method S; method C handles 'H' directly with horizontal strips)."""
    if direction == 'V':
        return sq
    return [((z[1], z[0]), t, c) for z, c, t in sq]


def run_case(sq, labels, direction, alpha, rho=G.RHO, b=G.BCORE, L=G.V, methods=('C', 'S'),
             grow=Q(0), shrink=Q(0)):
    """Exact strip-capacity bound for cores avoiding the open octagons of `labels`.
    grow>0: obstacle side a+grow (mutation); shrink>0: closed strip shrunk by shrink on
    both sides (lower-bounds the open-strip convention; mutation only)."""
    a = 1 - 8 * rho + grow
    lo, hi = b / 2, L - b / 2
    octs = [G.octagon(sq[i][0], sq[i][1], sq[i][2], a, b) for i in labels]
    sqt = work_data(sq, 'H')
    octs_t = [G.octagon(sqt[i][0], sqt[i][1], sqt[i][2], a, b) for i in labels]
    if direction == 'H':
        # consistency of the reflection used by the producer: transposed octagons
        for P, Pt in zip(octs, octs_t):
            need(sorted(G.transpose_poly(P)) == sorted(Pt), 'reflected octagon != octagon of reflected square')
    recs = []
    total = 0
    for x0, x1 in G.strips(alpha, b, lo, hi):
        sl, sr = max(x0, lo) + shrink, min(x1, hi) - shrink
        res = {}
        if 'C' in methods:
            if direction == 'V':
                Yc, _ = G.project_C((sl, sr, lo, hi), octs, 1)
            else:
                Yc, _ = G.project_C((lo, hi, sl, sr), octs, 0)
            res['C'] = Yc
        if 'S' in methods:
            if direction == 'V':
                Ys = G.project_S(sl, sr, lo, hi, octs)
            else:
                Ys = G.project_S(sl, sr, lo, hi, octs_t)
            res['S'] = Ys
        vals = list(res.values())
        for Y in vals[1:]:
            need(Y == vals[0], 'methods disagree on strip [%s,%s)' % (x0, x1))
        Y = vals[0]
        pts = G.greedy_pts(Y, b)
        G.certify_greedy(Y, b, pts)
        recs.append({'strip': (x0, x1), 'clip': (sl, sr), 'Y': Y, 'greedy': pts})
        total += len(pts)
    return total, recs, octs, octs_t


def realise(recs, sq, labels, direction, octs, octs_t, a, b, L):
    """Every greedy value is attained by an explicit admissible core centre, checked
    by SAT against the actual inner squares K_i (not the octagons) and the container."""
    Ks = [G.sq_corners(sq[i][0], sq[i][1], sq[i][2], a) for i in labels]
    n = 0
    for r in recs:
        sl, sr = r['clip']
        for v in r['greedy']:
            if direction == 'V':
                x = G.first_free_x(v, sl, sr, octs)
                need(x is not None, 'no free point at greedy height')
                w = (x, v)
            else:
                yv = G.first_free_x(v, sl, sr, octs_t)   # transposed frame: returns the strip coordinate
                need(yv is not None, 'no free point at greedy abscissa')
                w = (v, yv)
            core = G.axis_sq(w, b)
            for p in core:
                need(0 <= p[0] <= L and 0 <= p[1] <= L, 'realised core outside container')
            for K in Ks:
                need(not G.interiors_meet(core, K), 'realised core meets an inner obstacle')
            n += 1
    return n


def e1v_control(recs, sq, labels, direction, a, b):
    Ks = [G.sq_corners(sq[i][0], sq[i][1], sq[i][2], a) for i in labels]
    cnt = 0
    for i in range(17):
        if i in S:
            continue
        w = sq[i][0]
        core = G.axis_sq(w, b)
        for K in Ks:
            need(not G.interiors_meet(core, K), 'E1V core %d meets K' % i)
        s, v = (w[0], w[1]) if direction == 'V' else (w[1], w[0])
        rr = [r for r in recs if r['strip'][0] <= s < r['strip'][1]]
        need(len(rr) == 1, 'E1V centre %d not in exactly one strip' % i)
        need(any(lo <= v <= hi for lo, hi in rr[0]['Y']), 'E1V centre %d outside projection' % i)
        cnt += 1
    return cnt


# ------------------------------------------------------------------ commands
def cmd_main():
    t0 = time.time()
    sq = load_e1v()
    npairs = e1v_admissible(sq)
    lem, minsep, argsep = lemma_bounds(sq, G.RHO)
    a, b = 1 - 8 * G.RHO, G.BCORE
    need(a == Q(15, 16), 'a')
    need(b * (1 + Q(1, 64)) <= 1, 'core lemma constant')
    check_octagon_formula(sq, S, a, b)
    out = {'e1v_sha256': E1V_SHA, 'e1v_pairs': npairs, 'lemma': lem, 'min_ref_centre_sep': minsep,
           'min_sep_pair': list(argsep), 'cases': []}
    for thm, labels, direction, alpha, caps in CASES:
        total, recs, octs, octs_t = run_case(sq, labels, direction, alpha)
        got = [len(r['greedy']) for r in recs]
        need(total == 10, 'case %s %s: bound %d != 10' % (thm, labels, total))
        need(got == caps, 'case %s %s: capacities %s != claimed %s' % (thm, labels, got, caps))
        nre = realise(recs, sq, labels, direction, octs, octs_t, a, b, G.V)
        ne = e1v_control(recs, sq, labels, direction, a, b)
        out['cases'].append({'thm': thm, 'labels': list(labels), 'dir': direction, 'alpha': alpha,
                             'bound': total, 'caps': got, 'realised': nre, 'e1v_in': ne,
                             'strips': [{'strip': r['strip'], 'clip': r['clip'], 'Y': r['Y'],
                                         'greedy': r['greedy']} for r in recs]})
        log('case', thm, labels, direction, alpha, 'bound', total, got, 'C==S, realised', nre, 'E1V', ne)
    # ER6 five cases (regression inputs for 'compare')
    out['er6'] = []
    for r, al in ER6:
        labels = tuple(i for i in S if i != r)
        total, recs, _, _ = run_case(sq, labels, 'V', al)
        need(total == 10, 'ER6 omitted %d bound %d' % (r, total))
        out['er6'].append({'omitted': r, 'alpha': al, 'bound': total,
                           'strips': [{'strip': x['strip'], 'Y': x['Y'], 'greedy': x['greedy']} for x in recs]})
    # set-theoretic claims
    A_sets = [set(c[1]) for c in CASES if c[0] == 'A']
    B_sets = [set(c[1]) for c in CASES if c[0] == 'B']
    for T in A_sets:
        need(any(Bs <= T for Bs in B_sets), 'Theorem A set not implied by B')
        need(len(T) == 5 and 3 in T and 7 in T, 'A set malformed')
    for r, _ in ER6:
        need(sum(1 for T in A_sets if r not in T) >= 2, 'ER6 label %d not covered twice by A' % r)
        need(any(r not in Bs for Bs in B_sets), 'ER6 label %d not covered by B' % r)
    up = set()
    for k in range(2, 6):
        for T in itertools.combinations(S, k):
            if any(Bs <= set(T) for Bs in B_sets):
                up.add(T)
    out['upclosure_size_2to5'] = len(up)
    out['upclosure_five_sets'] = sorted(T for T in up if len(T) == 5)
    out['seconds'] = round(time.time() - t0, 1)
    dump('adv_out_main.json', out)
    log('MAIN PASS: 13 cases bound 10 with claimed capacities; methods C==S; greedy certified;'
        ' all greedy values realised; E1V 10 centres inside; ER6 5 cases = 10; up-closure size', len(up),
        '(%.1fs)' % (time.time() - t0))
    return out


def cmd_compare():
    with open(os.path.join(HERE, 'adv_out_main.json'), encoding='utf-8') as fh:
        mine = json.load(fh)
    with open(PROD_MAIN, encoding='utf-8') as fh:
        prod = json.load(fh)
    with open(MASTER_ER6, encoding='utf-8') as fh:
        mast = json.load(fh)
    need(len(prod['cases']) == 13, 'producer case count')
    neq = 0
    for m, p in zip(mine['cases'], prod['cases']):
        need(m['labels'] == p['obstacles'] and m['dir'] == p['direction'] and m['alpha'] == p['phase'],
             'case identity mismatch %s' % m['labels'])
        need(len(m['strips']) == len(p['strips']), 'strip count mismatch')
        for ms, ps in zip(m['strips'], p['strips']):
            need(ms['strip'] == ps['strip'] and ms['clip'] == ps['clip'], 'strip mismatch')
            need(ms['Y'] == ps['projection'], 'projection mismatch %s' % m['labels'])
            need(ms['greedy'] == ps['greedy_points'], 'greedy mismatch %s' % m['labels'])
            neq += 1
    nm = 0
    for m in mine['er6']:
        mc = [c for c in mast['cases'] if c['omitted_index'] == m['omitted']]
        need(len(mc) == 1 and mc[0]['phase'] == m['alpha'] and mc[0]['capacity'] == m['bound'], 'master ER6 id')
        for ms, ps in zip(m['strips'], mc[0]['strips']):
            need(ms['strip'] == ps['strip'] and ms['Y'] == ps['projection'] and ms['greedy'] == ps['greedy_points'],
                 'master ER6 strip mismatch r=%d' % m['omitted'])
            nm += 1
    log('COMPARE PASS: %d producer strips and %d master ER6 strips exactly equal (projections and greedy points)'
        % (neq, nm))


def rand_unit_near(rng, c0, t0, rho, tries=1000):
    """Random exact rational unit vector (c,t) with |c-c0|,|t-t0| <= rho (via t=2m/(1+m^2))."""
    # m = tan(theta/2) of the reference: m0 = t0/(1+c0)
    m0 = t0 / (1 + c0)
    for _ in range(tries):
        m = m0 + Q(rng.randint(-10 ** 6, 10 ** 6), 10 ** 6) * rho
        c = (1 - m * m) / (1 + m * m)
        t = 2 * m / (1 + m * m)
        if abs(c - c0) <= rho and abs(t - t0) <= rho:
            return c, t
    raise AuditError('no unit vector found')


def cmd_lemma():
    t0 = time.time()
    rng = random.Random(20260924)
    sq = load_e1v()
    a, b = 1 - 8 * G.RHO, G.BCORE
    res = {'inclusion_samples': 0, 'inclusion_fail': 0, 'sensitivity': {}}
    # Lemma 2 (inner obstacle): K_i (side a) inside random members of N_i.
    fails_big = {Q(97, 100): 0, Q(1): 0}
    for i in S:
        z0, c0, t0_ = sq[i]
        for k in range(300):
            c, t = rand_unit_near(rng, c0, t0_, G.RHO)
            if k < 4:
                dz = ((-1) ** k * G.RHO, (-1) ** (k // 2) * G.RHO)   # centre-box corners
            else:
                dz = (Q(rng.randint(-1000, 1000), 1000) * G.RHO, Q(rng.randint(-1000, 1000), 1000) * G.RHO)
            z = (z0[0] + dz[0], z0[1] + dz[1])
            Qsq = G.sq_corners(z, c, t, 1)
            forms = G.edge_forms(Qsq)
            for side, key in ((a, None), (Q(97, 100), Q(97, 100)), (Q(1), Q(1))):
                ok = all(G.gval(f, p) >= 0 for p in G.sq_corners(z0, c0, t0_, side) for f in forms)
                if key is None:
                    res['inclusion_samples'] += 1
                    if not ok:
                        res['inclusion_fail'] += 1
                elif not ok:
                    fails_big[key] += 1
    need(res['inclusion_fail'] == 0, 'Lemma 2 random test failed')
    need(fails_big[Q(1)] > 0, 'sensitivity: side 1 never fails (test cannot detect)')
    res['sensitivity'] = {'side_97_100_failures': fails_big[Q(97, 100)], 'side_1_failures': fails_big[Q(1)]}
    # Lemma 5: int K meets int(w+B_b) iff w in open octagon; random w and boundary points.
    nt = 0
    for i in S:
        z, c, t = sq[i]
        K = G.sq_corners(z, c, t, a)
        P = G.octagon(z, c, t, a, b)
        forms = G.edge_forms(P)
        pts = list(P)
        for k in range(8):
            p, q = P[k], P[(k + 1) % 8]
            for s in (Q(1, 3), Q(1, 2), Q(7, 9)):
                pts.append((p[0] + s * (q[0] - p[0]), p[1] + s * (q[1] - p[1])))
        for _ in range(400):
            pts.append((z[0] + Q(rng.randint(-1500, 1500), 1000), z[1] + Q(rng.randint(-1500, 1500), 1000)))
        for w in pts:
            meet = G.interiors_meet(K, G.axis_sq(w, b))
            need(meet == G.in_open_poly(forms, w), 'Lemma 5 test fails for %d at %s' % (i, w))
            nt += 1
    res['lemma5_points'] = nt
    # Lemma 3 (core): exact random near-axis frames, tilt <= 1/64 (rational tan-half param).
    ncore = 0
    for _ in range(2000):
        m = Q(rng.randint(-10 ** 6, 10 ** 6), 10 ** 6) * Q(1, 128)   # |m|<=1/128 -> |theta|<=2 atan(1/128) < 1/64
        c = (1 - m * m) / (1 + m * m)
        t = 2 * m / (1 + m * m)
        forms = G.edge_forms(G.sq_corners((Q(0), Q(0)), c, t, 1))
        need(all(G.gval(f, p) >= 0 for p in G.axis_sq((Q(0), Q(0)), b) for f in forms), 'core lemma sample fails')
        ncore += 1
    res['core_samples'] = ncore
    # E1 (60-digit) and E1V near-axis counts.
    with open(E1_PATH, encoding='utf-8') as fh:
        e1 = json.load(fh)
    mins = sorted(min(abs(Q(s['cos'])), abs(Q(s['sin']))) for s in e1['squares'])
    need(len(mins) == 17, 'E1 not 17')
    n_near = sum(1 for m in mins if m <= Q(1, 64))
    n_far = sum(1 for m in mins if m > Q(1, 2))
    need(n_near == 10 and n_far == 7, 'E1 tilt split not 10/7: %d/%d' % (n_near, n_far))
    need(Q(e1['L']) < G.V, 'E1 side not below V')
    mins_v = sorted(min(abs(c), abs(t)) for _, c, t in sq)
    need(sum(1 for m in mins_v if m <= Q(1, 64)) == 10, 'E1V near-axis count != 10')
    res['E1_near_axis'] = n_near
    res['E1_min_far'] = mins[10]
    res['E1_max_near'] = mins[9]
    res['seconds'] = round(time.time() - t0, 1)
    dump('adv_out_lemma.json', res)
    log('LEMMA PASS: Lemma 2 %d samples 0 failures (side 1 fails %d, 97/100 fails %d); Lemma 5 %d points; '
        'core %d; E1 near-axis 10 / far 7; E1V 10' % (res['inclusion_samples'], fails_big[Q(1)],
                                                     fails_big[Q(97, 100)], nt, ncore))


def cmd_probe():
    """Soundness direction: no admissible core centre has its height outside the computed
    projection.  (a) grid + random rational centres; (b) at the midpoint and near both ends
    of every gap of every projection, the complete candidate set of least free points
    ({left edge} U {right ends of open slices}) is tested by SAT against the actual K_i."""
    t0 = time.time()
    rng = random.Random(4242)
    sq = load_e1v()
    a, b = 1 - 8 * G.RHO, G.BCORE
    lo, hi = b / 2, G.V - b / 2
    with open(os.path.join(HERE, 'adv_out_main.json'), encoding='utf-8') as fh:
        mine = json.load(fh)
    tot_free = tot_pts = gap_tests = 0
    for case in mine['cases']:
        labels, direction, alpha = tuple(case['labels']), case['dir'], Q(case['alpha'])
        Ks = [G.sq_corners(sq[i][0], sq[i][1], sq[i][2], a) for i in labels]
        recs = [{'strip': (Q(s['strip'][0]), Q(s['strip'][1])), 'clip': (Q(s['clip'][0]), Q(s['clip'][1])),
                 'Y': [(Q(u), Q(v)) for u, v in s['Y']]} for s in case['strips']]

        def free(w):
            core = G.axis_sq(w, b)
            return not any(G.interiors_meet(core, K) for K in Ks)
        n = 60
        pts = [(lo + (hi - lo) * i / n, lo + (hi - lo) * j / n) for i in range(n + 1) for j in range(n + 1)]
        pts += [(lo + (hi - lo) * Q(rng.randint(0, 10 ** 6), 10 ** 6), lo + (hi - lo) * Q(rng.randint(0, 10 ** 6), 10 ** 6))
                for _ in range(1500)]
        for w in pts:
            tot_pts += 1
            if not free(w):
                continue
            tot_free += 1
            s, v = (w[0], w[1]) if direction == 'V' else (w[1], w[0])
            for r in recs:
                if r['clip'][0] <= s <= r['clip'][1]:
                    need(any(p <= v <= q for p, q in r['Y']), 'probe: free centre %s outside projection (%s)'
                         % (w, labels))
        # gap probe
        for r in recs:
            sl, sr = r['clip']
            Y = r['Y']
            gaps = [(Y[k][1], Y[k + 1][0]) for k in range(len(Y) - 1)]
            if Y and Y[0][0] > lo:
                gaps.append((lo, Y[0][0]))
            if Y and Y[-1][1] < hi:
                gaps.append((Y[-1][1], hi))
            for g0, g1 in gaps:
                need(g0 < g1, 'empty gap')
                eps = (g1 - g0) / 10 ** 6
                for v in (g0 + eps, (g0 + g1) / 2, g1 - eps, g0 + (g1 - g0) / 3):
                    # candidates: strip left edge and right ends of all open octagon slices at this height
                    cands = [sl]
                    for i in labels:
                        z, c, t = sq[i]
                        if direction == 'V':
                            P = G.octagon(z, c, t, a, b)
                        else:
                            P = G.octagon((z[1], z[0]), t, c, a, b)
                        sl_ = G.open_slice(P, v)
                        if sl_ is not None and sl <= sl_[1] <= sr:
                            cands.append(sl_[1])
                    for s in cands:
                        w = (s, v) if direction == 'V' else (v, s)
                        need(not free(w), 'gap probe: free centre %s in gap (%s)' % (w, labels))
                    gap_tests += 1
    res = {'points': tot_pts, 'free_points': tot_free, 'gap_heights_tested': gap_tests,
           'seconds': round(time.time() - t0, 1)}
    dump('adv_out_probe.json', res)
    log('PROBE PASS: %d points (%d free, all inside projections); %d gap heights with complete'
        ' least-free-point candidate sets all blocked' % (tot_pts, tot_free, gap_tests))


def cmd_mutations():
    t0 = time.time()
    sq = load_e1v()
    out = {'rho': {}, 'drop': {}, 'conv': {}, 'phase': {}, 'rho_small': {}}
    rhos = [Q(1, 128), Q(1, 124), Q(1, 120), Q(1, 112), Q(1, 104), Q(1, 96), Q(1, 80), Q(1, 64), Q(1, 48)]
    for thm, labels, direction, alpha, caps in CASES:
        key = '%s %s %s %s' % (thm, labels, direction, alpha)
        # rho increase: bound nondecreasing
        seq = []
        for r in rhos:
            tot, _, _, _ = run_case(sq, labels, direction, alpha, rho=r, methods=('C',))
            seq.append(tot)
        need(all(seq[k] <= seq[k + 1] for k in range(len(seq) - 1)), 'rho mutation not monotone %s' % key)
        first = next((str(rhos[k]) for k in range(len(seq)) if seq[k] > 10), None)
        out['rho'][key] = {'bounds': seq, 'first_rho_above_10': first}
        # smaller rho (larger obstacles): bound <= 10 and >= 10 (E1V)
        tot0, _, _, _ = run_case(sq, labels, direction, alpha, rho=Q(0), methods=('C',))
        need(tot0 == 10, 'rho=0 bound != 10 %s' % key)
        out['rho_small'][key] = tot0
        # drop one label: strip-wise projections can only grow
        _, base, _, _ = run_case(sq, labels, direction, alpha, methods=('C',))
        dres = {}
        for l in labels:
            sub = tuple(x for x in labels if x != l)
            tot, recs, _, _ = run_case(sq, sub, direction, alpha, methods=('C',))
            for r0, r1 in zip(base, recs):
                for p, q in r0['Y']:
                    need(any(u <= p and q <= v for u, v in r1['Y']), 'drop mutation shrank a projection')
            need(tot >= 10, 'drop mutation below 10')
            dres[l] = tot
        out['drop'][key] = dres
        # conventions: shrink strips by 1e-9 (open-strip lower bound), grow obstacles by 1e-9
        ts, _, _, _ = run_case(sq, labels, direction, alpha, methods=('C',), shrink=Q(1, 10 ** 9))
        tg, _, _, _ = run_case(sq, labels, direction, alpha, methods=('C',), grow=Q(1, 10 ** 9))
        need(ts == 10 and tg == 10, 'convention mutation changed the bound %s: %d %d' % (key, ts, tg))
        out['conv'][key] = {'shrunk_strips': ts, 'grown_obstacles': tg}
        log('mut', key, 'rho', seq, 'drop', dres, 'conv', ts, tg)
    # phase scan at the stated direction: j*b/20 and the other direction
    for thm, labels, direction, alpha, caps in CASES:
        key = '%s %s %s %s' % (thm, labels, direction, alpha)
        vals = {}
        for d in ('V', 'H'):
            vs = []
            for j in range(20):
                tot, _, _, _ = run_case(sq, labels, d, G.BCORE * j / 20, methods=('C',))
                vs.append(tot)
            need(min(vs) >= 10, 'phase scan below 10 (E1V control violated) %s' % key)
            vals[d] = vs
        out['phase'][key] = vals
        log('phase', key, 'V min', min(vals['V']), 'H min', min(vals['H']))
    out['seconds'] = round(time.time() - t0, 1)
    dump('adv_out_mutations.json', out)
    log('MUTATIONS PASS (%.1fs)' % (time.time() - t0))


def cmd_explore():
    """Discovery-consistency only (not a certificate of anything beyond the 13 cases):
    for every T in S with 2<=|T|<=5, the minimum bound over phases j*b/20 (j<20; contains
    the stated phases 9b/20 = 144/325 and 5b/20 = 16/65) in both directions.  Since this
    grid is a subset of the producer's j*b/40 grid, the sets reaching 10 here must be
    contained in the producer's 25 and must contain the up-closure of the six B sets."""
    t0 = time.time()
    sq = load_e1v()
    B_sets = [set(c[1]) for c in CASES if c[0] == 'B']
    reach, mins = [], {}
    for k in range(2, 6):
        for T in itertools.combinations(S, k):
            best = None
            for d in ('V', 'H'):
                for j in range(20):
                    tot, _, _, _ = run_case(sq, T, d, G.BCORE * j / 20, methods=('C',))
                    need(tot >= 10, 'explore: bound below 10 contradicts E1V')
                    best = tot if best is None else min(best, tot)
            mins[T] = best
            if best == 10:
                reach.append(T)
    up = [T for T in mins if any(Bs <= set(T) for Bs in B_sets)]
    need(sorted(reach) == sorted(up), 'explore: sets reaching 10 != up-closure of B sets')
    pair_min = min(v for T, v in mins.items() if len(T) == 2)
    need(pair_min >= 12, 'explore: a pair reaches below 12')
    five_other = {T: v for T, v in mins.items() if len(T) == 5 and T not in up}
    res = {'reach_10': reach, 'n_reach_10': len(reach), 'pair_min': pair_min,
           'other_five_sets_min': five_other, 'seconds': round(time.time() - t0, 1)}
    dump('adv_out_explore.json', {'reach_10': [list(T) for T in reach], 'n_reach_10': len(reach),
                                  'pair_min': pair_min,
                                  'other_five_sets_min': {str(list(T)): v for T, v in five_other.items()},
                                  'all_mins': {str(list(T)): v for T, v in mins.items()},
                                  'seconds': res['seconds']})
    log('EXPLORE DONE: %d subsets reach 10 on the b/20 grid (= up-closure of the six B sets); pairs >= %d;'
        ' other five-sets min %s (%.1fs)' % (len(reach), pair_min, sorted(set(five_other.values())), time.time() - t0))


def cmd_selftest():
    """Toy controls for the two projection methods (closed pieces, points, segments,
    strip-boundary segments) and a sensitivity test of the probe predicate."""
    def box(x0, x1, y0, y1):
        return G.hull([(Q(x0), Q(y0)), (Q(x1), Q(y0)), (Q(x1), Q(y1)), (Q(x0), Q(y1))])
    Z, O, T2 = Q(0), Q(1), Q(2)
    # 1: free set is the segment x=1 (two open boxes touching along it)
    obs = [box(-1, 1, -1, 3), box(1, 3, -1, 3)]
    need(G.project_C((Z, T2, Z, T2), obs, 1)[0] == [(Z, T2)], 'toy1 C')
    need(G.project_S(Z, T2, Z, T2, obs) == [(Z, T2)], 'toy1 S')
    need(G.project_C((Z, T2, Z, T2), obs, 0)[0] == [(O, O)], 'toy1 C x-projection is a point')
    # 2: isolated free point (1,1)
    obs2 = obs + [box(0, 2, -1, 1), box(0, 2, 1, 3)]
    need(G.project_C((Z, T2, Z, T2), obs2, 1)[0] == [(O, O)], 'toy2 C point')
    need(G.project_S(Z, T2, Z, T2, obs2) == [(O, O)], 'toy2 S point')
    need(len(G.greedy_pts([(O, O)], Q(64, 65))) == 1, 'toy2 greedy')
    # 3: segment on the right strip line; lost when the strip is shrunk
    obs3 = [box(-1, 1, -1, 3)]
    need(G.project_C((Z, O, Z, T2), obs3, 1)[0] == [(Z, T2)], 'toy3 C')
    need(G.project_S(Z, O, Z, T2, obs3) == [(Z, T2)], 'toy3 S')
    e = Q(1, 10 ** 9)
    need(G.project_C((Z, O - e, Z, T2), obs3, 1)[0] == [], 'toy3 C shrunk')
    need(G.project_S(Z, O - e, Z, T2, obs3) == [], 'toy3 S shrunk')
    # 4: slanted corridor x<=y<=x+1 in [0,1]x[0,3] -> projection [0,2]
    obs4 = [G.hull([(Q(-5), Q(-5)), (Q(5), Q(-5)), (Q(5), Q(5))]),
            G.hull([(Q(-5), Q(-4)), (Q(5), Q(6)), (Q(-5), Q(6))])]
    need(G.project_C((Z, O, Z, Q(3)), obs4, 1)[0] == [(Z, T2)], 'toy4 C')
    need(G.project_S(Z, O, Z, Q(3), obs4) == [(Z, T2)], 'toy4 S')
    # 5: probe sensitivity -- drop the top interval of one real projection; the grid must see it
    sq = load_e1v()
    a, b = 1 - 8 * G.RHO, G.BCORE
    labels = (0, 3, 4)
    _, recs, _, _ = run_case(sq, labels, 'V', Q(144, 325))
    Ks = [G.sq_corners(sq[i][0], sq[i][1], sq[i][2], a) for i in labels]
    r = recs[0]
    cut = r['Y'][:-1] + [(r['Y'][-1][0], (r['Y'][-1][0] + r['Y'][-1][1]) / 2)]
    found = False
    lo, hi = b / 2, G.V - b / 2
    for i in range(41):
        for j in range(41):
            w = (r['clip'][0] + (r['clip'][1] - r['clip'][0]) * i / 40, lo + (hi - lo) * j / 40)
            core = G.axis_sq(w, b)
            if not any(G.interiors_meet(core, K) for K in Ks):
                if not any(p <= w[1] <= q for p, q in cut):
                    found = True
    need(found, 'probe sensitivity: truncated projection not detected')
    log('SELFTEST PASS: toy segment/point/strip-line/corridor controls for C and S; probe detects a truncated projection')


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'main'
    if cmd == 'explore':
        cmd_explore()
        return
    if cmd == 'selftest':
        cmd_selftest()
        return
    if cmd == 'main':
        cmd_main()
    elif cmd == 'compare':
        cmd_compare()
    elif cmd == 'lemma':
        cmd_lemma()
    elif cmd == 'probe':
        cmd_probe()
    elif cmd == 'mutations':
        cmd_mutations()
    elif cmd == 'all':
        cmd_main()
        cmd_compare()
        cmd_lemma()
        cmd_probe()
        cmd_mutations()
        cmd_selftest()
        log('ER6PLUS-ADV ALL PASS')
    else:
        raise AuditError('unknown command %s' % cmd)


if __name__ == '__main__':
    main()
