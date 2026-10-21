"""Items 3 and 4: the axis counterexample of replay.json (own code), the exact
admissible width range of the pinned profile, and the six-offset cancellation
as an exact symbolic identity.

Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/cm9-audit-replay/check_profile_scope.py
replay.json of 04b96a7 is read via `git show` as DATA only.
"""
import json, subprocess, sys
from fractions import Fraction as F
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kernel import constants, rot, width_of, square, chord_x, chord_profile, \
    unsigned_cs, m_for_width

K = constants()
V, W, b, q, G, w0, D, T, B = (K[x] for x in ('V', 'W', 'b', 'q', 'G', 'w0', 'D', 'T', 'B'))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'


def h(d):
    return (W - 2 * d) / T


def wstar(d):
    """Second root of l_h(w) = 2d (the first is w = W)."""
    return (2 * d * W - 1) / (W - 2 * d)


class Lin:
    """Exact linear form  const + sum coef[var]*var  over Fraction."""
    def __init__(self, const=0, **co):
        self.c = F(const); self.co = {k: F(v) for k, v in co.items() if v}
    def __add__(s, o):
        o = o if isinstance(o, Lin) else Lin(o)
        co = dict(s.co)
        for k, v in o.co.items():
            co[k] = co.get(k, 0) + v
        return Lin(s.c + o.c, **co)
    def __neg__(s):
        return Lin(-s.c, **{k: -v for k, v in s.co.items()})
    def __sub__(s, o):
        return s + (-(o if isinstance(o, Lin) else Lin(o)))
    def scale(s, a):
        a = F(a); return Lin(s.c * a, **{k: v * a for k, v in s.co.items()})
    def __eq__(s, o):
        o = o if isinstance(o, Lin) else Lin(o)
        keys = set(s.co) | set(o.co)
        return s.c == o.c and all(s.co.get(k, 0) == o.co.get(k, 0) for k in keys)
    def __repr__(s):
        return ' + '.join([str(s.c)] + ['%s*%s' % (v, k) for k, v in sorted(s.co.items())])


def main():
    res = {}
    # ---------------- item 3: replay.json counterexample, own code ----------
    rj = json.loads(subprocess.run([GIT, 'show',
        '04b96a7:research/master/chain-chord-mass-20260922/replay.json'],
        capture_output=True, text=True, check=True, cwd=HERE).stdout)
    ce = rj['pin_profile_counterexample_if_width_lower_bound_omitted']
    axis = square(F(0), F(0), F(1), F(0))
    ch_axis = chord_x(axis, D)
    res['axis_offset_equals_D'] = F(ce['offset']) == D
    res['D_gt_half'] = D > F(1, 2)
    res['axis_chord_at_D'] = str(ch_axis)
    res['axis_chord_profile_formula'] = str(chord_profile(F(1), F(0), D))
    res['h(D)'] = str(h(D))
    res['h(D)_matches_replay_json'] = F(ce['invalid_claimed_lower_bound']) == h(D)
    res['axis_counterexample_confirmed'] = (ch_axis == 0 and h(D) > 0
                                            and F(ce['actual_chord']) == 0)
    # also at d slightly above 1/2 on the whole allowed range: every d in (1/2, D]
    res['axis_fails_for_all_d_in_(1/2,D]'] = h(D) > 0   # h decreasing, h(D)>0
    # ---------------- exact admissible width range of the profile -----------
    # Identity: T*(l_h(w) - 2d) = -(w - W)*((W-2d)*w - (2dW-1)), polynomial of
    # degree <=1 in d and <=2 in w: equality on a 2x3 grid proves it.
    grid_ok = True
    for d in (F(1, 3), F(3, 7)):
        for w in (F(1), F(5, 4), F(7, 3)):
            hh = h(d)
            lhs = T * (w - hh * (w * w - 1) - 2 * d)
            rhs = -(w - W) * ((W - 2 * d) * w - (2 * d * W - 1))
            grid_ok &= (lhs == rhs)
    res['root_factorisation_identity'] = grid_ok
    # w*(d) is increasing in d on [b/2, D] (derivative numerator 2(W^2-1) > 0),
    # so the profile holds for ALL d in [b/2,D] exactly on widths [w*(D), W].
    res['wstar(D)'] = str(wstar(D)); res['wstar(D)_float'] = float(wstar(D))
    res['wstar(b/2)'] = str(wstar(b / 2))
    res['wstar(D)_lt_w0'] = wstar(D) < w0
    res['w0_minus_wstar(D)'] = float(w0 - wstar(D))
    # equivalence with the tex comparison inequality (both sides > 0)
    res['equivalent_to_comparison'] = ((w0 - wstar(D)) * (W - 2 * D)
                                       == w0 * W + 1 - 2 * D * (w0 + W) - 0 * w0)
    # tilted exact counterexamples with widths in (1, w*(D)): profile fails
    m_a = m_for_width((1 + 2 * D) / 2, below=True)        # width in (1, 2D)
    m_b = m_for_width((2 * D + wstar(D)) / 2, below=True)  # width in (2D, w*(D))
    tilted = []
    for m in (m_a, m_b):
        c, s = rot(m); w = width_of(c, s)
        chd = chord_x(square(F(0), F(0), c, s), D)
        assert chd == chord_profile(*unsigned_cs(c, s), D)
        tilted.append({'m': str(m), 'width_float': float(w), 'chord_at_D': str(chd),
                       'chord_float': float(chd), 'h(D)_float': float(h(D)),
                       'violates_profile': chd < h(D), 'width_lt_w0': w < w0})
    res['tilted_counterexamples'] = tilted
    # just above w*(D): profile holds; just below: fails (sharpness, exact)
    m_up = m_for_width(wstar(D), below=False); m_dn = m_for_width(wstar(D), below=True)
    up = chord_x(square(0, 0, *rot(m_up)), D) - h(D)
    dn = chord_x(square(0, 0, *rot(m_dn)), D) - h(D)
    res['sharp_at_wstar'] = (up >= 0 and dn < 0)
    # ---------------- scope in the text: where the profile is applied -------
    tex = subprocess.run([GIT, 'show',
        '04b96a7:research/master/chain-chord-mass-20260922/NINE_DEGREE_THEOREM.tex'],
        capture_output=True, text=True, check=True, cwd=HERE).stdout
    lines = tex.splitlines()
    hits = [i + 1 for i, L in enumerate(lines) if 'pinprofile' in L or 'Apply this bound' in L]
    res['tex_profile_mentions_lines'] = hits
    res['tex_profile_applied_only_to_pinned'] = (
        'Apply this bound to the first pinned square at $q_0$ and $q_1$, the second' in tex
        and 'Each of the other fourteen squares has total chord length at least one across' in tex
        and 'it is not being\nasserted for the other fourteen squares' in tex)
    # ---------------- item 4: six-offset cancellation, symbolic -------------
    Vs, qs = Lin(V=1), Lin(q=1)
    u1, u2, u3 = Lin(u1=1), Lin(u2=1), Lin(u3=1)
    q0, q1, q2, q3 = qs, (u1 + u2).scale(F(1, 2)), (u2 + u3).scale(F(1, 2)), Vs - qs
    offs = [u1 - q0, q1 - u1, u2 - q1, q2 - u2, u3 - q2, q3 - u3]
    tot = Lin()
    for o in offs:
        tot = tot + o
    res['offsets_symbolic'] = [repr(o) for o in offs]
    res['sum_offsets_symbolic'] = repr(tot)
    res['six_offset_cancellation'] = tot == Vs - qs.scale(2)
    # sum of the six profile values as a linear form (W, T numbers; V, q symbols)
    sumh = Lin()
    for o in offs:
        sumh = sumh + (Lin(W) - o.scale(2)).scale(1 / T)
    target = (Lin(6 * W) - Vs.scale(2) + qs.scale(4)).scale(1 / T)
    res['sum_h_equals_(6W-2V+4q)/T'] = sumh == target
    val = sumh.c + sumh.co.get('V', 0) * V + sumh.co.get('q', 0) * q
    res['sum_h_value_equals_B'] = val == B
    # incidence: (square, line) pairs used are distinct; per line no repeats
    pairs = [(1, 0), (1, 1), (2, 1), (2, 2), (3, 2), (3, 3)]
    res['pinned_pairs_distinct'] = len(set(pairs)) == 6
    res['no_repeat_within_a_line'] = all(
        len([p for p in pairs if p[1] == L]) == len({p[0] for p in pairs if p[1] == L})
        for L in range(4))
    res['total_lower_bound_14_plus_B_gt_4V'] = 14 + B > 4 * V
    ok = (res['axis_counterexample_confirmed'] and res['h(D)_matches_replay_json']
          and res['axis_offset_equals_D'] and res['root_factorisation_identity']
          and res['wstar(D)_lt_w0'] and res['equivalent_to_comparison']
          and all(t['violates_profile'] and t['width_lt_w0'] for t in tilted)
          and res['sharp_at_wstar'] and res['tex_profile_applied_only_to_pinned']
          and res['six_offset_cancellation'] and res['sum_h_equals_(6W-2V+4q)/T']
          and res['sum_h_value_equals_B'] and res['pinned_pairs_distinct']
          and res['no_repeat_within_a_line'] and res['total_lower_bound_14_plus_B_gt_4V'])
    res['STATUS'] = 'PASS' if ok else 'FAIL'
    (HERE / 'profile_scope_summary.json').write_text(json.dumps(res, indent=1) + '\n')
    for k in ('STATUS', 'axis_chord_at_D', 'h(D)', 'wstar(D)_float', 'w0_minus_wstar(D)',
              'sum_offsets_symbolic', 'tex_profile_mentions_lines'):
        print(k, res[k])
    for t in tilted:
        print('tilted', t['width_float'], t['chord_float'], t['h(D)_float'])
    assert ok


if __name__ == '__main__':
    main()
