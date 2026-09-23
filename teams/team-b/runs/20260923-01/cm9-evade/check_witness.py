"""Exact checker for cm9-evade relaxation witnesses (stdlib, Fraction only).

usage:  python teams/team-b/runs/20260923-01/cm9-evade/check_witness.py WITNESS.json [...]

A witness is NOT a packing: squares may overlap (the checker counts overlapping
pairs and requires at least one, so nothing here can be mistaken for a packing).
Relaxations (all squares closed unit squares, container [0,L]^2, L <= V):
  R3diag : containment; a five-chain along x (boxes of side 1/w with pairwise
           disjoint open x-projections); for EVERY vertical line and EVERY horizontal
           line the sum of interior chord lengths is <= L.
  R4     : R3 conditions plus pairwise interior-disjoint inscribed boxes (the
           hypothesis of CM9's chain lemma).
  R4D    : R4 plus the capacity condition on EVERY line x+y = s and EVERY line
           x-y = s (sum of interior chords <= chord of the container).
Diagonal excesses are reported for every witness (informational unless R4D).
Also reported: m = number of squares of width > W; CM9's adaptive probes for the
given chain and every CM9 quantity, showing which CM9 hypothesis fails.
"""
import sys, json, itertools
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cm9x_core import (V, W, W0, Q, BB, SIGMA, Sq, sup_line_sum, boxes_disjoint, contained, diag_sup_excess,
                       interiors_overlap, chain_ok, cm9_probes, four_line_mass, polygon_chord,
                       line_sum, cm9_constants_check)


def narrow_chains(sqs, L, axis):
    """All five-subsets of NARROW squares whose boxes have pairwise disjoint open
    projections on `axis` (containment already checked)."""
    idx = [i for i, s in enumerate(sqs) if s.w <= W]
    res = []
    for comb in itertools.combinations(idx, 5):
        if chain_ok(sqs, comb, L, axis) is not None:
            res.append(comb)
    return res


def check(path):
    d = json.loads(Path(path).read_text())
    L = F(d['L']); rel = d['relaxation']
    sqs = [Sq(F(r['tau']), F(r['cx']), F(r['cy'])) for r in d['squares']]
    assert len(sqs) == 17
    out = {'file': Path(path).name, 'name': d.get('name'), 'relaxation': rel, 'L': str(L)}
    assert 0 < L <= V
    out['L_le_V'] = True
    out['L_float_for_reading'] = float(L)
    wide = [i for i, s in enumerate(sqs) if s.w > W]
    out['m_wide'] = len(wide); out['wide_indices'] = wide
    out['wide_widths'] = [str(sqs[i].w) for i in wide]
    assert all(contained(s, L) for s in sqs); out['containment'] = True
    order = chain_ok(sqs, d['chain_x'], L, 0)
    assert order is not None; out['chain_x_ordered'] = order
    # line capacities (exact suprema)
    for axis, nm in ((0, 'vertical'), (1, 'horizontal')):
        mx, arg, npts = sup_line_sum(sqs, axis, L)
        assert mx <= L, (nm, mx, L)
        out['sup_' + nm + '_line_sum'] = str(mx)
        out['slack_' + nm] = str(L - mx)
        out['slack_' + nm + '_float'] = float(L - mx)
        out['breakpoints_' + nm] = npts
    boxes = all(boxes_disjoint(a, b) for a, b in itertools.combinations(sqs, 2))
    out['boxes_pairwise_disjoint'] = boxes
    if rel in ('R4', 'R4D'):
        assert boxes
    for sg, nm in ((1, 'x+y'), (-1, 'x-y')):
        e, arg, npts = diag_sup_excess(sqs, sg, L)
        out['diag_sup_excess_' + nm + '_(x-extent units)'] = str(e)
        out['diag_sup_excess_' + nm + '_float'] = float(e)
        if rel == 'R4D':
            assert e <= 0
    out['diagonal_capacities_hold'] = (F(out['diag_sup_excess_x+y_(x-extent units)']) <= 0 and
                                       F(out['diag_sup_excess_x-y_(x-extent units)']) <= 0)
    ov = [(i, j) for (i, a), (j, b) in itertools.combinations(enumerate(sqs), 2) if interiors_overlap(a, b)]
    assert len(ov) >= 1
    out['overlapping_square_pairs'] = len(ov)
    out['NOT_A_PACKING'] = True
    # CM9 diagnostics for the declared chain
    ends = (order[0], order[4]); pins = order[1:4]
    u = [sqs[i].cx for i in pins]
    probes = cm9_probes(*u)
    out['cm9_probes'] = [str(x) for x in probes]
    out['cm9_probe_line_sums'] = [str(line_sum(sqs, 0, x)) for x in probes]
    assert all(line_sum(sqs, 0, x) <= L for x in probes)
    pin_w = [sqs[i].w for i in pins]
    out['pinned_widths'] = [str(w) for w in pin_w]
    out['pinned_in_[w0,W]'] = [bool(W0 <= w <= W) for w in pin_w]
    out['pinned_box_sides'] = [str(sqs[i].box) for i in pins]
    masses = [four_line_mass(s, probes) for s in sqs]
    pin_mass = sum((masses[i] for i in pins), F(0))
    out['pinned_actual_four_line_mass'] = str(pin_mass)
    out['CM9_B'] = str(BB)
    out['pinned_mass_minus_B'] = str(pin_mass - BB)
    unpinned_below_one = [(i, str(masses[i])) for i in range(17) if i not in pins and masses[i] < 1]
    out['unpinned_squares_with_mass_below_1'] = unpinned_below_one
    out['total_four_line_mass'] = str(sum(masses, F(0)))
    out['floats_for_reading'] = {'probe_line_sums': [float(line_sum(sqs, 0, x)) for x in probes],
                                 'pinned_mass': float(pin_mass), 'B': float(BB),
                                 'total_four_line_mass': float(sum(masses, F(0))), 'fourV': float(4*V),
                                 'pinned_widths': [float(w) for w in pin_w],
                                 'wide_widths': [float(sqs[i].w) for i in wide],
                                 'wide_four_line_masses': [float(masses[i]) for i in wide]}
    out['four_V'] = str(4*V)
    assert sum(masses, F(0)) <= 4*L
    # Theorem A instance (its proof uses only facts valid in these relaxations:
    # chain, per-square chord lemmas, capacity of the four CM9 probe lines)
    if all(sqs[i].w <= W for i in pins):
        defs = sum((1 - masses[z] for z in wide), F(0))
        assert defs >= SIGMA
        out['theoremA_wide_deficit_sum'] = str(defs)
        out['theoremA_wide_deficit_sum_float'] = float(defs)
        if len(wide) == 1:
            z = sqs[wide[0]]
            gap = min(z.cx - z.w/2, V - (z.cx + z.w/2))
            bound = (1 - SIGMA)*(z.w*z.w - 1)/2 - z.w + Q
            assert gap <= bound
            out['theoremA_wall_gap'] = str(gap); out['theoremA_wall_gap_bound'] = str(bound)
            out['theoremA_wall_gap_floats'] = [float(gap), float(bound)]
    else:
        out['theoremA'] = 'not applicable (a pinned square is wide: CM9 step (b) fails)'
    # classification for the dichotomy lemma (meaningful when boxes are disjoint)
    cx = narrow_chains(sqs, L, 0); cy = narrow_chains(sqs, L, 1)
    out['narrow_five_chains_x'] = len(cx); out['narrow_five_chains_y'] = len(cy)
    return out


if __name__ == '__main__':
    assert cm9_constants_check()
    files = sys.argv[1:] or sorted(str(p) for p in Path(__file__).resolve().parent.glob('witness_*.json'))
    res = [check(f) for f in files]
    if not sys.argv[1:]:
        NL = chr(10)
        with open(Path(__file__).resolve().parent/'check_witness.json', 'w', encoding='utf-8', newline=NL) as fh:
            fh.write(json.dumps(res, indent=1) + NL)
    for r in res:
        print(r['file'], r['relaxation'], 'L =', r['L'], 'm =', r['m_wide'],
              'slack_vertical ~', round(r['slack_vertical_float'], 6),
              'slack_horizontal ~', round(r['slack_horizontal_float'], 6),
              'boxes disjoint:', r['boxes_pairwise_disjoint'], 'overlapping pairs:', r['overlapping_square_pairs'],
              'narrow 5-chains x/y:', r['narrow_five_chains_x'], r['narrow_five_chains_y'],
              'diagonal capacities hold:', r['diagonal_capacities_hold'],
              'theoremA:', r.get('theoremA', 'instance verified'))
    print('ALL WITNESS CHECKS PASS (', len(res), 'files )')
