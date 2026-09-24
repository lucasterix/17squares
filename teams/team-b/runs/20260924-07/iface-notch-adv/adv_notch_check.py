"""Non-author exact controls for the stage-2 object of worker `iface`
(AVAILABILITY.tex, INTERFACE_v2.tex, check_availability.py), task B-20260924-011.

Adversary `iface-notch-adv`, Team B run 20260924-07.  Replay from the repository root:

    python teams/team-b/runs/20260924-07/iface-notch-adv/adv_notch_check.py

Python 3 standard library only.  Exact arithmetic: fractions.Fraction and exact
signs of a + b*sqrt(2) (a, b rational).  Every check is an explicit raise; never
run with -O.  The author's module is NOT imported.  Section 9 imports functions of
the stage-1 adversary's independent checker (iface-adv/adv_check.py, not the
author's code) to cross-check Theorem-B box values; this is labelled as such.
Writes ADV_CHECKS.json next to this file (deterministic) and prints PASS.

Geometry here is computed differently from the author: chords by intersecting the
two slab conditions |(z-c).u| <= 1/2, |(z-c).Ju| <= 1/2 along the line (the author
intersects polygon edges); interior-disjointness by closed SAT on vertex projections.
"""
import hashlib
import json
import random
import sys
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
IN = HERE / 'inputs'
S = F(3937, 4000)
V = F(11689, 2500)
LW = F(2337, 500)
LC = F(46743, 10000)
D0 = V - 4 * S
HALF = F(1, 2)
PINS = {
    IN / 'e1v.json': '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70',
    IN / 'WITNESS_SIMPLE.json': '1436aff5aa0165546fa591204e3eb72493163b4f9a5721b28a2d8dadb5811628',
    IN / 'RELAXATION_WITNESS_SIMPLE.json': 'fb26342aa2a3e9a155df291d613773f61879f465613e3bb291e09c492577effc',
    IN / 'COUNTEREXAMPLE_S1.json': '772b1c7dcd753c42384947075b1ca366569f2166560d29c5fa8d1f154abc9b14',
    IN / 'CERTIFICATE.json': 'cbc6e4f0ba4157717c9e156bd27e98a697d57ec19de7ff13890787f2db6cb902',
    IN / 'iface_adv_AUDIT_CHECKS.json': 'c3de57e6b985ed24ecaeeb71b0a0a2fab270af07d83207f6d479c7bc62dfa2b7',
    REPO / 'archive' / 'legacy_workspace' / 'candidate_data.json':
        '3928c7e56f612e1aa44228ba4c20013e3cc2d9d84ba4b8ef60407cbff7496f53',
}


def need(cond, msg):
    if not cond:
        raise RuntimeError('ADV CHECK FAILED: ' + msg)


def load(path):
    b = path.read_bytes()
    need(hashlib.sha256(b).hexdigest() == PINS[path], 'pinned sha256 of ' + str(path.name))
    return json.loads(b)


# ----------------------------------------------------------- exact a + b sqrt2
def sg(a, b):
    """sign of a + b*sqrt(2)"""
    a, b = F(a), F(b)
    if a >= 0 and b >= 0:
        return 0 if a == 0 and b == 0 else 1
    if a <= 0 and b <= 0:
        return -1
    if a > 0:
        return 1 if a * a > 2 * b * b else -1
    return 1 if 2 * b * b > a * a else -1


def ge_lower(ell, dl):
    """ell >= min(1, sqrt2 - 2 dl)"""
    return ell >= 1 or sg(ell + 2 * dl, -1) >= 0


def unit_zone(dl):
    """dl <= (sqrt2 - 1)/2  iff  1 + 2 dl <= sqrt2"""
    return sg(-(1 + 2 * dl), 1) >= 0


# ------------------------------------------------------------------ geometry
def Jv(u):
    return (-u[1], u[0])


def verts(c, u):
    e, f = u, Jv(u)
    return [(c[0] + sx * e[0] / 2 + sy * f[0] / 2, c[1] + sx * e[1] / 2 + sy * f[1] / 2)
            for sx in (1, -1) for sy in (1, -1)]


def disjoint(ci, ui, cj, uj):
    Pi, Pj = verts(ci, ui), verts(cj, uj)
    for n in (ui, Jv(ui), uj, Jv(uj)):
        a = [n[0] * p[0] + n[1] * p[1] for p in Pi]
        b = [n[0] * p[0] + n[1] * p[1] for p in Pj]
        if max(a) <= min(b) or max(b) <= min(a):
            return True
    return False


def contained(c, u, L):
    return all(0 <= p[0] <= L and 0 <= p[1] <= L for p in verts(c, u))


def chord(c, u, X, axis):
    """Length of Q(c,u) on the line {z_axis = X}; None if the interior misses it.
    Slab method: z = X e_axis + y e_other; for n in (u, Ju): |n.(z-c)| <= 1/2."""
    o = 1 - axis
    dX = X - c[axis]
    lo, hi = None, None
    for n in (u, Jv(u)):
        na, no = n[axis], n[o]
        if no == 0:
            if not abs(na * dX) < HALF:
                return None
            continue
        t1, t2 = (-HALF - na * dX) / no, (HALF - na * dX) / no
        a, b = min(t1, t2), max(t1, t2)
        lo = a if lo is None else max(lo, a)
        hi = b if hi is None else min(hi, b)
    if hi is None:
        return None
    return hi - lo if hi > lo else None


def folded(u):
    a, b = abs(u[0]), abs(u[1])
    return max(a, b), min(a, b)


def near_axis(u):
    c, s = folded(u)
    if s == 0:
        return True
    r = s / c
    x = F(1, 64)
    if r <= x + x ** 3 / 3:              # tan x >= x + x^3/3 on (0, pi/2)
        return True
    if r >= x + x ** 3 / 3 + x ** 5 / 2:  # tan x <= x + x^3/3 + x^5/2 for 0 < x <= 1/10
        return False
    raise RuntimeError('tilt undecided')


def frame_from_half_tan(p, q):
    t = F(p, q)
    return ((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t))


def cfg(d):
    C = [(F(q['x']), F(q['y'])) for q in d['squares']]
    U = [(F(q['cos']), F(q['sin'])) for q in d['squares']]
    for u in U:
        need(u[0] ** 2 + u[1] ** 2 == 1, 'unit frame')
    return F(d['L']), C, U


def core_hits(C, near, X, axis):
    return [i for i in near if abs(C[i][axis] - X) < S / 2]


def band(C, X, axis, owners):
    return [j for j in range(len(C)) if C[j] is not None and j not in owners and abs(C[j][axis] - X) < HALF]


def generic(a, C, near, axis):
    for i in near:
        for e in (C[i][axis] - S / 2, C[i][axis] + S / 2):
            if ((e - a) / S).denominator == 1:
                return False
    return True


# -------------------------------------------------------------------- NOTCH
def m2(a, d, b):
    """min over t in [0,1] of |t(a,d) + (1-t)(d,b)|^2: endpoints and the interior
    critical point, formula (3) of NOTCH V2 computed independently."""
    cand = [a * a + d * d, d * d + b * b]
    den = (a - d) ** 2 + (d - b) ** 2
    if den != 0:
        # derivative of |w + t(v-w)|^2 vanishes at t0 = -w.(v-w)/|v-w|^2
        t0 = -(d * (a - d) + b * (d - b)) / den
        if 0 < t0 < 1:
            cand.append((d * d - a * b) ** 2 / den)
    return min(cand)


def hull_dist2(vs):
    """squared distance from 0 to the convex hull of points in the open positive
    quadrant: minimum over all segments (Theorem of MULTI-NOTCH V2)."""
    best = None
    for p in vs:
        for q in vs:
            if p == q:
                val = p[0] ** 2 + p[1] ** 2
            else:
                dv = (p[0] - q[0], p[1] - q[1])
                t = -(q[0] * dv[0] + q[1] * dv[1]) / (dv[0] ** 2 + dv[1] ** 2)
                t = min(F(1), max(F(0), t))
                z = (q[0] + t * dv[0], q[1] + t * dv[1])
                val = z[0] ** 2 + z[1] ** 2
            best = val if best is None or val < best else best
    return best


def notch(C, U, r1, r2, host, side):
    """Cardinal notch: rectangles = the axis-parallel unit squares r1, r2 (world
    frame), intruder centre = host.  side W: rectangles west of the host (r1 lower,
    r2 upper); side N: rectangles north of the host (r1 left, r2 right); side S:
    rectangles south of the host (r1 left, r2 right).  Returns (alpha, d, beta, rows)
    with the MULTI-NOTCH V2 cardinal table: W,N rows (alpha,d),(d,beta); S rows
    (beta,d),(d,alpha); alpha = clearance towards +y (W) or +x (N,S)."""
    for r in (r1, r2):
        need(folded(U[r])[1] == 0, 'notch owner axis-parallel')
    h = C[host]
    if side == 'W':
        need(abs(C[r1][0] - C[r2][0]) < 1, 'positive transverse overlap (truncation)')
        X = min(C[r1][0], C[r2][0]) + HALF
        d = h[0] - X
        alpha = (C[r2][1] - HALF) - h[1]
        beta = h[1] - (C[r1][1] + HALF)
        need(C[r1][1] + HALF <= C[r2][1] - HALF, 'vertical order')
    elif side == 'N':
        need(abs(C[r1][1] - C[r2][1]) < 1, 'positive transverse overlap (truncation)')
        Y = max(C[r1][1], C[r2][1]) - HALF
        d = Y - h[1]
        alpha = (C[r2][0] - HALF) - h[0]
        beta = h[0] - (C[r1][0] + HALF)
        need(C[r1][0] + HALF <= C[r2][0] - HALF, 'horizontal order')
    elif side == 'S':
        need(abs(C[r1][1] - C[r2][1]) < 1, 'positive transverse overlap (truncation)')
        Y = min(C[r1][1], C[r2][1]) + HALF
        d = h[1] - Y
        alpha = (C[r2][0] - HALF) - h[0]
        beta = h[0] - (C[r1][0] + HALF)
        need(C[r1][0] + HALF <= C[r2][0] - HALF, 'horizontal order')
    else:
        raise RuntimeError('side')
    hyp = 0 < d < HALF and alpha >= 0 and beta >= 0 and alpha + beta < 1
    rows = [(alpha, d), (d, beta)] if side in ('W', 'N') else [(beta, d), (d, alpha)]
    return {'hyp': hyp, 'alpha': alpha, 'beta': beta, 'd': d, 'M2': m2(alpha, d, beta), 'rows': rows}


# ------------------------------------------------------------------ ISC (own)
def rotq(u, q):
    for _ in range(q % 4):
        u = Jv(u)
    return u


def hsup(u, n):
    return (abs(n[0] * u[0] + n[1] * u[1]) + abs(n[0] * (-u[1]) + n[1] * u[0])) / 2


def gapn(n, ci, ui, cj, uj):
    return n[0] * (cj[0] - ci[0]) + n[1] * (cj[1] - ci[1]) - hsup(ui, n) - hsup(uj, n)


def main():
    out = {'role': 'non-author adversary iface-notch-adv; exact controls',
           'inputs_sha256': {str(p.relative_to(REPO)).replace('\\', '/'): h for p, h in PINS.items()}}

    Le, Ce, Ue = cfg(load(IN / 'e1v.json'))
    Lw, Cw, Uw = cfg(load(IN / 'WITNESS_SIMPLE.json'))
    rws = load(IN / 'RELAXATION_WITNESS_SIMPLE.json')
    Lc, Cc, Uc = cfg(rws)
    need(Le == V and Lw == LW and Lc == LC, 'container sides')

    # ------------------------------------------------ 1 E1V legality, A and k
    for i, j in combinations(range(17), 2):
        need(disjoint(Ce[i], Ue[i], Ce[j], Ue[j]), 'E1V pair %d,%d' % (i, j))
    need(all(contained(Ce[i], Ue[i], V) for i in range(17)), 'E1V containment')
    near = [i for i in range(17) if near_axis(Ue[i])]
    need(near == [1, 2, 6, 9, 10, 11, 12, 14, 15, 16], 'E1V near-axis set')
    need(all(folded(Ue[i])[1] == 0 for i in near), 'E1V near-axis squares exactly axis-parallel')
    need(rws['near_indices'] == near, 'ceiling witness near set')
    out['s1_E1V'] = {'legal': True, 'near_axis': near, 'A': len(near), 'k': 17 - len(near)}

    # ------------------------------------------------ 2 Lemma 2.1 (chord), own method
    rnd = random.Random(20260925)
    frames = [(F(1), F(0)), (F(0), F(1)), (F(-1), F(0))]
    for p in range(1, 60):
        frames.append(frame_from_half_tan(p, 60))          # angles up to 2 atan(59/60) ~ 89 deg
        frames.append(frame_from_half_tan(-p, 60))
    frames += [frame_from_half_tan(1, 129), frame_from_half_tan(1, 128), frame_from_half_tan(1, 2000),
               (F(119, 169), F(120, 169)), (F(120, 169), F(119, 169)), (F(20, 29), F(21, 29))]
    n_inst, min_slack = 0, None
    for u in frames:
        c, s = folded(u)
        w = c + s
        dls = [F(k, 97) * w / 2 for k in range(0, 97)] + [w / 2 - F(1, 10 ** 9), HALF - F(1, 10 ** 9),
                                                           (c - s) / 2, S / 2 - F(1, 10 ** 9),
                                                           F(2071067, 10 ** 7), F(2071068, 10 ** 7)]
        dls += [F(rnd.randrange(1, 10 ** 6), 10 ** 6) * w / 2 for _ in range(20)]
        for dl in dls:
            if not (0 <= dl < w / 2):
                continue
            for sgn in (1, -1):
                for axis in (0, 1):
                    L1 = chord((F(0), F(0)), u, sgn * dl, axis)
                    need(L1 is not None and L1 > 0, 'interior meets line for |delta| < w/2')
                    form = F(1) if s == 0 else min(1 / c, (w / 2 - dl) / (c * s))
                    need(L1 == form, 'Lemma 2.1 formula')
                    if dl < HALF:
                        need(ge_lower(L1, dl), 'Lemma 2.1(a) lower bound')
                        if L1 < 1:
                            slack = L1 + 2 * dl   # compare with sqrt2
                            min_slack = slack if min_slack is None or slack < min_slack else min_slack
                    if unit_zone(dl):
                        need(L1 >= 1, 'Lemma 2.1(a) unit zone')
                    if 2 * dl <= c - s:
                        need(L1 == 1 / c, 'Lemma 2.1(b)')
                    if near_axis(u) and dl < S / 2:
                        need(L1 == 1 / c and L1 >= 1, 'Lemma 2.1(c)')
                    n_inst += 1
        # the line through the far vertex (|delta| = w/2) misses the interior
        need(chord((F(0), F(0)), u, w / 2, 0) is None, 'no interior chord at |delta| = w/2')
    need(F(8063, 8192) > S and 1 - F(1, 2) * F(1, 64) ** 2 == F(8191, 8192), 'Lemma 2.1(c) constants')
    out['s2_lemma21'] = {'instances': n_inst, 'frames': len(frames),
                         'min_of_chord_plus_2delta_when_chord_lt_1': float(min_slack),
                         'sqrt2': 2 ** 0.5,
                         'note': 'bound tight only near 45 degrees; min(chord+2delta) approaches sqrt2 from above'}

    # ------------------------------------------------ 3 Lemma 3.1 / Thm 3.2 on E1V, many lines
    n_lines = 0
    for axis in (0, 1):
        for k in range(1, 400):
            X = V * F(k, 400) + F(1, 10 ** 7)
            ch = [chord(Ce[i], Ue[i], X, axis) for i in range(17)]
            tot = sum(x for x in ch if x is not None)
            need(tot <= V, 'Lemma 3.1 on E1V')
            for j in range(17):
                if abs(Ce[j][axis] - X) < HALF:
                    need(ch[j] is not None and ge_lower(ch[j], abs(Ce[j][axis] - X)), 'band chord bound')
            own = core_hits(Ce, near, X, axis)
            H = sum(ch[i] for i in own)
            need(all(ch[i] >= 1 for i in own), 'core owners chord >= 1')
            P = band(Ce, X, axis, own)
            sa, sb = F(0), F(0)
            for j in P:
                dl = abs(Ce[j][axis] - X)
                if unit_zone(dl):
                    sa += 1
                else:
                    sa, sb = sa - 2 * dl, sb + 1
            need(sg(V - H - sa, -sb) >= 0, 'band budget (3.2) holds on E1V')
            if len(own) == 3:
                need(len(P) <= 4 and sum(1 for j in P if unit_zone(abs(Ce[j][axis] - X))) <= 1,
                     'Cor 4.4 on E1V')
            if len(own) == 4:
                need(len(P) <= 1, 'Cor 4.2 on E1V')
            n_lines += 1
    out['s3_band_budget_E1V_lines'] = n_lines

    # ------------------------------------------------ 4 Lemma 4.1 on E1V, random generic phases
    stats = {}
    for axis in (0, 1):
        for _ in range(300):
            a = D0 + (S - D0) * F(rnd.randrange(1, 10 ** 6), 10 ** 6)
            if not generic(a, Ce, near, axis):
                continue
            lines = [a + k * S for k in range(4)]
            need(a - S < 0 and a + 4 * S > V, 'exactly four lattice points in (0,V)')
            for i in near:
                need(sum(1 for X in lines if abs(Ce[i][axis] - X) < S / 2) == 1, 'one lattice point per core')
            n = [len(core_hits(Ce, near, X, axis)) for X in lines]
            need(sum(n) == 10 and max(n) <= 4, 'counting')
            F3 = sum(1 for x in n if x >= 3)
            F4 = sum(1 for x in n if x == 4)
            need(F3 + F4 >= 2 and F4 >= -2, 'Lemma 4.1 inequalities (A=10)')
            need(F4 >= 1 or F3 >= 2, 'A=10: full line or two three-core lines')
            stats[('xy'[axis], tuple(n))] = stats.get(('xy'[axis], tuple(n)), 0) + 1
    out['s4_lemma41_patterns'] = {'%s %s' % k: v for k, v in sorted(stats.items())}

    # ------------------------------------------------ 5 Prop 5.1 (obstruction) exactly
    Y = F(37, 10)
    b = Y - 3 * S
    need(b == F(2989, 4000) and D0 < b < S, 'phase 2989/4000 in (d,s)')
    need(generic(b, Ce, near, 1), 'phase is generic for the actual E1V cores')
    rows = [b + k * S for k in range(4)]
    counts = [len(core_hits(Ce, near, y, 1)) for y in rows]
    own = core_hits(Ce, near, Y, 1)
    need(own == [1, 10, 14], 'exactly the cores of 1, 10, 14 meet y = 37/10')
    P = band(Ce, Y, 1, own)
    need(P == [0, 7], 'band holds exactly 0 and 7')
    dls = {j: Y - Ce[j][1] for j in P}
    need(all(0 < dls[j] < HALF for j in P), 'both strictly below the line, inside the open half-strip')
    need(all(not unit_zone(dls[j]) for j in P), 'both deeper than (sqrt2-1)/2')
    need(all(not near_axis(Ue[j]) for j in P), '0 and 7 exceptional')
    ch = {j: chord(Ce[j], Ue[j], Y, 1) for j in range(17)}
    need(all(ch[i] == 1 for i in own), 'owner chords exactly 1')
    out['s5_prop51'] = {'phase_b': str(b), 'row_counts_at_phase': counts,
                        'owners': own, 'band_non_owners': P,
                        'depths_below_line': {str(j): float(dls[j]) for j in P},
                        'chords_of_0_7': {str(j): float(ch[j]) for j in P},
                        'sum_all_chords_float': float(sum(x for x in ch.values() if x is not None))}
    # phase interval over which y = b+3s is a three-core row whose band holds 0 and 7
    lo_b = max([Ce[i][1] - S / 2 for i in own] + [Ce[j][1] - HALF for j in P]) - 3 * S
    hi_b = min([Ce[i][1] + S / 2 for i in own] + [Ce[j][1] + HALF for j in P]) - 3 * S
    others = [i for i in near if i not in own]
    # other cores must not meet the row: their y-projection misses (lo,hi)+3s entirely or partly
    out['s5_prop51']['phase_window_float'] = [float(max(lo_b, D0)), float(min(hi_b, S))]
    need(max(lo_b, D0) < b < min(hi_b, S), 'phase window contains b')
    blocked = [i for i in others if Ce[i][1] - S / 2 < b + 3 * S < Ce[i][1] + S / 2]
    need(blocked == [], 'no other core at the chosen phase')

    # ------------------------------------------------ 6 same pattern in the E1 record at L = U (numerical data)
    e1 = load(REPO / 'archive' / 'legacy_workspace' / 'candidate_data.json')
    LU = F(e1['L'])
    C1 = [(F(q['x']), F(q['y'])) for q in sorted(e1['squares'], key=lambda q: q['i'])]
    U1 = [(F(q['cos']), F(q['sin'])) for q in sorted(e1['squares'], key=lambda q: q['i'])]
    near1 = [i for i in range(17) if near_axis(U1[i])]
    need(near1 == near, 'E1 record has the same near-axis set')
    found = []
    for k in range(1, 200):
        bb = D0 + (S - D0) * F(k, 200)
        if not generic(bb, C1, near1, 1):
            continue
        for m in range(4):
            y = bb + m * S
            o = core_hits(C1, near1, y, 1)
            if len(o) == 3:
                Pb = band(C1, y, 1, o)
                side = set((C1[j][1] < y) for j in Pb)
                if len(Pb) >= 2 and len(side) == 1:
                    found.append((str(bb), m, o, Pb,
                                  min(float(abs(C1[j][1] - y) - F(1, 2)) * -1 for j in Pb)))
    need(len(found) > 0, 'E1 record: a three-core row with >= 2 same-side band centres')
    out['s6_E1_record_L_eq_U'] = {'L_float': float(LU), 'examples_first': found[:3], 'count': len(found),
                                  'status': 'numerical 60-digit record, legality not re-certified here; '
                                            'margins >= min printed band margin'}

    # ------------------------------------------------ 7 Prop 5.3 / Example 5.3
    for axis, X, eo, eP in ((0, F(19, 20), [1, 2, 6, 15], [7]), (1, F(19, 20), [2, 9, 11, 12], [13])):
        o = core_hits(Ce, near, X, axis)
        need(o == eo and band(Ce, X, axis, o) == eP, 'Prop 5.3 line %s' % X)
        dl = abs(Ce[eP[0]][axis] - X)
        need(sg(2 * dl + V - 4, 0) > 0 and (2 * dl + V - 4) ** 2 >= 2, 'depth >= (sqrt2-(V-4))/2')
        need(max(Ce[i][axis] for i in eo) - S / 2 <= D0 and min(Ce[i][axis] for i in eo) + S / 2 >= S,
             'common core interval contains [d,s]')
        for C in (Cw, Cc):
            oo = core_hits(C, near, X, axis)
            need(oo == eo and band(C, X, axis, oo) == eP, 'witness four-owner band')
    X = F(39, 10)
    need(D0 < X - 3 * S < S and generic(X - 3 * S, Ce, near, 0), 'x = 39/10 lattice column, generic')
    o = core_hits(Ce, near, X, 0)
    need(o == [11, 14, 16], 'three cores on x = 39/10')
    c5 = chord(Ce[5], Ue[5], X, 0)
    need(unit_zone(abs(Ce[5][0] - X)) and c5 >= 1, 'square 5 is a fourth owner with chord >= 1')
    H = sum(chord(Ce[i], Ue[i], X, 0) for i in o) + c5
    need(sg(V - H + 1, -1) < 0, 'L - H < sqrt2 - 1')
    need(band(Ce, X, 0, o + [5]) == [], 'no other centre in band')
    out['s7_prop53_ex53'] = {'x39_10_chord5': float(c5), 'L_minus_H': float(V - H)}

    # ------------------------------------------------ 8 NOTCH / MULTI-NOTCH values
    cx = load(IN / 'COUNTEREXAMPLE_S1.json')
    Cx, Ux = [None] * 17, [None] * 17
    for q in cx['squares']:
        Cx[q['index']] = (F(q['x']), F(q['y']))
        Ux[q['index']] = (F(q['cos']), F(q['sin']))
    Lx = F(cx['L'])
    idx = [i for i in range(17) if Cx[i] is not None]
    for i, j in combinations(idx, 2):
        need(disjoint(Cx[i], Ux[i], Cx[j], Ux[j]), 'S1 legal pair')
    need(all(contained(Cx[i], Ux[i], Lx) for i in idx), 'S1 contained')
    adv = load(IN / 'iface_adv_AUDIT_CHECKS.json')
    dp = adv['drop_lp_rho_1_200_frames_exact']['4-16']
    Cd = [None] * 17
    for kk, v in dp['centres'].items():
        Cd[int(kk)] = (F(v[0]), F(v[1]))
    confs = {'E1V': (Ce, Ue), 'joint_witness': (Cw, Uw), 'ceiling_witness': (Cc, Uc),
             'S1': (Cx, Ux), 'drop_4_16': (Cd, Ue)}
    table = {}
    for name, (C, U) in confs.items():
        r = {}
        col = notch(C, U, 15, 1, 7, 'W')
        r['W 15/1|7'] = col
        if C[10] is not None:
            r['N 1/10|7'] = notch(C, U, 1, 10, 7, 'N')
            r['N 10/14|0'] = notch(C, U, 10, 14, 0, 'N')
            r['MULTI 7 (W+N)'] = {'hyp': col['hyp'] and r['N 1/10|7']['hyp'],
                                  'M2': hull_dist2(col['rows'] + r['N 1/10|7']['rows'])}
        if C[9] is not None:
            r['S 9/12|13'] = notch(C, U, 9, 12, 13, 'S')
        for key, rec in r.items():
            need(rec['hyp'], 'notch hypotheses hold: %s %s' % (name, key))
        table[name] = {k: {'M2': str(v['M2']), 'M2_float': float(v['M2']), 'excluded': v['M2'] < F(1, 4)}
                       for k, v in r.items()}
    for name in ('E1V', 'S1'):
        need(all(not v['excluded'] for v in table[name].values()), 'legal configuration never excluded')
    need(F(table['S1']['W 15/1|7']['M2']) == F(1, 4), 'S1 on the notch boundary')
    need([k for k, v in table['joint_witness'].items() if v['excluded']] ==
         ['W 15/1|7', 'N 1/10|7', 'N 10/14|0', 'MULTI 7 (W+N)', 'S 9/12|13'], 'joint witness: four notches + multi')
    need([k for k, v in table['ceiling_witness'].items() if v['excluded']] ==
         ['W 15/1|7', 'N 10/14|0', 'MULTI 7 (W+N)'], 'ceiling witness: two notches (+multi)')
    need(F(table['ceiling_witness']['MULTI 7 (W+N)']['M2']) == F(table['ceiling_witness']['W 15/1|7']['M2']),
         'ceiling: multi value equals column value')
    need(F(table['joint_witness']['MULTI 7 (W+N)']['M2']) <
         min(F(table['joint_witness']['W 15/1|7']['M2']), F(table['joint_witness']['N 1/10|7']['M2'])),
         'joint: multi value below both singles')
    need(not table['drop_4_16']['W 15/1|7']['excluded'], 'drop point: notch at 7 satisfied')
    # compare with the author's CHECKS_STAGE2.json values (strings)
    au = json.loads((HERE.parent / 'iface' / 'CHECKS_STAGE2.json').read_bytes())['notch_values']
    keymap = {'W 15/1|7': 'left_column_15_1_host_7', 'N 1/10|7': 'top_row_1_10_host_7',
              'N 10/14|0': 'top_row_10_14_host_0', 'S 9/12|13': 'bottom_row_9_12_host_13',
              'MULTI 7 (W+N)': 'MULTI_NOTCH_candidate_7_two_notches'}
    namemap = {'E1V': 'E1V', 'joint_witness': 'joint_witness', 'ceiling_witness': 'ceiling_witness',
               'S1': 'S1_counterexample', 'drop_4_16': 'adversary_drop_4_16'}
    n_agree = 0
    for name, r in table.items():
        for k, v in r.items():
            arec = au[namemap[name]][keymap[k]]
            aval = arec['M2'] if 'M2' in arec else arec['min_segment_dist2']
            need(F(aval) == F(v['M2']), 'author value agrees: %s %s' % (name, k))
            n_agree += 1
    out['s8_notch_table'] = table
    out['s8_author_values_agree'] = n_agree

    # ------------------------------------------------ 9 ISC on the ceiling witness (own Phi*, D(u*))
    cert = load(IN / 'CERTIFICATE.json')
    pairs = [{'i': p['i'], 'j': p['j'], 'o': p['owner'], 'q': p['side'], 'lam': F(p['lambda'])} for p in cert['pairs']]
    for p in pairs:
        p['p'] = p['j'] if p['o'] == p['i'] else p['i']
    wd = {'left': (F(1), F(0)), 'right': (F(-1), F(0)), 'bottom': (F(0), F(1)), 'top': (F(0), F(-1))}
    walls = [(w['square'], w['wall'], F(w['mu'])) for w in cert['walls']]
    Fb = [[F(0), F(0)] for _ in range(17)]
    for p in pairs:
        n = rotq(Ue[p['o']], p['q'])
        Fb[p['j']][0] += p['lam'] * n[0]; Fb[p['j']][1] += p['lam'] * n[1]
        Fb[p['i']][0] -= p['lam'] * n[0]; Fb[p['i']][1] -= p['lam'] * n[1]
    for (i, wn, mu) in walls:
        Fb[i][0] += mu * wd[wn][0]; Fb[i][1] += mu * wd[wn][1]
    need(all(x == 0 for f in Fb for x in f), 'force balance')
    need(sum(mu for (i, wn, mu) in walls if wn in ('right', 'top')) == 1, 'wall normalisation')
    Phi = sum(p['lam'] * (HALF + hsup(Ue[p['p']], rotq(Ue[p['o']], p['q']))) for p in pairs)
    Phi += sum(mu * hsup(Ue[i], (F(1), F(0)) if wn in ('left', 'right') else (F(0), F(1))) for (i, wn, mu) in walls)
    worst = None
    for p in pairs:
        i, j = p['i'], p['j']
        ns = rotq(Ue[p['o']], p['q'])
        for m in (i, j):
            for q in range(4):
                n = rotq(Uc[m], q)
                if n == ns:
                    continue
                g = gapn(n, Cc[i], Uc[i], Cc[j], Uc[j])
                worst = g if worst is None or g > worst else worst
    need(Uc == Ue, 'ceiling witness frames equal u*')
    need(worst < 0, 'ceiling witness in the open D(u*)')
    need(LC < Phi, 'L_c < Phi*')
    overl = [(i, j) for i, j in combinations(range(17), 2) if not disjoint(Cc[i], Uc[i], Cc[j], Uc[j])]
    desig_neg = sorted((p['i'], p['j']) for p in pairs
                       if gapn(rotq(Ue[p['o']], p['q']), Cc[p['i']], Uc[p['i']], Cc[p['j']], Uc[p['j']]) < 0)
    need(desig_neg == [(1, 7), (3, 15), (4, 16), (7, 15), (12, 13)], 'negative designated gaps')
    need(all(pr in overl for pr in desig_neg), 'the negative designated pairs overlap at frames u*')
    # Theorem-B box values: cross-check with iface-adv's independent implementation (not the author's)
    sys.path.insert(0, str(HERE.parent / 'iface-adv'))
    sys.dont_write_bytecode = True
    import adv_check as ia  # noqa: E402
    apairs, awalls, _ = ia.load_cert()
    boxes = {}
    for (C0, L0, eta, rho, lab) in ((Cc, LC, F(1, 1000), F(1, 200), 'ceiling eta=1/1000 rho=1/200'),
                                    (Cc, LC, F(1, 2000), F(1, 100), 'ceiling eta=1/2000 rho=1/100'),
                                    (Cw, LW, F(1, 1000), F(1, 100), 'R1 joint eta=1/1000 rho=1/100')):
        need(ia.BF(apairs, C0, Ue, eta, rho) < 0, 'BF ' + lab)
        Dl = ia.Delta(apairs, awalls, C0, Ue, eta, rho, 17)['Delta']
        need(Phi - Dl > L0, 'Theorem B bound exceeds L for ' + lab)
        boxes[lab] = float(Phi - Dl)
    out['s9_ISC_ceiling'] = {'Phi_star_float': float(Phi), 'L_minus_Phi_float': float(LC - Phi),
                             'worst_nondesignated_gap_float': float(worst),
                             'overlapping_pairs_at_frames_u_star': [list(x) for x in overl],
                             'negative_designated': [list(x) for x in desig_neg],
                             'box_bounds_via_iface_adv_code': boxes,
                             'note': 'point exclusion is trivial (pairs overlap at frames u*); the box is the content'}

    # ------------------------------------------------ 10 drop point '4-16' and R2 short edges (own)
    I = sorted({p['i'] for p in pairs} | {p['j'] for p in pairs})
    need(all(abs(Cd[i][0] - Cw[i][0]) <= F(1, 200) and abs(Cd[i][1] - Cw[i][1]) <= F(1, 200) for i in I),
         'drop point in the rho=1/200 box')
    need(all(contained(Cd[i], Ue[i], LW) for i in I), 'drop point contained')
    ov = [(i, j) for i, j in combinations(I, 2) if not disjoint(Cd[i], Ue[i], Cd[j], Ue[j])]
    need(ov == [(4, 16)], 'drop point: only (4,16) overlaps among the ten')
    short = [(i, j) for i, j in combinations(idx, 2)
             if (Cx[i][0] - Cx[j][0]) ** 2 + (Cx[i][1] - Cx[j][1]) ** 2 < F(5, 4)]
    short_w = [(i, j) for i, j in combinations(idx, 2)
               if (Cw[i][0] - Cw[j][0]) ** 2 + (Cw[i][1] - Cw[j][1]) ** 2 < F(5, 4)]
    need(short == short_w == [(3, 8), (3, 13), (4, 8), (4, 13), (7, 8), (11, 12), (11, 16)], 'R2 short edges')
    need(sorted(idx) == I, 'S1 has exactly the ten stressed squares')
    need(all(abs(Cx[i][0] - Cw[i][0]) <= F(1, 100) and abs(Cx[i][1] - Cw[i][1]) <= F(1, 100) for i in I),
         'S1 inside rho=1/100 witness box')
    need(Lx < LW, 'S1 container below 2337/500')
    out['s10'] = {'drop_overlaps': [list(x) for x in ov], 'R2_short_edges': [list(x) for x in short],
                  'S1_L_float': float(Lx)}

    # ------------------------------------------------ 11 frame-free centre budget: interval enclosure (own method)
    def enclosure(C, L, axis, h):
        best = F(0)
        k = 0
        while k * h < L:
            lo, hi = k * h, min(L, (k + 1) * h)
            ta, tb = F(0), F(0)
            for j in range(17):
                x = C[j][axis]
                dmin = F(0) if lo <= x <= hi else min(abs(x - lo), abs(x - hi))
                if dmin > HALF:
                    continue
                if unit_zone(dmin):
                    ta += 1
                else:
                    ta, tb = ta - 2 * dmin, tb + 1
            if sg(ta - best, tb) > 0:
                best = ta + tb * F(141421357, 10 ** 8)   # rational upper bound (sqrt2 < 1.41421357)
            k += 1
        return best
    ff = {}
    for name, C, L in (('E1V', Ce, V), ('joint_witness', Cw, LW), ('ceiling_witness', Cc, LC)):
        r = {}
        for axis in (0, 1):
            ub = enclosure(C, L, axis, F(1, 200))
            need(ub < L, 'frame-free budget does not exclude ' + name)
            r['xy'[axis]] = float(ub)
        ff[name] = r
    out['s11_frame_free_upper_bounds_h_1_200'] = ff

    # ------------------------------------------------ 12 own degeneracy control for Cor 4.2 / Thm 3.2
    # FULL-COLUMN-FENCE V2 project-s control: four axis squares in a column, fifth at 45-ish degrees.
    Cq = [(HALF, HALF), (HALF, F(3, 2)), (HALF, V - F(3, 2)), (HALF, V - HALF), (F(29, 20), V / 2)]
    Uq = [(F(1), F(0))] * 4 + [(F(119, 169), F(120, 169))]
    for i, j in combinations(range(5), 2):
        need(disjoint(Cq[i], Uq[i], Cq[j], Uq[j]), 'control legal')
    need(all(contained(Cq[i], Uq[i], V) for i in range(5)), 'control contained')
    # (a) every line through the four cores: at most one further centre, depth bound holds
    worst_depth = None
    for k in range(1, 1000):
        X = HALF - S / 2 + S * F(k, 1000)
        P = band(Cq, X, 0, [0, 1, 2, 3])
        need(len(P) <= 1, 'Cor 4.2 on the control')
        if P:
            dl = abs(Cq[4][0] - X)
            need(sg(2 * dl + V - 4, -1) >= 0, 'Cor 4.2 depth bound on the control')
            worst_depth = dl if worst_depth is None or dl < worst_depth else worst_depth
    # (b) contact variant: slide square 5 left (y = V/2 fixed) to first contact with the inner
    # corners (1,2), (1,V-2); x* is exact rational; verify legal at x*, overlapping just left of it.
    u5 = Uq[4]
    xstar = None
    for py in (F(2), V - 2):
        lo, hi = None, None
        for n in (u5, Jv(u5)):
            kk = (py - V / 2) * n[1]
            need(n[0] != 0, 'nonaxial frame')
            t1, t2 = (-HALF - kk) / n[0], (HALF - kk) / n[0]      # range of (1 - x)
            a, b = 1 - max(t1, t2), 1 - min(t1, t2)
            lo = a if lo is None else max(lo, a)
            hi = b if hi is None else min(hi, b)
        need(lo <= hi, 'corner reachable')
        xstar = hi if xstar is None else max(xstar, hi)
    Cq2 = Cq[:4] + [(xstar, V / 2)]
    for i, j in combinations(range(5), 2):
        need(disjoint(Cq2[i], Uq[i], Cq2[j], Uq[j]), 'contact control legal at x*')
    need(all(contained(Cq2[i], Uq[i], V) for i in range(5)), 'contact control contained')
    Cq3 = Cq[:4] + [(xstar - F(1, 10 ** 9), V / 2)]
    need(any(not disjoint(Cq3[i], Uq[i], Cq3[4], Uq[4]) for i in range(4)), 'overlap just left of x*: contact')
    inf_delta = xstar - (HALF + S / 2)        # infimum over lines meeting all four cores
    need(sg(2 * inf_delta + V - 4, -1) > 0, 'Cor 4.2 depth bound strict at contact')
    d_notch = xstar - 1
    need(sg(2 * d_notch + (V - 4), -1) >= 0, 'NOTCH gap cost g >= sqrt2 - 2d at contact (g = V-4)')
    out['s12_control'] = {'min_band_depth_sampled_float': float(worst_depth),
                          'contact_x_float': float(xstar), 'inf_depth_over_core_lines_float': float(inf_delta),
                          'notch_depth_from_edge_float': float(d_notch),
                          'cor42_bound_float': (2 ** 0.5 - float(V - 4)) / 2,
                          'meaning': 'band budget depth bound holds at exact contact with margin ~0.008 '
                                     '(line budget ignores the owner edge; NOTCH cost is nearly tight)'}

    (HERE / 'ADV_CHECKS.json').write_text(json.dumps(out, indent=1, sort_keys=True) + '\n',
                                         encoding='utf-8', newline='\n')
    print('PASS: iface-notch-adv exact controls (sections 1-12)')


if __name__ == '__main__':
    main()
