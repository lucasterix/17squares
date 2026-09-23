"""Geometric mutation controls: perturb one hypothesis slightly and exhibit an
EXACT rational counterexample to the perturbed lemma (so the checks have teeth
and the constants are tight where the proof says they are).

Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/cm9-audit-replay/check_mutations_geometry.py
"""
import json, sys
from fractions import Fraction as F
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kernel import constants, rot, width_of, square, chord_x, m_for_width

K = constants()
V, W, b, q, G, w0, D, T, B, E = (K[x] for x in
    ('V', 'W', 'b', 'q', 'G', 'w0', 'D', 'T', 'B', 'E'))


def mass(c, s, p, P):
    Q = square(p, F(0), c, s)
    return sum(chord_x(Q, x) for x in P)


def main():
    res = {}
    delta = F(1, 10**4)
    m_W = m_for_width(W, below=True)
    c, s = rot(m_W); w = width_of(c, s)
    # (M1) gap bound mutated: q' = 1 - E + delta (i.e. eps = -delta)
    qp = 1 - E + delta
    P = [qp, 2 * qp, V - 2 * qp, V - qp]
    assert all(0 < P[i + 1] - P[i] <= qp for i in range(3))
    p = qp + qp / 2
    assert w / 2 <= p <= V - w / 2
    m1 = mass(c, s, p, P)
    res['M1_gap_1-E+1e-4_width_just_below_W_mass'] = float(m1)
    res['M1_counterexample'] = m1 < 1
    # same square and probe geometry with the certified q: mass > 1
    Pq = [q, 2 * q, V - 2 * q, V - q]
    res['M1_control_certified_q_mass_minus_1'] = float(mass(c, s, q + q / 2, Pq) - 1)
    # (M2) wall bound mutated: first probe at 1 - E + delta, square on the left wall
    P2 = [qp, qp + q, qp + 2 * q, V - qp]
    assert all(0 < P2[i + 1] - P2[i] <= qp for i in range(3))
    m2 = mass(c, s, w / 2, P2)
    res['M2_first_probe_1-E+1e-4_left_wall_mass'] = float(m2)
    res['M2_counterexample'] = m2 < 1
    res['M2_control_certified_first_probe_mass_minus_1'] = float(
        mass(c, s, w / 2, [q, 2 * q, V - 2 * q, V - q]) - 1)
    # (M3) width hypothesis mutated: width slightly above W is allowed.  The
    # tight configuration (gap exactly q, centre mid-gap) then has mass < 1
    # once 2(w-q)/(w^2-1) < 1, i.e. once w exceeds W + O(eps).
    m_up = m_for_width(W + F(1, 10**4), below=False)
    c3, s3 = rot(m_up); w3 = width_of(c3, s3)
    m3 = mass(c3, s3, q + q / 2, Pq)
    res['M3_width_W+1e-4_mass'] = float(m3)
    res['M3_counterexample'] = m3 < 1 and w3 > W
    # (M4) information only: enlarging the offset range to D + 1/1000 already
    # breaks the endpoint comparison (margin of D is about 7e-4 in offset).
    Dp = D + F(1, 10**3)
    res['M4_comparison_at_D+1e-3'] = float(w0 * W + 1 - 2 * Dp * (w0 + W))
    ok = res['M1_counterexample'] and res['M2_counterexample'] and res['M3_counterexample'] \
        and res['M1_control_certified_q_mass_minus_1'] > 0 \
        and res['M2_control_certified_first_probe_mass_minus_1'] > 0
    res['STATUS'] = 'PASS' if ok else 'FAIL'
    (HERE / 'mutations_geometry_summary.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res, indent=1))
    assert ok


if __name__ == '__main__':
    main()
