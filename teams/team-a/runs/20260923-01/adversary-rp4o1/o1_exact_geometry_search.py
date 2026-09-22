"""Exact-geometry counterexample attempts against Steps 4-5 of Theorem O1
(TEAM-A-R01-RP4O1 @ dc6dba0) and the coarse-vs-refined abstraction test.

Auditor: adversary-rp4o1 (non-author), run 20260923-01.  Own code only.
Label: COMPUTED (exact rational arithmetic on SAMPLED configurations).  These
are counterexample attempts, not a proof; the proof is analytic (audit text).

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/adversary-rp4o1/o1_exact_geometry_search.py
Writes o1_exact_geometry_search.json; last line must be
  EXACT SEARCH: 0 violations

Squares are realised with rational rotations (cos, sin) = ((1-m^2), 2m)/(1+m^2),
0 <= m < tan(pi/8), so cos >= sin >= 0 and the unsigned tilt is 2 arctan m.
Tilt classes are decided with certified enclosures of w(delta), w(beta):
type A iff cos+sin <= w_lo(delta); type T iff w_hi(delta) < cos+sin <= w_lo(beta).
Open interior chords on the vertical line x = X are computed exactly from the
polygon (no chord formula is used for the verdict).
"""
from fractions import Fraction as Fr
import json, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path.insert(0, HERE)
import o1_kernel as K
from o1_kernel import V, ell, e_fn

C, F = K.parse_tables(ROOT)
RNG = random.Random(20260923)
M_DEN = 10 ** 12


def rot(m):
    d = 1 + m * m
    return (1 - m * m) / d, 2 * m / d


def width(m):
    c, s = rot(m)
    return c + s


def verts(px, py, m):
    c, s = rot(m)
    h = Fr(1, 2)
    return [(px + c * u - s * v, py + s * u + c * v) for u, v in ((h, h), (-h, h), (-h, -h), (h, -h))]


def vchord(P, X):
    xs = [p[0] for p in P]
    if not (min(xs) < X < max(xs)):
        return Fr(0)
    ys = []
    for i in range(4):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % 4]
        if x1 != x2 and (x1 - X) * (x2 - X) <= 0:
            ys.append(y1 + (X - x1) * (y2 - y1) / (x2 - x1))
    return max(ys) - min(ys)


def max_k(cond):
    """largest integer k in [0, 0.41*M_DEN] with cond(Fr(k, M_DEN)) (cond monotone)."""
    lo, hi = 0, int(Fr(41, 100) * M_DEN)
    assert cond(Fr(lo, M_DEN))
    if cond(Fr(hi, M_DEN)):
        return hi
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if cond(Fr(mid, M_DEN)):
            lo = mid
        else:
            hi = mid
    return lo


def run_row(name, r, n_a=300, n_t=150):
    wd = K.w_enclosure(*r['delta']); wb = K.w_enclosure(*r['beta'])
    H, b, S, E, Z = r['H'], r['b'], r['S'], r['E'], r['Z']
    R = V - 4 * H
    kA = max_k(lambda m: width(m) <= wd[0])          # A: m in [0, kA]
    kT_lo = max_k(lambda m: width(m) <= wd[1]) + 1   # T: m in [kT_lo, kT_hi]
    kT_hi = max_k(lambda m: width(m) <= wb[0])
    assert width(Fr(kT_lo, M_DEN)) > wd[1] and width(Fr(kT_hi, M_DEN)) <= wb[0]
    L1 = V - 1 + E - 3 * S; L2 = V - 1 - Fr(5, 2) * b - Z - S
    U1 = S; U2 = 1 + Fr(5, 2) * b + Z - 3 * S; U3 = (V - 3 * S) / 2
    lo, hi = max(L1, L2), min(U1, U2, U3)
    P1m, P1p = 1 + b / 2, V - 1 - Fr(5, 2) * b
    pins = {k: (1 + Fr(2 * k - 1, 2) * b, V - 1 - Fr(7 - 2 * k, 2) * b) for k in (1, 2, 3)}
    stats = {'row': name, 'A_samples_containing_q0': 0, 'violations': [],
             'min_margin_omega_minus_(V-q3)': None, 'analytic_lower_bound_c-L1_at_that_phase': None,
             'min_chord_at_V-q3_minus_H_(A)': None, 'min_T_chord_at_V-q3_minus_R': None,
             'min_pinned_chord_minus_R_on_q1..q3': None}

    def upd(key, val):
        if stats[key] is None or val < Fr(stats[key]):
            stats[key] = str(val)

    for f in (Fr(1, 10 ** 9), Fr(1, 2), 1 - Fr(1, 10 ** 9)):
        c = lo + (hi - lo) * f
        q = [c + j * S for j in range(4)]
        X = V - q[3]
        # ---- Step 5: A squares whose K_H contains q0 must contain V-q3 (chord >= H there)
        for i in range(n_a):
            mode = i % 4
            m = Fr(kA, M_DEN) if mode in (0, 1) else Fr(RNG.randint(0, kA), M_DEN)
            w = width(m)
            l = ell(H, w)
            if mode in (0, 2):
                px = w / 2                                    # touching the left wall
            else:
                top = min(V - w / 2, c + l / 2)
                px = w / 2 + (top - w / 2) * Fr(RNG.randint(0, 10 ** 6), 10 ** 6)
            alpha, omega = px - l / 2, px + l / 2
            P = verts(px, V / 2, m)
            if alpha < c < omega:
                stats['A_samples_containing_q0'] += 1
                ch0 = vchord(P, c); chX = vchord(P, X)
                if ch0 < H:
                    stats['violations'].append(('lem:chord at q0', name, str(f), str(m), str(px)))
                if not (alpha < X < omega):
                    stats['violations'].append(('Step5 containment', name, str(f), str(m), str(px)))
                if chX < H:
                    stats['violations'].append(('Step5 chord>=H at V-q3', name, str(f), str(m), str(px)))
                upd('min_margin_omega_minus_(V-q3)', omega - X)
                upd('min_chord_at_V-q3_minus_H_(A)', chX - H)
        stats['analytic_lower_bound_c-L1_at_that_phase'] = str(lo + (hi - lo) * Fr(1, 10 ** 9) - L1)
        # ---- Step 4: position-2 T square with p2 in [P1-,P1+] has chord > R on x = V-q3
        for i in range(n_t):
            mode = i % 3
            m = Fr(kT_hi, M_DEN) if mode == 0 else Fr(RNG.randint(kT_lo, kT_hi), M_DEN)
            choice = i % 5
            p2 = P1m if choice == 0 else P1p if choice == 1 else P1m + (P1p - P1m) * Fr(RNG.randint(0, 10 ** 6), 10 ** 6)
            ch = vchord(verts(p2, V / 2, m), X)
            if not ch > R:
                stats['violations'].append(('Step4 chord>R at V-q3', name, str(f), str(m), str(p2)))
            upd('min_T_chord_at_V-q3_minus_R', ch - R)
            # pinned chords of thm:main on q_k, for p_{k+1} in [P_k^-, P_k^+]
            for k in (1, 2, 3):
                pk = pins[k][0] if choice == 0 else pins[k][1] if choice == 1 else pins[k][0] + (pins[k][1] - pins[k][0]) * Fr(RNG.randint(0, 10 ** 6), 10 ** 6)
                chk = vchord(verts(pk, V / 2, m), q[k])
                if not chk > R:
                    stats['violations'].append((f'pin chord>R on q{k}', name, str(f), str(m), str(pk)))
                upd('min_pinned_chord_minus_R_on_q1..q3', chk - R)
    return stats


def coarse_vs_refined():
    """Coarse abstraction (thm:main's interval data only: left end in [0,V-1+E],
    length >= S): 13 intervals with counts (n0,n1,n2,n3) = (4,3,3,3) and
    n(V-q3) = 0 from the q0-intervals -> the coarse abstraction does NOT force
    n0 <= 3.  Refined data (centre p >= w/2, length ell_H(w), 1<=w<=w(delta))
    forces omega >= 1-e_H(w) >= 1-E > V-q3, killing the witness: the interval
    (0,S) is not realisable because it would need p = w/2 and ell_H(w) = w,
    i.e. w = 1 and S = 1."""
    out = {}
    for name in ('C1', 'C12'):
        r = C[name]
        H, b, S, E, Z = r['H'], r['b'], r['S'], r['E'], r['Z']
        L1 = V - 1 + E - 3 * S; L2 = V - 1 - Fr(5, 2) * b - Z - S
        lo, hi = max(L1, L2), min(S, 1 + Fr(5, 2) * b + Z - 3 * S, (V - 3 * S) / 2)
        c = (lo + hi) / 2
        q = [c + j * S for j in range(4)]
        X = V - q[3]
        ivs = [(Fr(0), S)] * 4 + [(q[k] - S / 2, q[k] + S / 2) for k in (1, 2, 3) for _ in range(3)]
        coarse_ok = all(0 <= a_ <= V - 1 + E and b_ - a_ >= S and b_ <= V for a_, b_ in ivs)
        n = [sum(1 for a_, b_ in ivs if a_ < qq < b_) for qq in q]
        nX = sum(1 for a_, b_ in ivs if a_ < X < b_)
        # realisability of (0,S): p - ell/2 = 0 with p >= w/2 >= ell/2 forces p = w/2, ell = w, w = 1, ell = 1 != S
        out[name] = {'coarse_constraints_hold': coarse_ok, 'counts_(n0..n3)': n, 'n(V-q3)': nX,
                     'S': str(S), 'V-q3': str(X), '1-E': str(1 - E),
                     'interval_(0,S)_realisable': S == 1}
    return out


if __name__ == '__main__':
    rows = [run_row(n, r) for n, r in C.items()]
    cvr = coarse_vs_refined()
    nviol = sum(len(s_['violations']) for s_ in rows)
    for s_ in rows:
        print(s_['row'], 'A-on-q0 samples', s_['A_samples_containing_q0'], 'viol', len(s_['violations']),
              'min omega-(V-q3)', f"{float(Fr(s_['min_margin_omega_minus_(V-q3)'])):.3e}",
              'min T chord-R', f"{float(Fr(s_['min_T_chord_at_V-q3_minus_R'])):.3e}")
    print('coarse vs refined:', {k: (v['coarse_constraints_hold'], v['counts_(n0..n3)'], v['n(V-q3)'], v['interval_(0,S)_realisable']) for k, v in cvr.items()})
    json.dump({'label': 'COMPUTED (exact arithmetic, sampled configurations; not a proof)',
               'seed': 20260923, 'rows': rows, 'coarse_vs_refined': cvr, 'total_violations': nviol},
              open(os.path.join(HERE, 'o1_exact_geometry_search.json'), 'w'), indent=1)
    print(f'EXACT SEARCH: {nviol} violations')
