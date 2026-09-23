"""Independent exact re-verification of the six cm9-evade witnesses (adversary cm9-evade-adv).

Replay (repository root):  python teams/team-b/runs/20260923-01/cm9-evade-adv/adv_witness.py
Writes adv_witness.json next to this file.  Exact Fractions only; floats only in printout.

For each witness and for BOTH orientation conventions (sgn = +1, -1):
  widths, number of wide squares (width > W), containment in [0,L]^2,
  declared five-chain (pairwise disjoint open box x-projections),
  pairwise box disjointness (R4, R4D), max number of narrow squares with pairwise
  disjoint open box projections in x and in y,
  exact infimum of (section - sum of interior chords) over every line of the
  families V, H (all relaxations) and D+, D- (R4D; also reported for others),
  overlapping pairs (SAT) and an exact point in both open interiors for each,
  CM9 probes/pinned mass/four-probe masses for the declared chain.
"""
import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from adv_kernel import (Sq, W, V, K, family_check, contained, proj_disjoint, boxes_disjoint,
                        max_disjoint, sat_overlap, sat_depth, overlap_point, four_probe_mass,
                        cm9_probes, phi, ffmt)

WDIR = os.path.join(HERE, '..', 'cm9-evade')
NAMES = ['R4D_m1_L466', 'R4D_m1_V', 'R4_m1_L466', 'R4_m1_V',
         'R3diag_m1_caseC_L462', 'R3diag_m1_caseA_V']
REQ = {'R4D': ['V', 'H', 'D+', 'D-'], 'R4': ['V', 'H'], 'R3diag': ['V', 'H']}


def check(name, sgn):
    d = json.load(open(os.path.join(WDIR, 'witness_' + name + '.json'), encoding='utf-8'))
    L = F(d['L'])
    sqs = [Sq(s['tau'], s['cx'], s['cy'], sgn, i) for i, s in enumerate(d['squares'])]
    rel = d['relaxation']
    out = {'name': name, 'sgn': sgn, 'relaxation': rel, 'L': str(L), 'n': len(sqs)}
    assert len(sqs) == 17
    wide = [q.idx for q in sqs if q.w > W]
    out['wide'] = wide
    out['wide_width'] = [str(sqs[i].w) for i in wide]
    out['contained'] = all(contained(q, L) for q in sqs)
    ch = d['chain_x']
    out['chain_ok'] = (len(set(ch)) == 5 and
                       all(proj_disjoint(sqs[i], sqs[j], 0) for i in ch for j in ch if i < j))
    chs = sorted(ch, key=lambda i: sqs[i].C[0])
    pinned = chs[1:4]
    out['chain_sorted'] = chs
    out['wide_is_middle_pinned'] = (len(wide) == 1 and wide[0] == chs[2])
    out['pinned_narrow'] = all(sqs[i].w <= W for i in pinned)
    bd = [(i, j) for i in range(17) for j in range(i + 1, 17) if not boxes_disjoint(sqs[i], sqs[j])]
    out['box_overlap_pairs'] = len(bd)
    narrow = [q for q in sqs if q.w <= W]
    out['narrow_max_disjoint_x'] = max_disjoint(narrow, 0)
    out['narrow_max_disjoint_y'] = max_disjoint(narrow, 1)
    out['all_max_disjoint_x'] = max_disjoint(sqs, 0)
    out['all_max_disjoint_y'] = max_disjoint(sqs, 1)
    fam = {}
    for f in ['V', 'H', 'D+', 'D-']:
        sl, where, sup = family_check(sqs, f, L)
        fam[f] = {'min_slack': str(sl), 'min_slack_float': float(sl), 'where': str(where),
                  'sup_sum_float': float(sup), 'ok': sl >= 0}
    out['families'] = fam
    out['required_families'] = REQ[rel]
    out['relaxation_ok'] = (out['contained'] and out['chain_ok'] and
                            all(fam[f]['ok'] for f in REQ[rel]) and
                            (rel == 'R3diag' or len(bd) == 0))
    ov = []
    for i in range(17):
        for j in range(i + 1, 17):
            s1 = sat_overlap(sqs[i], sqs[j])
            z = overlap_point(sqs[i], sqs[j])
            assert s1 == (z is not None), ('SAT/clip disagree', i, j)
            if z is not None:
                ov.append({'pair': [i, j], 'kind': ('W' if sqs[i].w > W else 'N') + ('W' if sqs[j].w > W else 'N'),
                           'point': [str(z[0]), str(z[1])], 'depth_float': float(sat_depth(sqs[i], sqs[j]))})
    out['overlaps'] = ov
    # CM9 probes along x for the declared chain (container enlarged to [0,V]^2)
    u = [sqs[i].C[0] for i in pinned]
    pr = cm9_probes(*u)
    out['probes'] = [str(p) for p in pr]
    out['probes_ordered'] = all(0 < pr[k] < pr[k + 1] for k in range(3)) and pr[3] < V
    cells = [pr[0]] + [pr[k + 1] - pr[k] for k in range(3)] + [V - pr[3]]
    out['cells_float'] = [float(c) for c in cells]
    masses = {q.idx: four_probe_mass(q, pr) for q in sqs}
    q = K['q']
    # pinned mass: first pinned at q0,q1; second at q1,q2; third at q2,q3
    from adv_kernel import chord_axis
    pm = (chord_axis(sqs[pinned[0]], 0, pr[0]) + chord_axis(sqs[pinned[0]], 0, pr[1]) +
          chord_axis(sqs[pinned[1]], 0, pr[1]) + chord_axis(sqs[pinned[1]], 0, pr[2]) +
          chord_axis(sqs[pinned[2]], 0, pr[2]) + chord_axis(sqs[pinned[2]], 0, pr[3]))
    out['pinned_mass'] = str(pm)
    out['pinned_mass_minus_B'] = str(pm - K['B'])
    out['pinned_mass_minus_B_float'] = float(pm - K['B'])
    unp = [i for i in range(17) if i not in pinned]
    out['narrow_unpinned_min_mass'] = str(min((masses[i] for i in unp if sqs[i].w <= W), default=None))
    out['wide_mass'] = [str(masses[i]) for i in wide]
    tot = sum(masses.values(), F(0))
    out['four_probe_total_minus_4V'] = float(tot - 4 * V)
    if len(wide) == 1 and out['pinned_narrow']:
        z = sqs[wide[0]]
        a = min(z.C[0] - z.w / 2, L - z.C[0] - z.w / 2)
        bound = (1 - K['sigma']) * (z.w ** 2 - 1) / 2 - z.w + q
        out['thmA'] = {'M_Z': str(masses[z.idx]), 'M_Z_le_1_minus_sigma': masses[z.idx] <= 1 - K['sigma'],
                       'wall_gap': str(a), 'wall_gap_float': float(a), 'bound_float': float(bound),
                       'gap_le_bound': a <= bound,
                       'sum_all_masses_ge_14_minus_m_plus_B_plus_MZ': None}
    return out


def main():
    res = []
    allok = True
    for name in NAMES:
        for sgn in (1, -1):
            r = check(name, sgn)
            res.append(r)
            fam = r['families']
            print(f"{name:22s} sgn={sgn:+d} rel={r['relaxation']:6s} L={ffmt(F(r['L']),5)} wide={r['wide']} "
                  f"w={[ffmt(F(x),5) for x in r['wide_width']]} cont={r['contained']} chain={r['chain_ok']} "
                  f"boxov={r['box_overlap_pairs']} ok={r['relaxation_ok']}")
            print("   slack V/H/D+/D-: " + " ".join(f"{f}:{fam[f]['min_slack_float']:.6f}" for f in fam) +
                  f"   overlaps={len(r['overlaps'])} (NN={sum(o['kind']=='NN' for o in r['overlaps'])},"
                  f" WN={sum(o['kind']!='NN' for o in r['overlaps'])}) maxdepth="
                  f"{max([o['depth_float'] for o in r['overlaps']] or [0]):.4f}")
            print(f"   chain_sorted={r['chain_sorted']} wide_middle_pinned={r['wide_is_middle_pinned']} "
                  f"pinned_narrow={r['pinned_narrow']} narrow5x={r['narrow_max_disjoint_x']} "
                  f"narrow5y={r['narrow_max_disjoint_y']} all5x={r['all_max_disjoint_x']} all5y={r['all_max_disjoint_y']}")
            print(f"   probes_ordered={r['probes_ordered']} cells={[round(c,4) for c in r['cells_float']]} "
                  f"pinned-B={r['pinned_mass_minus_B_float']:.3e} narrow_unpinned_min_mass="
                  f"{ffmt(F(r['narrow_unpinned_min_mass']),5)} wide_mass={[ffmt(F(x),5) for x in r['wide_mass']]}")
            if 'thmA' in r:
                print(f"   ThmA: {r['thmA']}")
            ok = (r['relaxation_ok'] and len(r['wide']) == 1 and len(r['overlaps']) > 0)
            allok &= ok
    with open(os.path.join(HERE, 'adv_witness.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(res, fh, indent=1)
    print('ADV WITNESS: ALL SIX PASS UNDER BOTH CONVENTIONS' if allok else 'ADV WITNESS: SOME CHECK FAILED')


if __name__ == '__main__':
    main()
