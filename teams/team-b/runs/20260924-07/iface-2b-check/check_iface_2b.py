"""Independent exact checks of the iface stage-2b delivery (B-20260924-011 rev 5/6).

Team B checker `iface-2b-check` (non-author; wrote none of the iface files and not
UNIT_CHORD_FENCE.tex).  Replay from the repository root, stdlib only, never -O:

    python teams/team-b/runs/20260924-07/iface-2b-check/check_iface_2b.py

Own code: imports no iface / iface-adv / iface-notch-adv module.  Inputs are read
read-only with `git show <pinned commit>:<path>` and pinned by sha256; the untracked
producer files under review are read from the working tree and pinned by sha256.
Arithmetic: fractions.Fraction and exact numbers p + q*sqrt(2) (sign by comparing
squares).  Actual chords are computed by exact slab intersection (not by the closed
chord formula under review).  Every check is an explicit raise.  Section R3a is a
measurement of the 60-digit decimal E1 record (floats of exact differences), not a
certificate.  Writes CHECK_RESULTS.json next to this file (deterministic) and prints
one PASS line.
"""
import hashlib
import json
import math
import subprocess
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
MAIN = 'c62907d00dfc128c603d5ba17a9c756c1c5d85f1'   # origin/main read by the producer
TB = '61e946bbeb0d69ed912facbb2ccd54631817093d'     # Team B stage-2 commit (frozen files)
IF = 'teams/team-b/runs/20260924-07/iface/'

GIT_PINS = {
    (MAIN, 'research/master/spatial-structure-20260924/inputs/e1v.json'):
        '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70',
    (MAIN, 'research/master/joint-model-20260924/WITNESS_SIMPLE.json'):
        '1436aff5aa0165546fa591204e3eb72493163b4f9a5721b28a2d8dadb5811628',
    (MAIN, 'research/master/centre-stars-20260924/RELAXATION_WITNESS_SIMPLE.json'):
        'fb26342aa2a3e9a155df291d613773f61879f465613e3bb291e09c492577effc',
    (MAIN, 'archive/legacy_workspace/candidate_data.json'):
        '3928c7e56f612e1aa44228ba4c20013e3cc2d9d84ba4b8ef60407cbff7496f53',
    (TB, IF + 'COUNTEREXAMPLE_S1.json'):
        '772b1c7dcd753c42384947075b1ca366569f2166560d29c5fa8d1f154abc9b14',
    (TB, IF + 'CHECKS_STAGE2.json'):
        'e41235f9575a59e42e6d6b5300e78fb56303c471ec64f20449f8066517467345',
    (TB, 'teams/team-b/runs/20260924-07/iface-adv/AUDIT_CHECKS.json'):
        'c3de57e6b985ed24ecaeeb71b0a0a2fab270af07d83207f6d479c7bc62dfa2b7',
}
WORK_PINS = {   # untracked stage-2b files under review
    IF + 'CHECKS_2b.json': '3cbe310a6adb1585bd7c367e2aec0d7b9005c54dcf90038daa19480a90e309ff',
    IF + 'AVAILABILITY_v2.tex': '71a4c636eca741e966f26fc3da725da714cb24e74273ca0c7628e2680f941713',
    IF + 'INTERFACE_v3.tex': '7d3bfbd50c2ffab5d2eb36585a03d677ca205c329f5dcc4276d8cab10740d832',
}

S = F(3937, 4000)
V = F(11689, 2500)
D = V - 4 * S
HALF = F(1, 2)
A0 = (D + S) / 2


def need(cond, msg):
    if not cond:
        raise RuntimeError('CHECK FAILED: ' + msg)


def git_blob(commit, path):
    r = subprocess.run(['git', '-C', str(ROOT), 'show', commit + ':' + path], capture_output=True)
    need(r.returncode == 0, 'git show ' + path)
    need(hashlib.sha256(r.stdout).hexdigest() == GIT_PINS[(commit, path)], 'sha256 of ' + path)
    return r.stdout


def work_blob(rel):
    b = (ROOT / rel).read_bytes()
    need(hashlib.sha256(b).hexdigest() == WORK_PINS[rel], 'sha256 of working file ' + rel)
    return b


# ------------------------------------------------------------ p + q*sqrt(2)
def sgn2(p, q):
    if p >= 0 and q >= 0:
        return 0 if (p == 0 and q == 0) else 1
    if p <= 0 and q <= 0:
        return -1
    a, b = p * p, 2 * q * q          # never equal for rational (p, q) != 0 of mixed sign
    if p > 0:
        return 1 if a > b else -1
    return 1 if b > a else -1


def floor2(p, q):
    est = math.floor(float(p) + float(q) * math.sqrt(2))
    hits = [m for m in range(est - 3, est + 4) if sgn2(p - m, q) >= 0 and sgn2(p - m - 1, q) < 0]
    need(len(hits) == 1, 'exact floor')
    return hits[0]


def fl(x):
    return float(x[0]) + float(x[1]) * math.sqrt(2)


def phi(t):
    """lower chord bound min(1, sqrt2 - 2|t|) for |t| < 1/2, else 0; exact (p, q)."""
    t = abs(t)
    if t >= HALF:
        return (F(0), F(0))
    if (1 + 2 * t) ** 2 <= 2:
        return (F(1), F(0))
    return (-2 * t, F(1))


# ------------------------------------------------------------ squares
def load(blob):
    d = json.loads(blob)
    sq = d['squares']
    C, U = {}, {}
    for pos, q in enumerate(sq):
        i = q.get('index', pos)
        C[i] = (F(q['x']), F(q['y']))
        U[i] = (F(q['cos']), F(q['sin']))
        need(U[i][0] ** 2 + U[i][1] ** 2 == 1, 'rational unit frame %d' % i)
    return F(d['L']), C, U, d


def rot(u, q):
    c, s = u
    for _ in range(q % 4):
        c, s = -s, c
    return (c, s)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def h(u, n):
    """support half-width of the unit square with frame u in unit direction n."""
    return (abs(dot(n, u)) + abs(dot(n, rot(u, 1)))) / 2


def disjoint(ci, ui, cj, uj):
    dv = (cj[0] - ci[0], cj[1] - ci[1])
    for n in (ui, rot(ui, 1), uj, rot(uj, 1)):
        if abs(dot(n, dv)) >= h(ui, n) + h(uj, n):
            return True
    return False


def contained(c, u, L):
    hx, hy = h(u, (F(1), F(0))), h(u, (F(0), F(1)))
    return c[0] - hx >= 0 and c[0] + hx <= L and c[1] - hy >= 0 and c[1] + hy <= L


def tilt_class(u):
    m = min(abs(u[0]), abs(u[1]))
    if m == 0:
        return 'near'            # tilt exactly 0 mod pi/2
    if m > F(1, 64):             # sin t = m > 1/64 >= sin(1/64)
        return 'exc'
    raise RuntimeError('CHECK FAILED: ambiguous tilt class')


def swap(c, u):
    """reflection in the diagonal: rows become columns; frame (c, s) -> (s, c)."""
    return (c[1], c[0]), (u[1], u[0])


def chord(c, u, X):
    """exact length of {x = X} meet Q(c, u) by slab intersection (closed)."""
    delta = X - c[0]
    lo, hi = None, None
    for n in (u, rot(u, 1)):
        # |delta*n_x + tau*n_y| <= 1/2
        a, b = delta * n[0], n[1]
        if b == 0:
            if abs(a) > HALF:
                return F(0)
            continue
        e1, e2 = (-HALF - a) / b, (HALF - a) / b
        e1, e2 = min(e1, e2), max(e1, e2)
        lo = e1 if lo is None else max(lo, e1)
        hi = e2 if hi is None else min(hi, e2)
    need(lo is not None, 'chord: degenerate frame')
    return max(F(0), hi - lo)


# ------------------------------------------------------------ capacity projection
def loads(xs, a):
    out = []
    for k in range(4):
        X = a + k * S
        p, q = F(0), F(0)
        for x in xs:
            t = phi(x - X)
            p, q = p + t[0], q + t[1]
        out.append((p, q))
    return out


def kappa(Lc, E):
    return min(4, floor2(Lc - E[0], -E[1]))


def ucf1_lines(xs, a):
    good = []
    for k in range(4):
        X = a + k * S
        if sum(1 for x in xs if abs(x - X) <= F(3693, 10000)) == 0 and \
                sum(1 for x in xs if abs(x - X) < HALF) <= 1:
            good.append(k)
    return good


def main():
    out = {'checker': 'iface-2b-check (non-author)', 'arithmetic': 'exact Fractions and p+q*sqrt2 sign tests; own code',
           'git_inputs': {c[:8] + ':' + p: s for (c, p), s in sorted(GIT_PINS.items())},
           'work_inputs': dict(sorted(WORK_PINS.items()))}

    # ---------------------------------------------------------- 1 inputs, E1V legality
    Le, Ce, Ue, _ = load(git_blob(MAIN, 'research/master/spatial-structure-20260924/inputs/e1v.json'))
    Lw, Cw, Uw, dw = load(git_blob(MAIN, 'research/master/joint-model-20260924/WITNESS_SIMPLE.json'))
    Lc, Cc, Uc, dc = load(git_blob(MAIN, 'research/master/centre-stars-20260924/RELAXATION_WITNESS_SIMPLE.json'))
    need(Le == V and Lw == F(2337, 500) and Lc == F(46743, 10000), 'container sides')
    need(all(Ue[i] == Uw[i] == Uc[i] for i in range(17)), 'common frames u* (E1V, both witnesses)')
    for i, j in combinations(range(17), 2):
        need(disjoint(Ce[i], Ue[i], Ce[j], Ue[j]), 'E1V pair %d-%d' % (i, j))
    need(all(contained(Ce[i], Ue[i], V) for i in range(17)), 'E1V contained in [0,V]^2')
    near = [i for i in range(17) if tilt_class(Ue[i]) == 'near']
    exc = [i for i in range(17) if tilt_class(Ue[i]) == 'exc']
    need(near == [1, 2, 6, 9, 10, 11, 12, 14, 15, 16] and exc == [0, 3, 4, 5, 7, 8, 13], 'E1V classes')
    need(dw['near_indices'] == near and dc['near_indices'] == near, 'witness designated sets')
    out['E1V'] = {'legal_136_pairs': True, 'contained': True, 'designated': near, 'exceptional': exc}

    # ---------------------------------------------------------- 2 Prop 7.1 on E1V (Example 7.4(ii))
    res = {}
    for axis in (0, 1):
        if axis == 0:
            CC = {i: (Ce[i], Ue[i]) for i in range(17)}
        else:
            CC = {i: swap(Ce[i], Ue[i]) for i in range(17)}
        phases = [D + (S - D) * F(j, 41) for j in range(1, 41)] + [F(19, 20)]
        phases.append(F(3789, 4000) if axis == 0 else F(2989, 4000))
        slacks, tight_hist, kap_hist, n_hist, slack2 = set(), {}, {}, {}, []
        min_line = None
        for a in phases:
            need(D < a < S, 'phase in (d,s)')
            for k in range(-1, 6):
                X = a + k * S
                for i in near:
                    need(X != CC[i][0][0] - S / 2 and X != CC[i][0][0] + S / 2, 'generic phase')
            xs = [CC[j][0][0] for j in exc]
            E = loads(xs, a)
            kap = [kappa(V, e) for e in E]
            n = []
            for k in range(4):
                X = a + k * S
                owners = [i for i in near if CC[i][0][0] - S / 2 < X < CC[i][0][0] + S / 2]
                n.append(len(owners))
                # actual chords (slab intersection): owners >= 1, band members >= phi, total <= V
                tot = F(0)
                for i in range(17):
                    ch = chord(CC[i][0], CC[i][1], X)
                    tot += ch
                    if i in owners:
                        need(ch >= 1, 'owner chord >= 1')
                    if i in exc and abs(CC[i][0][0] - X) < HALF:
                        lb = phi(CC[i][0][0] - X)
                        need(sgn2(ch - lb[0], -lb[1]) >= 0, 'exceptional chord >= phi')
                        need(ch > 0, 'band member meets line')
                need(tot <= V, 'line chord budget on legal E1V')
                sl = (V - n[k] - E[k][0], -E[k][1])
                need(sgn2(*sl) >= 0, 'n_k + E_k <= V')
                if min_line is None or sgn2(sl[0] - min_line[0], sl[1] - min_line[1]) < 0:
                    min_line = sl
            need(sum(n) == 10 and max(n) <= 4, 'lattice counting')
            need(all(0 <= n[k] <= kap[k] for k in range(4)), 'n_k <= kappa_k')
            need(min(kap) >= 0 and sum(kap) >= 10, 'Prop 7.1 holds on E1V')
            slacks.add(sum(kap) - 10)
            if sum(kap) - 10 == 2:
                slack2.append(str(a))
            t = sum(1 for k in range(4) if n[k] == kap[k])
            tight_hist[t] = tight_hist.get(t, 0) + 1
            kap_hist[str(kap)] = kap_hist.get(str(kap), 0) + 1
            n_hist[str(n)] = n_hist.get(str(n), 0) + 1
        res['x' if axis == 0 else 'y'] = {
            'phases': len(phases), 'sum_kappa_minus_10_values': sorted(slacks),
            'slack_2_phases': len(slack2), 'slack_2_phase_list': slack2,
            'lines_with_n_eq_kappa_histogram': {str(k): v for k, v in sorted(tight_hist.items())},
            'kappa_patterns': dict(sorted(kap_hist.items())), 'n_patterns': dict(sorted(n_hist.items())),
            'min_line_slack_V_minus_n_minus_E': [str(min_line[0]), str(min_line[1])],
            'min_line_slack_float': round(fl(min_line), 6)}
    # DEFECT D1 of the producer text: 'sum kappa - 10 equals exactly 1 at every sampled phase' is false.
    # The minimum is 1 (both axes); at 9 of the 42 column phases the slack is 2 (kappa = (4,3,2,3)).
    need(res['x']['sum_kappa_minus_10_values'] == [1, 2] and res['y']['sum_kappa_minus_10_values'] == [1],
         'E1V slack values at the 84 producer phases: x in {1,2}, y = 1')
    need(res['x']['slack_2_phases'] == 9 and res['y']['slack_2_phases'] == 0, 'nine column phases at slack 2')
    # 2b: extra exact tests of Prop 7.1 on E1V beyond the producer's sample:
    #  (a) every NON-generic phase in (d,s) (core endpoint on the lattice; part (ii) of the proof)
    #  (b) a denser grid of 400 phases per axis (sampled statement only)
    extra = {}
    for axis in (0, 1):
        xs_near = [Ce[i][axis] for i in near]
        xs = [Ce[j][axis] for j in exc]
        nongen = sorted({x + e - k * S for x in xs_near for e in (-S / 2, S / 2) for k in range(-1, 6)
                         if D < x + e - k * S < S})
        vals_ng = set()
        for a in nongen:
            kap = [kappa(V, e) for e in loads(xs, a)]
            need(min(kap) >= 0 and sum(kap) >= 10, 'Prop 7.1 at a non-generic phase of E1V')
            vals_ng.add(sum(kap) - 10)
        vals_dense = set()
        for j in range(1, 401):
            a = D + (S - D) * F(j, 401)
            kap = [kappa(V, e) for e in loads(xs, a)]
            need(min(kap) >= 0 and sum(kap) >= 10, 'Prop 7.1 on dense grid')
            vals_dense.add(sum(kap) - 10)
        extra['x' if axis == 0 else 'y'] = {'nongeneric_phases': len(nongen),
                                            'nongeneric_sum_kappa_minus_10': sorted(vals_ng),
                                            'dense400_sum_kappa_minus_10': sorted(vals_dense)}
    out['prop71_E1V_extra'] = extra
    out['prop71_E1V_84_phases'] = res

    # ---------------------------------------------------------- 3 model witnesses (Example 7.4(iii))
    resw = {}
    for name, L, C, U in (('joint_witness', Lw, Cw, Uw), ('ceiling_witness', Lc, Cc, Uc)):
        r = {}
        for axis in (0, 1):
            vals = set()
            for j in range(1, 41):
                a = D + (S - D) * F(j, 41)
                kap = [kappa(L, e) for e in loads([C[q][axis] for q in exc], a)]
                need(min(kap) >= 0, 'witness kappa >= 0')
                vals.add(sum(kap) - 10)
            r['x' if axis == 0 else 'y'] = sorted(vals)
            need(min(vals) == 1, 'witness min slack 1 (%s)' % name)
        resw[name] = r
    out['prop71_witnesses_40_phases_sum_kappa_minus_10'] = resw

    # ---------------------------------------------------------- 4 Example 7.4(i), A = 10 non-vacuity
    xs10 = [A0, A0, A0 + S, A0 + S, A0 + 2 * S, A0 + 2 * S, A0 + 3 * S]
    need(A0 == F(34457, 40000), 'a0')
    need(all(HALF <= x <= V - HALF for x in xs10), 'seven centres in [1/2, V-1/2]')
    ex10 = {}
    for a in (A0, A0 - F(1, 100000), A0 + F(1, 100000)):
        E = loads(xs10, a)
        kap = [kappa(V, e) for e in E]
        need(kap == [2, 2, 2, 3] and sum(kap) == 9, 'Example 7.4(i) kappa (2,2,2,3) at %s' % a)
        ex10[str(a)] = {'E': [round(fl(e), 9) for e in E], 'kappa': kap}
    out['example74i_A10'] = ex10

    # ---------------------------------------------------------- 5 Prop 7.3 constants and example
    need(V - 4 == F(1689, 2500), 'V - 4')
    need(2 * 5000 ** 2 > 6689 ** 2, '2(sqrt2-1) > 1689/2500')
    need(F(1689, 2500) + F(3693, 5000) == F(7071, 5000) and 2 * 5000 ** 2 > 7071 ** 2, 'sqrt2 > 7071/5000')
    # the implication: kappa_k = 4 forces E_k <= V - 4, hence <= 1 band centre, at |t| > 3693/10000.
    # exact spot check of the depth threshold: phi at t = 3693/10000 exceeds V - 4
    pt = phi(F(3693, 10000))
    need(sgn2(pt[0] - F(1689, 2500), pt[1]) > 0, 'phi(d/2) > V - 4')
    p = A0 + S
    need(p == F(73827, 40000), 'p')
    xs13 = [p, p, p + S, p + S]
    need(all(HALF <= x <= V - HALF for x in xs13), 'four centres in [1/2, V-1/2]')
    need(min(xs13) - S > HALF, 'band 0 empty for every a < s (analytic)')
    for j in range(1, 200):
        a = D + (S - D) * F(j, 200)
        need(0 in ucf1_lines(xs13, a), 'UCF (1) at sampled phase via k = 0')
    E = loads(xs13, A0)
    kap = [kappa(V, e) for e in E]
    need(E == [(0, 0), (2, 0), (2, 0), (0, 0)] and kap == [4, 2, 2, 4] and sum(kap) == 12,
         'Prop 7.3 example kappa (4,2,2,4)')
    out['prop73'] = {'x': [str(x) for x in xs13], 'phase': str(A0), 'kappa': kap, 'ucf1_holds_all_phases': True}

    # ---------------------------------------------------------- 6 C1 transverse overlap / ordering
    Ls1, Cs1, Us1, _ = load(git_blob(TB, IF + 'COUNTEREXAMPLE_S1.json'))
    adv = json.loads(git_blob(TB, 'teams/team-b/runs/20260924-07/iface-adv/AUDIT_CHECKS.json'))
    Cd = {int(k): (F(v[0]), F(v[1])) for k, v in adv['drop_lp_rho_1_200_frames_exact']['4-16']['centres'].items()}
    Ud = {i: Ue[i] for i in Cd}
    st2 = json.loads(git_blob(TB, IF + 'CHECKS_STAGE2.json'))['notch_values']
    c2b = json.loads(work_blob(IF + 'CHECKS_2b.json'))
    configs = {'E1V': (Ce, Ue), 'joint_witness': (Cw, Uw), 'ceiling_witness': (Cc, Uc),
               'S1_counterexample': (Cs1, Us1), 'adversary_drop_4_16': (Cd, Ud)}
    notches = [('left_column_15_1_host_7', 15, 1, 1), ('top_row_1_10_host_7', 1, 10, 0),
               ('top_row_10_14_host_0', 10, 14, 0), ('bottom_row_9_12_host_13', 9, 12, 0)]
    n_inst = 0
    for name, (C, U) in configs.items():
        for key, o1, o2, trans_axis in notches:
            if o1 not in C or o2 not in C:
                continue
            need(tilt_class(U[o1]) == 'near' and tilt_class(U[o2]) == 'near', 'notch owners axis-parallel')
            # column notch: owners stacked (x overlap, o1 below o2); row notch: side by side
            ax_t = 0 if trans_axis == 1 else 1
            ax_o = 1 if trans_axis == 1 else 0
            need(abs(C[o1][ax_t] - C[o2][ax_t]) < 1, 'C1 positive transverse overlap %s %s' % (name, key))
            need(C[o1][ax_o] < C[o2][ax_o], 'C1 ordering %s %s' % (name, key))
            need(float(F(st2[name][key]['M2'])) == c2b['C1_notch_instances']['instances'][name][key]['M2_float'],
                 'C1 M2 unchanged vs CHECKS_STAGE2 (%s %s)' % (name, key))
            n_inst += 1
    need(n_inst == 14, '14 notch instances')
    out['C1'] = {'instances': n_inst, 'transverse_overlap_and_order_all': True}

    # ---------------------------------------------------------- 7 C3 distances, C2 overlaps
    c3 = {}
    for name, (C, U) in (('E1V', (Ce, Ue)), ('joint_witness', (Cw, Uw)), ('ceiling_witness', (Cc, Uc))):
        r = {}
        for own, t in ((15, 3), (16, 4)):
            dx, dy = C[t][0] - C[own][0], C[t][1] - C[own][1]
            need(U[own] == (1, 0) and abs(dx) > abs(dy), 'faces a vertical edge')
            line = abs(dx) - HALF
            need(line > HALF, 'C3 > 1/2')
            r['%d_from_edge_of_%d' % (t, own)] = round(float(line), 6)
            r['%d_dy_offset' % t] = round(float(abs(dy)), 6)
        c3[name] = r
    out['C3'] = c3
    ov = [[i, j] for i, j in combinations(range(17), 2) if not disjoint(Cc[i], Uc[i], Cc[j], Uc[j])]
    need(ov == [[0, 10], [0, 14], [1, 7], [3, 6], [3, 15], [4, 16], [7, 10], [7, 15], [9, 13], [12, 13]],
         'C2 ceiling witness overlaps')
    ovw = [[i, j] for i, j in combinations(range(17), 2) if not disjoint(Cw[i], Uw[i], Cw[j], Uw[j])]
    out['C2'] = {'ceiling_witness_overlapping_pairs': ov, 'joint_witness_overlapping_pairs': ovw}

    # ---------------------------------------------------------- 8 R2 caps
    I = [1, 3, 4, 7, 8, 11, 12, 13, 15, 16]

    def caps(C, U, i, j):
        dv = (C[j][0] - C[i][0], C[j][1] - C[i][1])
        return [q for q in range(4) if dot(rot(U[i], q), dv) >= 1 and abs(dot(rot(U[i], q + 1), dv)) < HALF]

    def edges(C, U):
        r = []
        for i, j in combinations(I, 2):
            dv = (C[j][0] - C[i][0], C[j][1] - C[i][1])
            if dot(dv, dv) < F(5, 4):
                r.append([[i, j], caps(C, U, i, j), caps(C, U, j, i)])
        return r
    ew, es = edges(Cw, Uw), edges(Cs1, Us1)
    text_list = [[[3, 8], [0], [2]], [[3, 13], [3], [1]], [[4, 8], [1], [3]], [[4, 13], [2], [0]],
                 [[7, 8], [3], [1]], [[11, 12], [2], [0]], [[11, 16], [1], [3]]]
    need(ew == es == text_list == adv['S1_counterexample_short_edges_and_caps'], 'R2 caps')
    for i, j in combinations(I, 2):
        need(disjoint(Cs1[i], Us1[i], Cs1[j], Us1[j]), 'S1 legal pair %d-%d' % (i, j))
    need(all(contained(Cs1[i], Us1[i], Ls1) for i in I), 'S1 contained')
    need(Ls1 < F(2337, 500), 'S1 L < 2337/500')
    out['R2'] = {'short_edges_caps': es, 'S1_legal_10_squares': True, 'S1_L_float': round(float(Ls1), 7)}

    # ---------------------------------------------------------- 9 closure counterexample
    cA, uA = (HALF, HALF), (F(1), F(0))
    cB, uB = (F(19, 14), F(19, 14)), (F(3, 5), F(4, 5))
    Lb = F(72, 35)
    need(disjoint(cA, uA, cB, uB) and contained(cA, uA, Lb) and contained(cB, uB, Lb), 'closure example legal')
    dv = (cB[0] - cA[0], cB[1] - cA[1])

    def gap(n, cb=cB):
        return abs(dot(n, (cb[0] - cA[0], cb[1] - cA[1]))) - h(uA, n) - h(uB, n)
    others = [rot(uA, 1), rot(uA, 2), rot(uA, 3), uB, rot(uB, 1), rot(uB, 2), rot(uB, 3)]
    need(gap(uA) == F(-12, 35), 'designated gap -12/35')
    need(gap(uB) == 0 and all(gap(n) < 0 for n in others if n not in (uB, rot(uB, 2))), 'only (3/5,4/5) at 0')
    # pair (A,B) with normal e_x: h_A + h_B; left wall on A: h_A; right wall on B: h_B
    Phi = h(uA, uA) + h(uB, uA) + h(uA, uA) + h(uB, uA)
    need(Phi == F(12, 5) and Lb < Phi, 'Phi = 12/5 > 72/35')
    need(Lb - Phi == gap(uA) + (cA[0] - h(uA, uA)) + (Lb - cB[0] - h(uB, uA)), 'stress identity')
    tt = F(1, 10 ** 6)
    cBt = (cB[0] - tt * uB[0], cB[1] - tt * uB[1])
    need(all(gap(n, cBt) < 0 for n in others), 'nearby point in open D')
    out['closure_counterexample'] = {'legal': True, 'Phi': '12/5', 'L': '72/35', 'boundary_of_D': True}
    _ = dv

    # ---------------------------------------------------------- 10 R3a measurement (not a certificate)
    rec = json.loads(git_blob(MAIN, 'archive/legacy_workspace/candidate_data.json'))
    dev = {}
    for q in rec['squares']:
        i = q['i']
        w = (F(q['cos']), F(q['sin']))
        best = max(range(4), key=lambda r: dot(Ue[i], rot(w, r)))
        wr = rot(w, best)
        cross = Ue[i][0] * wr[1] - Ue[i][1] * wr[0]
        dev[i] = abs(float(cross)) / math.sqrt(float(dot(wr, wr)))
        if i in near:
            need(w in ((1, 0), (0, 1), (-1, 0), (0, -1)), 'E1 record axis-parallel frame exact')
    phi_star = F(adv['Phi_star'])
    diff = float(phi_star - F(rec['L']))
    need(diff > 0, 'Phi* > U(record)')
    out['R3a_measurement'] = {'max_near_axis': max(dev[i] for i in near),
                              'cluster_0_3_4_5_8_13': float('%.3e' % max(dev[i] for i in (0, 3, 4, 5, 8, 13))),
                              'square_7': float('%.3e' % dev[7]),
                              'Phi_star_minus_U_record': float('%.4e' % diff),
                              'Phi_star_source': 'iface-adv AUDIT_CHECKS.json at 61e946bb'}

    # ---------------------------------------------------------- 11 producer outputs agree
    p61 = c2b['prop61_E1V']
    prod_slack2 = [r['phase'] for r in p61['x']['phases'] if sum(r['caps']) - 10 == 2]
    need(prod_slack2 == res['x']['slack_2_phase_list'], "producer's own CHECKS_2b.json records the same slack-2 phases")
    need(all(sum(r['caps']) - 10 == 1 for r in p61['y']['phases']), 'producer rows slack 1')
    for ax in ('x', 'y'):
        need(p61[ax]['min_sum_caps_minus_A'] == 1, 'producer slack 1 (%s)' % ax)
        need(abs(p61[ax]['min_line_slack_V_minus_n_minus_E_float'] - res[ax]['min_line_slack_float']) < 1e-6,
             'producer min line slack (%s)' % ax)
    need(c2b['C2_ceiling_witness_overlapping_pairs'] == ov, 'producer C2 list')
    need(c2b['R2_short_edges_and_unique_caps'] == es, 'producer R2 list')
    need(c2b['prop61_nonvacuous_A10']['caps'] == [2, 2, 2, 3], 'producer Example 7.4(i)')
    need(c2b['prop63_strictly_stronger_than_UCF_1_at_A13']['caps'] == [4, 2, 2, 4], 'producer Prop 7.3')
    for name in c3:
        need(abs(c2b['C3_fence_edge_distances'][name]['owner_15_square_3'] - c3[name]['3_from_edge_of_15']) < 1e-6
             and abs(c2b['C3_fence_edge_distances'][name]['owner_16_square_4'] - c3[name]['4_from_edge_of_16']) < 1e-6,
             'producer C3 values')
    need(c2b['R3a_E1_record_frames_vs_u_star']['square_7_float'] == out['R3a_measurement']['square_7'], 'R3a sq 7')
    tex = work_blob(IF + 'AVAILABILITY_v2.tex').decode('utf-8')
    for frag in ('73827/40000', '34457/40000', '0.1658', '0.0858', '(2,2,2,3)', '(4,2,2,4)', '2\\cdot5000^2>6689^2'):
        need(frag in tex, 'AVAILABILITY_v2 contains ' + frag)
    tex3 = work_blob(IF + 'INTERFACE_v3.tex').decode('utf-8')
    for frag in ('rem:slice', 'rem:closure', '4.03\\times10^{-13}', '1.16\\times10^{-13}'):
        need(frag in tex3, 'INTERFACE_v3 contains ' + frag)
    out['producer_outputs_consistent'] = True

    (HERE / 'CHECK_RESULTS.json').write_text(json.dumps(out, indent=1, sort_keys=True) + '\n',
                                             encoding='utf-8', newline='\n')
    print('PASS: iface-2b-check exact controls (Prop 7.1 on E1V 84 phases incl. slab chords; witnesses; '
          'Example 7.4(i); Prop 7.3; C1 %d instances; C2; C3; R2; closure; R3a measurement)' % n_inst)


if __name__ == '__main__':
    main()
