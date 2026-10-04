"""Negative control on an ACTUAL packing: the exact rational E1V packing at L = V
(teams/team-b/runs/20260922-01/struct-extremal/e1v_certificate.json, committed in
8788a6b; the working copy differs only in line endings).

usage (repository root):
  python teams/team-b/runs/20260923-01/cm9-evade/e1v_control.py
Expected last line: E1V CONTROL PASS

Checks (exact):
 1. E1V is admissible (containment, pairwise interior-disjoint squares by exact SAT).
 2. m = number of squares of width > W (expected 7: E1 has 7 wide squares).
 3. Every five-chain (either axis) is enumerated.  For each chain whose three
    interior squares are narrow, CM9's adaptive probes are formed and the following
    INSTANCES of CM9's lemmas and of Theorem A are verified on this actual packing:
      - each probe line has chord sum <= V;
      - every narrow unpinned square has four-probe mass >= 1 (CM9 Lemma mass);
      - the pinned chords are >= CM9's profile h(d) and their sum is >= B;
      - Theorem A:  sum over wide squares Z of (1 - M_Z) >= sigma.
    A failure would refute CM9's lemmas or Theorem A.  A pass is a consistency
    check only (one packing), not a proof.
 3b. For EVERY five-chain (also those with a wide pinned square) the CM9-type
    probes are formed and Theorem 1 (i) (refined form) is checked on every tilted
    square of E1V.
 4. Lemma D classification of the narrow squares (five-chain or bi-4-partite).
"""
import json, itertools
from fractions import Fraction as F
from pathlib import Path
from cm9x_core import (V, W, Q, BB, SIGMA, TT, Sq, contained, interiors_overlap, chain_ok,
                       cm9_probes, polygon_chord, line_sum, cm9_constants_check, sup_line_sum,
                       diag_sup_excess, boxes_disjoint)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
SRC = ROOT/'teams/team-b/runs/20260922-01/struct-extremal/e1v_certificate.json'


def main():
    assert cm9_constants_check()
    d = json.loads(SRC.read_text())
    assert F(d['V']) == V
    sqs = [Sq(F(r['half_angle_tangent']), F(r['cx']), F(r['cy'])) for r in d['squares_E1V']]
    assert len(sqs) == 17
    assert all(contained(s, V) for s in sqs)
    assert not any(interiors_overlap(a, b) for a, b in itertools.combinations(sqs, 2))
    # positive control for the witness checker's kernels: an actual packing satisfies R4D
    ctrl = {}
    for axis in (0, 1):
        mx, _, _ = sup_line_sum(sqs, axis, V)
        assert mx <= V
        ctrl['sup_line_sum_' + 'xy'[axis]] = float(mx)
    for sg in (1, -1):
        e, _, _ = diag_sup_excess(sqs, sg, V)
        assert e <= 0
        ctrl['diag_excess_' + ('x+y' if sg == 1 else 'x-y')] = float(e)
    assert all(boxes_disjoint(a, b) for a, b in itertools.combinations(sqs, 2))
    ctrl['boxes_disjoint'] = True
    wide = [i for i, s in enumerate(sqs) if s.w > W]
    narrow = [i for i in range(17) if i not in wide]
    out = {'R4D_capacity_control': ctrl,'input': str(SRC.relative_to(ROOT)).replace('\\', '/'), 'admissible_at_V': True,
           'm_wide': len(wide), 'wide': wide}
    assert len(wide) == 7
    rows = []; n_all = 0; n_narrow_int = 0; th1_instances = 0; th1_min_margin = None
    max_gap = F(0); narrow_below_one = 0; zero_mass = 0
    for axis in (0, 1):
        for comb in itertools.combinations(range(17), 5):
            order = chain_ok(sqs, comb, V, axis)
            if order is None:
                continue
            n_all += 1
            pins = order[1:4]
            # Theorem 1 (i), refined form, on every tilted square of this actual packing,
            # with the CM9-type probes of this chain (defined for any chain):
            # if M < 1 then M >= Phi_w(length of the cell containing the centre).
            u0 = [sqs[i].centre(axis) for i in pins]
            pr0 = cm9_probes(*u0)
            cells = [(F(0), pr0[0]), (pr0[0], pr0[1]), (pr0[1], pr0[2]), (pr0[2], pr0[3]), (pr0[3], V)]
            max_gap = max(max_gap, pr0[1] - pr0[0], pr0[2] - pr0[1], pr0[3] - pr0[2])
            for s in sqs:
                if s.ss == 0:
                    continue
                Ms = sum((polygon_chord(s, axis, x) for x in pr0), F(0))
                if Ms < 1 and s.w <= W:
                    narrow_below_one += 1
                if Ms == 0:
                    zero_mass += 1
                p = s.centre(axis)
                if Ms < 1:
                    k = [j for j, (a, b) in enumerate(cells) if a < p < b]
                    assert len(k) == 1
                    a, b = cells[k[0]]
                    ph = 2*(s.w - (b - a))/(s.w*s.w - 1)
                    assert Ms >= ph
                    mg = Ms - ph
                    th1_min_margin = mg if th1_min_margin is None else min(th1_min_margin, mg)
                th1_instances += 1
            if any(sqs[i].w > W for i in pins):
                continue
            n_narrow_int += 1
            u = [sqs[i].centre(axis) for i in pins]
            pr = cm9_probes(*u)
            sums = [line_sum(sqs, axis, x) for x in pr]
            assert all(s <= V for s in sums)
            M = [sum((polygon_chord(s, axis, x) for x in pr), F(0)) for s in sqs]
            for i in narrow:
                if i not in pins:
                    assert M[i] >= 1, ('CM9 mass lemma instance fails', axis, order, i)
            # pinned offsets and profile h(d) = (W - 2d)/T
            offs = [(pins[0], pr[0]), (pins[0], pr[1]), (pins[1], pr[1]), (pins[1], pr[2]),
                    (pins[2], pr[2]), (pins[2], pr[3])]
            pinned = F(0)
            for i, x in offs:
                ch = polygon_chord(sqs[i], axis, x)
                dd = abs(x - sqs[i].centre(axis))
                assert ch >= (W - 2*dd)/TT
                pinned += ch
            assert pinned >= BB
            defs = sum((1 - M[z] for z in wide if z not in pins), F(0))
            assert defs >= SIGMA, ('Theorem A instance fails', axis, order)
            rows.append({'axis': 'xy'[axis], 'chain': order, 'probe_sums_float': [float(s) for s in sums],
                         'pinned_mass_float': float(pinned),
                         'wide_deficit_sum': str(defs), 'wide_deficit_sum_float': float(defs),
                         'wide_masses_float': {str(z): float(M[z]) for z in wide}})
    out['theorem1_instances_on_E1V_squares'] = th1_instances
    out['theorem1_min_margin_when_mass_below_1'] = None if th1_min_margin is None else str(th1_min_margin)
    out['max_probe_gap_over_all_chains'] = str(max_gap)
    out['max_probe_gap_float'] = float(max_gap)
    out['narrow_square_incidences_with_mass_below_1'] = narrow_below_one
    out['zero_mass_incidences'] = zero_mass
    assert max_gap > 1 and zero_mass > 0     # CM9's gap bounds fail once a pinned square is wide
    out['five_chains_total'] = n_all
    out['chains_with_narrow_interior'] = n_narrow_int
    out['theoremA_instances'] = rows
    # Lemma D on the narrow squares
    nch = {}
    for axis in (0, 1):
        nch['xy'[axis]] = sum(1 for comb in itertools.combinations(narrow, 5)
                              if chain_ok(sqs, comb, V, axis) is not None)
    out['narrow_five_chains'] = nch
    out['status'] = 'PASS'
    with open(HERE/'e1v_control.json', 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps(out, indent=1) + '\n')
    print('R4D capacities on E1V (positive control):', ctrl)
    print('Theorem 1 instances on E1V squares:', th1_instances, '; min margin when mass < 1:',
          None if th1_min_margin is None else float(th1_min_margin))
    print('max CM9-type probe gap over all chains:', float(max_gap), '; narrow incidences with mass<1:',
          narrow_below_one, '; zero-mass incidences:', zero_mass)
    print('E1V: admissible at V, m =', len(wide), '; five-chains:', n_all,
          '; with narrow interior:', n_narrow_int, '; narrow five-chains:', nch)
    for r in rows[:12]:
        print(r['axis'], r['chain'], 'probe sums', [round(v, 4) for v in r['probe_sums_float']],
              'pinned', round(r['pinned_mass_float'], 4), 'wide deficit sum', round(r['wide_deficit_sum_float'], 4))
    print('E1V CONTROL PASS')


if __name__ == '__main__':
    main()
