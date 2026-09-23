"""Item 2 (+ item 4 numerically): exact-rational GEOMETRY SAMPLING.

Label: COMPUTED (finite exact samples). It never replaces the analytic proof.
Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/cm9-audit-replay/check_geometry.py
"""
import json, sys
from fractions import Fraction as F
from itertools import product
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kernel import (constants, rot, width_of, square, chord_x, chord_y,
                    chord_profile, unsigned_cs, m_for_width, tilt_le_9deg)

K = constants()
V, W, b, q, G, w0, D, T, B, E = (K[x] for x in
    ('V', 'W', 'b', 'q', 'G', 'w0', 'D', 'T', 'B', 'E'))


def l1(w):
    return w - (w * w - 1)


def h(d):
    return (W - 2 * d) / T

# --------------------------------------------------------------------------
# Rotation catalogue (half-angle tangents), biased to the extremes.
# --------------------------------------------------------------------------
m_W = m_for_width(W, below=True)          # width just below W
m_w0 = m_for_width(w0, below=False)       # width just above w0
# largest dyadic-bisected m with certified tilt <= 9 degrees
lo, hi = F(0), F(1, 10)
assert tilt_le_9deg(lo) and not tilt_le_9deg(hi)
for _ in range(50):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if tilt_le_9deg(mid) else (lo, mid)
m_9 = lo
assert tilt_le_9deg(m_9) and width_of(*rot(m_9)) < W
assert width_of(*rot(m_W)) <= W and width_of(*rot(m_w0)) >= w0

M_ALL = [F(0), F(1, 10**4), F(1, 128), F(1, 64), F(1, 32), F(3, 80),
         m_w0, (m_w0 + m_9) / 2, m_9, m_W]
M_PIN = [m for m in M_ALL if w0 <= width_of(*rot(m)) <= W]
M_PIN += [(m_w0 + m_W) / 2, m_w0 + (m_W - m_w0) / 10, m_W - (m_W - m_w0) / 10]


def rotations(m):
    """Both signs, and the complementary rotation (90deg - t) which is the
    same square family with axes exchanged."""
    c, s = rot(m)
    out = [(c, s), (c, -s)]
    if m != 0:
        mc = (1 - m) / (1 + m)
        c2, s2 = rot(mc)
        out += [(c2, s2), (c2, -s2)]
    return out

# --------------------------------------------------------------------------
# Actual exact chains (five squares, disjoint open box projections on x).
# --------------------------------------------------------------------------

def build_chains():
    chains = []
    end_ms = [F(0), m_9, m_W]
    int_ms = [m_W, m_9, (m_9 + m_W) / 2]
    for e1, e5 in product(end_ms, repeat=2):
        for i2, i4 in product(int_ms, repeat=2):
            ws = {}
            w1, w5 = width_of(*rot(e1)), width_of(*rot(e5))
            w2, w4 = width_of(*rot(i2)), width_of(*rot(i4))
            b1, b2, b4, b5 = 1 / w1, 1 / w2, 1 / w4, 1 / w5
            room = V - (w1 + b1) / 2 - (w5 + b5) / 2 - b2 - b4  # max b3
            if room < b:     # third interior square cannot have width <= W
                continue
            # tightest third square: width just above 1/room (its box = room-)
            m3_list = [m_W]
            if 1 / room <= W:
                m3_list.append(m_for_width(max(1 / room, F(1)), below=False))
            for i3 in m3_list:
                w3 = width_of(*rot(i3)); b3 = 1 / w3
                ms = [e1, i2, i3, i4, e5]
                wl = [w1, w2, w3, w4, w5]; bl = [1 / x for x in wl]
                need = (w1 + b1) / 2 + b2 + b3 + b4 + (w5 + b5) / 2
                slack = V - need
                if slack < 0:
                    continue
                # distribute slack over 6 places: walls + 4 gaps
                dists = [[slack if j == k else F(0) for j in range(6)] for k in range(6)]
                dists.append([slack / 6] * 6)
                for dist in dists:
                    c = [w1 / 2 + dist[0]]
                    for i in range(4):
                        c.append(c[-1] + (bl[i] + bl[i + 1]) / 2 + dist[i + 1])
                    assert c[4] + w5 / 2 <= V
                    chains.append((ms, c))
    return chains


def chain_checks(ms, c, stats):
    wl = [width_of(*rot(m)) for m in ms]; bl = [1 / x for x in wl]
    # open box projections pairwise disjoint (actual chain)
    for i in range(4):
        assert c[i] + bl[i] / 2 <= c[i + 1] - bl[i + 1] / 2
    assert c[0] - wl[0] / 2 >= 0 and c[4] + wl[4] / 2 <= V
    assert all(x <= W for x in wl)
    u = c[1:4]
    # consequences asserted by the proof, checked on the actual chain
    assert all(wl[k] >= w0 for k in (1, 2, 3)), 'pinned width >= w0'
    for k in (1, 2, 3):
        assert 1 + F(2 * k - 1, 2) * b <= u[k - 1] <= V - 1 - F(7 - 2 * k, 2) * b
    g1, g2 = u[1] - u[0], u[2] - u[1]
    assert b <= g1 <= G and b <= g2 <= G and g1 + g2 <= V - 2 - b
    P = [q, (u[0] + u[1]) / 2, (u[1] + u[2]) / 2, V - q]
    assert P[0] < P[1] < P[2] < P[3]
    gaps = [P[i + 1] - P[i] for i in range(3)]
    assert all(0 < x < q for x in gaps)
    stats['max_probe_gap_minus_q'] = max(stats.get('max_probe_gap_minus_q', -9),
                                         max(gaps) - q)
    offs = [u[0] - P[0], P[1] - u[0], u[1] - P[1], P[2] - u[1], u[2] - P[2], P[3] - u[2]]
    assert offs[1] == g1 / 2 == offs[2] and offs[3] == g2 / 2 == offs[4]
    assert all(b / 2 <= d <= D for d in offs)
    assert sum(offs) == V - 2 * q                  # six-offset cancellation
    # actual chords of the SAME three squares, both orientation signs
    tot_min = None
    for sgn in (1, -1):
        tot = F(0)
        pairs = [(1, P[0]), (1, P[1]), (2, P[1]), (2, P[2]), (3, P[2]), (3, P[3])]
        for (k, x), d in zip(pairs, offs):
            cc, ss = rot(ms[k]); Q = square(c[k], F(0), cc, sgn * ss)
            ch = chord_x(Q, x)
            assert ch >= h(d), ('pinned profile', k, d)
            stats['min_pin_slack_chain'] = min(stats.get('min_pin_slack_chain', 9), ch - h(d))
            tot += ch
        assert tot >= B
        tot_min = tot if tot_min is None else min(tot_min, tot)
        # four-line mass of all five chain squares
        for k in range(5):
            cc, ss = rot(ms[k]); Q = square(c[k], F(0), cc, sgn * ss)
            mass = sum(chord_x(Q, x) for x in P)
            assert mass >= 1
    stats['min_six_chord_total_minus_B'] = min(stats.get('min_six_chord_total_minus_B', 9),
                                               tot_min - B)
    return P


def mass_case(c, s, p, P, stats):
    """Four-line mass for one square (centre x = p) with probes P."""
    w = width_of(c, s)
    Q = square(p, F(0), c, s)
    ch = [chord_x(Q, x) for x in P]
    cu, su = unsigned_cs(c, s)
    for x, v in zip(P, ch):              # two independent chord paths agree
        assert v == chord_profile(cu, su, x - p), ('profile mismatch', w, p, x)
    S = sum(ch)
    assert S >= 1, ('MASS LEMMA VIOLATION', w, p, P)
    half = l1(w) / 2 if w > 1 else F(1, 2)
    a, o = p - half, p + half
    assert o > P[0] and a < P[-1]         # wall endpoint bounds + q < 1-E
    assert o >= 1 - (w - 1) ** 2 / 2 and a <= V - 1 + (w - 1) ** 2 / 2
    if any(a <= x <= o for x in P):
        lb = F(1)
        assert max(ch) >= 1
    else:
        j = [i for i in range(3) if P[i] <= a and o <= P[i + 1]]
        assert len(j) == 1 and w > 1
        Dp = P[j[0] + 1] - P[j[0]]
        lb = 2 * (w - Dp) / (w * w - 1)
        assert lb > 1 and S >= lb
        stats['window_missed_cases'] = stats.get('window_missed_cases', 0) + 1
        stats['min_LB2_minus_1'] = min(stats.get('min_LB2_minus_1', 9), lb - 1)
    stats['mass_cases'] = stats.get('mass_cases', 0) + 1
    stats['min_mass_minus_1'] = min(stats.get('min_mass_minus_1', 9), S - 1)
    stats['min_mass_minus_LB'] = min(stats.get('min_mass_minus_LB', 9), S - lb)


def positions(c, s, P):
    w = width_of(c, s)
    lo, hi = w / 2, V - w / 2
    cu, su = unsigned_cs(c, s)
    pts = {lo, hi}
    brk = [w / 2, (cu - su) / 2, (l1(w) / 2 if w > 1 else F(1, 2))]
    for x in P:
        for a in brk:
            for p in (x - a, x + a):
                if lo <= p <= hi:
                    pts.add(p)
    for i in range(3):
        mid = (P[i] + P[i + 1]) / 2
        if lo <= mid <= hi:
            pts.add(mid)
    pts = sorted(pts)
    pts += [(x + y) / 2 for x, y in zip(pts, pts[1:])]
    return pts


def main():
    stats = {}
    chains = build_chains()
    probe_sets = []
    for ms, c in chains:
        probe_sets.append(chain_checks(ms, c, stats))
    stats['actual_chains_checked'] = len(chains)
    # arbitrary probe sets allowed by the lemma: gaps exactly q where possible
    arb = [[q, 2 * q, V - 2 * q, V - q],
           [q, q + (V - 2 * q) / 3, q + 2 * (V - 2 * q) / 3, V - q],
           [q, V - 3 * q + F(1, 10**6), V - 2 * q, V - q]]
    for P in arb:
        assert all(0 < P[i + 1] - P[i] <= q for i in range(3))
    # deduplicate chain probe sets, keep a moderate subset (every 9th) + arb
    uniq = sorted(set(tuple(P) for P in probe_sets))
    chosen = [list(P) for P in uniq[::9]] + arb
    stats['probe_sets_used_for_mass'] = len(chosen)
    for m in M_ALL:
        for (c, s) in rotations(m):
            assert width_of(c, s) <= W
            for P in chosen:
                for p in positions(c, s, P):
                    mass_case(c, s, p, P, stats)
    # axis exchange: horizontal probes on a square given by its y-centre
    for m in (m_W, m_9, F(0)):
        c, s = rot(m)
        for P in arb:
            for p in positions(c, s, P)[:40]:
                Q = square(F(0), p, c, s)
                assert sum(chord_y(Q, y) for y in P) >= 1
                stats['axis_exchange_cases'] = stats.get('axis_exchange_cases', 0) + 1
    # extreme tight case of the mass lemma: width just below W, centre mid-gap,
    # gap exactly q -> chord sum approaches 1 + 2 eps / T from above.
    c, s = rot(m_W)
    P = arb[0]; p = (P[0] + P[1]) / 2
    Sx = sum(chord_x(square(p, F(0), c, s), x) for x in P)
    stats['tight_case_mass_minus_1'] = float(Sx - 1)
    stats['tight_case_2eps_over_T'] = float(2 * K['eps'] / T)
    assert Sx > 1
    # pinned profile on [w0, W] x [b/2, D]
    pin = 0
    for m in M_PIN:
        for (c, s) in rotations(m):
            w = width_of(c, s)
            assert w0 <= w <= W
            cu, su = unsigned_cs(c, s)
            ds = {b / 2, D, G / 2, l1(w) / 2, (cu - su) / 2, w / 2}
            ds |= {b / 2 + (D - b / 2) * F(i, 16) for i in range(17)}
            for d in sorted(ds):
                if not (b / 2 <= d <= D):
                    continue
                Q = square(F(0), F(0), c, s)
                for x in (d, -d):
                    ch = chord_x(Q, x)
                    assert ch >= h(d), ('PIN PROFILE VIOLATION', w, d)
                    stats['min_pin_slack'] = min(stats.get('min_pin_slack', 9), ch - h(d))
                    pin += 1
    stats['pin_profile_cases'] = pin
    # near-equality corner: width just below W at d = D
    c, s = rot(m_W)
    stats['pin_slack_at_(W-,D)'] = float(chord_x(square(0, 0, c, s), D) - h(D))
    out = {'label': 'COMPUTED sampling (exact rationals); not a continuum proof',
           'm_W': str(m_W), 'm_w0': str(m_w0), 'm_9deg': str(m_9),
           'width_m_W_below_W_by': float(W - width_of(*rot(m_W))),
           'width_m_w0_above_w0_by': float(width_of(*rot(m_w0)) - w0)}
    out.update({k: (float(v) if isinstance(v, F) else v) for k, v in stats.items()})
    out['STATUS'] = 'PASS'
    (HERE / 'geometry_summary.json').write_text(json.dumps(out, indent=1) + '\n')
    for k2, v in out.items():
        print(k2, v)


if __name__ == '__main__':
    main()
