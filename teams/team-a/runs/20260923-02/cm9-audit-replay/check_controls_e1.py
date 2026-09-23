"""Item 5: negative controls on actual packings (E1).

(a) Team B's exact rational E1 at L = V (git show 49d4f23:...e1_rational_at_V.json):
    exact admissibility re-verified here (own separating-axis code), then every
    five-chain on both axes is pushed through the CM9 pipeline.  Required:
    the theorem's conclusion holds (some width > W), every square of width <= W
    satisfies the four-line mass lemma whenever the probe hypotheses hold, each
    line carries total chord <= V, and the contradiction 14 + B > 4V is never
    reached with actual data -- because squares of width > W are present.
(b) Legacy E1 (archive/legacy_workspace/candidate_data.json, 60-digit decimals
    read as exact rationals).  These rationals are only approximately squares
    (cos^2+sin^2 != 1 at ~1e-60), so (b) is a COMPUTED approximate control.
Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/cm9-audit-replay/check_controls_e1.py
"""
import json, subprocess, sys
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(HERE))
from kernel import constants, square, chord_x, width_of

K = constants()
V, W, b, q, G, w0, D, T, B = (K[x] for x in ('V', 'W', 'b', 'q', 'G', 'w0', 'D', 'T', 'B'))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'


def load_teamb():
    s = subprocess.run([GIT, 'show',
        '49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'],
        capture_output=True, text=True, check=True, cwd=HERE).stdout
    j = json.loads(s)
    L = F(j['L'])
    sq = [(F(r['x']), F(r['y']), F(r['cos']), F(r['sin'])) for r in j['squares']]
    return L, sq


def load_legacy():
    j = json.loads((ROOT / 'archive/legacy_workspace/candidate_data.json').read_text())
    L = F(j['L'])
    sq = [(F(r['x']), F(r['y']), F(r['cos']), F(r['sin'])) for r in j['squares']]
    return L, sq


def proj(P, n):
    vals = [v[0] * n[0] + v[1] * n[1] for v in P]
    return min(vals), max(vals)


def interiors_disjoint(P, Q, normals):
    """Closed separation along some edge normal => interiors disjoint.  For two
    convex polygons with disjoint interiors such a normal always exists, so a
    False answer means overlapping interiors."""
    for n in normals:
        a0, a1 = proj(P, n); b0, b1 = proj(Q, n)
        if a1 <= b0 or b1 <= a0:
            return True
    return False


def admissible(L, sq):
    polys = [square(x, y, c, s) for x, y, c, s in sq]
    ok_unit = all(c * c + s * s == 1 for _, _, c, s in sq)
    ok_in = all(0 <= v[0] <= L and 0 <= v[1] <= L for P in polys for v in P)
    ok_dis = True
    for i, j in combinations(range(len(sq)), 2):
        ns = []
        for (_, _, c, s) in (sq[i], sq[j]):
            ns += [(c, s), (-s, c)]
        ok_dis &= interiors_disjoint(polys[i], polys[j], ns)
    return ok_unit, ok_in, ok_dis


def analyse(L, sq, label):
    assert L <= V
    out = {'label': label, 'L_float': float(L), 'L_le_V': L <= V}
    widths = [abs(c) + abs(s) for _, _, c, s in sq]
    out['n_width_gt_W'] = sum(1 for w in widths if w > W)
    out['n_width_le_W'] = sum(1 for w in widths if w <= W)
    out['max_width_float'] = float(max(widths))
    out['theorem_conclusion_holds'] = out['n_width_gt_W'] >= 1
    tallies = dict(chains=0, chain_len_bound_ok=0, chains_all_width_le_W=0,
                   probe_hyp_ok=0, mass_checks_le_W=0, mass_fail_le_W=0,
                   mass_fail_gt_W=0, line_total_ok=0, lines=0,
                   max_total_mass_minus_4V=None, pinned_all_le_W_and_ge_w0=0,
                   pinned_le_W_but_lt_w0=0)
    for axis in (0, 1):
        # coordinates swapped for axis 1 so that probes are vertical lines
        polys = [square(*sq[i]) for i in range(len(sq))]
        if axis == 1:
            polys = [[(v[1], v[0]) for v in P] for P in polys]
        cen = [(x if axis == 0 else y) for x, y, _, _ in sq]
        box = [(cen[i] - 1 / widths[i] / 2, cen[i] + 1 / widths[i] / 2) for i in range(len(sq))]
        for ch in combinations(range(len(sq)), 5):
            if any(not (box[i][1] <= box[j][0] or box[j][1] <= box[i][0])
                   for i, j in combinations(ch, 2)):
                continue
            ch = sorted(ch, key=lambda i: cen[i])
            tallies['chains'] += 1
            wl = [widths[i] for i in ch]; bl = [1 / x for x in wl]
            need = (wl[0] + bl[0]) / 2 + bl[1] + bl[2] + bl[3] + (wl[4] + bl[4]) / 2
            tallies['chain_len_bound_ok'] += need <= V
            if all(x <= W for x in wl):
                tallies['chains_all_width_le_W'] += 1
            pin = [wl[k] for k in (1, 2, 3)]
            if all(x <= W for x in pin):
                if all(x >= w0 for x in pin):
                    tallies['pinned_all_le_W_and_ge_w0'] += 1
                else:
                    tallies['pinned_le_W_but_lt_w0'] += 1
            u = [cen[i] for i in ch[1:4]]
            P = [q, (u[0] + u[1]) / 2, (u[1] + u[2]) / 2, V - q]
            hyp = all(0 < P[i + 1] - P[i] <= q for i in range(3))
            total = F(0)
            for x in P:
                line = sum(chord_x(Q, x) for Q in polys)
                tallies['lines'] += 1
                tallies['line_total_ok'] += line <= L
                total += line
            m = total - 4 * V
            if tallies['max_total_mass_minus_4V'] is None or m > tallies['max_total_mass_minus_4V']:
                tallies['max_total_mass_minus_4V'] = m
            if hyp:
                tallies['probe_hyp_ok'] += 1
                for i, Q in enumerate(polys):
                    mass = sum(chord_x(Q, x) for x in P)
                    if widths[i] <= W:
                        tallies['mass_checks_le_W'] += 1
                        tallies['mass_fail_le_W'] += mass < 1
                    else:
                        tallies['mass_fail_gt_W'] += mass < 1
    tallies['max_total_mass_minus_4V'] = float(tallies['max_total_mass_minus_4V'])
    out.update(tallies)
    out['consistent'] = (out['theorem_conclusion_holds']
                         and tallies['chain_len_bound_ok'] == tallies['chains']
                         and tallies['mass_fail_le_W'] == 0
                         and tallies['line_total_ok'] == tallies['lines']
                         and tallies['max_total_mass_minus_4V'] < 0
                         and tallies['pinned_le_W_but_lt_w0'] == 0)
    return out


def main():
    res = {}
    L, sq = load_teamb()
    u, i, d = admissible(L, sq)
    res['teamB_exact_E1_at_V'] = {'L_equals_V': L == V, 'unit_rotations': u,
                                  'contained': i, 'interiors_disjoint': d}
    res['teamB_analysis'] = analyse(L, sq, 'exact (Team B rational E1 at L=V)')
    L2, sq2 = load_legacy()
    res['legacy_analysis'] = analyse(L2, sq2, 'COMPUTED approx (legacy 60-digit E1 at U)')
    res['U_lt_V'] = L2 < V
    ok = (u and i and d and L == V and res['teamB_analysis']['consistent']
          and res['legacy_analysis']['consistent'] and res['U_lt_V'])
    res['STATUS'] = 'PASS' if ok else 'FAIL'
    (HERE / 'controls_e1_summary.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res, indent=1))
    assert ok


if __name__ == '__main__':
    main()
