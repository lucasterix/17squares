"""q4repair check_v1: independent exact re-check (own code, different formulation).

Instance checks (always):
  * pinned P2-019 bytes (git show at 76525b12) match INSTANCE.json sha256;
  * obstacle centres are the frozen decimal strings of the mapped records;
    rational frames are exactly unit and within 1e-8 rad of theta mod pi/2
    (float sanity only; the exact datum is the rational frame);
  * Q4 v2 contract: rational strings, L > 0, side 1 > 0, exact unit frames,
    every obstacle closed-contained in [0, V]^2, obstacles pairwise
    interior-disjoint (edge-line / cross-product formulation);
  * the extraction record: kept set, overlap edges, alpha, lexicographic-first
    maximum independent set, recomputed by bitmask brute force.
Witness checks (if extension_call.json holds a rational witness):
  * cos = (1-q^2)/(1+q^2), sin = 2q/(1+q^2), exact unit frame;
  * moving unit square closed-contained in [0, V]^2 and interior-disjoint
    from every obstacle; exact minimal edge-line clearances reported.
Writes RESULT.json.  Never run with python -O.
"""
import hashlib, json, math, os, subprocess, sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))


def need(cond, msg):
    if not cond:
        raise RuntimeError('CHECK FAILED: ' + msg)


def ccw_corners(x, y, c, s):
    return [(x + c * a - s * b, y + s * a + c * b) for a, b in ((F(-1, 2), F(-1, 2)), (F(1, 2), F(-1, 2)), (F(1, 2), F(1, 2)), (F(-1, 2), F(1, 2)))]


def cross(o, p, q):
    return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])


def edge_gap(A, B):
    """max over edges e of A of min over corners of B of the outward signed
    (unnormalised, unit edge length) distance.  >= 0 iff some edge line of A
    weakly separates B."""
    best = None
    for k in range(4):
        p, q = A[k], A[(k + 1) % 4]
        g = min(-cross(p, q, r) for r in B)
        best = g if best is None or g > best else best
    return best


def disjoint_interiors(A, B):
    ga, gb = edge_gap(A, B), edge_gap(B, A)
    return max(ga, gb) >= 0, max(ga, gb)


def in_box(C, V):
    return min(min(p[0], p[1], V - p[0], V - p[1]) for p in C)


def main():
    inst = json.load(open(os.path.join(HERE, 'INSTANCE.json'), encoding='utf-8'))
    src = inst['source']
    rec_b = subprocess.run(['git', '-C', REPO, 'show', src['commit'] + ':' + src['record']['path']], capture_output=True).stdout
    need(hashlib.sha256(rec_b).hexdigest() == src['record']['sha256'], 'record sha256')
    frozen = json.loads(rec_b)['best']['expanded']
    V = F(inst['V'])
    need(V == F(11689, 2500), 'V')
    qin = inst['q4_input']
    need(F(qin['L']) == V and F(qin['moving_side']) == 1, 'L / moving side')
    obs = []
    for idx, o in zip(inst['q4_obstacle_to_record_index'], qin['obstacles']):
        for key in ('x', 'y', 'cos', 'sin', 'side'):
            need(isinstance(o[key], str), 'rational strings')
        x, y, c, s = F(o['x']), F(o['y']), F(o['cos']), F(o['sin'])
        need(F(o['side']) == 1, 'side')
        need(c * c + s * s == 1, 'unit frame')
        need(o['x'] == str(F(frozen[idx][0])) and o['y'] == str(F(frozen[idx][1])), 'centre equals frozen decimal')
        th = float(frozen[idx][2])
        d = (math.atan2(float(s), float(c)) - th) % (math.pi / 2)
        need(min(d, math.pi / 2 - d) < 1e-8, 'frame close to frozen angle mod pi/2')
        obs.append(ccw_corners(x, y, c, s))
    contract = {'rational_strings': True, 'L_positive': V > 0, 'moving_side_positive': True, 'unit_frames_exact': True}
    wall_min = min(in_box(C, V) for C in obs)
    need(wall_min >= 0, 'obstacle wall containment')
    pair_min = None
    for i in range(len(obs)):
        for j in range(i + 1, len(obs)):
            ok, g = disjoint_interiors(obs[i], obs[j])
            need(ok, 'obstacles %d,%d overlap' % (i, j))
            pair_min = g if pair_min is None or g < pair_min else pair_min
    contract.update({'obstacles_contained': True, 'obstacles_pairwise_interior_disjoint': True,
                     'min_obstacle_wall_clearance': float(wall_min), 'min_obstacle_pair_edge_gap': float(pair_min)})
    # extraction record, recomputed from the INSTANCE frames of all 17 squares
    allsq = {}
    for ch in inst['float_to_rational_changes']:
        allsq[ch['index']] = ccw_corners(F(ch['x']), F(ch['y']), F(ch['cos']), F(ch['sin']))
    kept = [i for i in range(17) if in_box(allsq[i], V) >= 0]
    need(kept == inst['containment']['kept'], 'kept set')
    edges = [[i, j] for a, i in enumerate(kept) for j in kept[a + 1:] if not disjoint_interiors(allsq[i], allsq[j])[0]]
    need(edges == inst['overlap_graph']['edges'], 'edge set')
    n = len(kept)
    nb = [0] * n
    for i, j in edges:
        a, b = kept.index(i), kept.index(j)
        nb[a] |= 1 << b
        nb[b] |= 1 << a
    alpha, best, count = -1, None, 0
    for mask in range(1 << n):
        if any((mask >> a) & 1 and mask & nb[a] for a in range(n)):
            continue
        sz = bin(mask).count('1')
        tup = tuple(kept[a] for a in range(n) if (mask >> a) & 1)
        if sz > alpha:
            alpha, best, count = sz, tup, 1
        elif sz == alpha:
            count += 1
            best = min(best, tup)
    need(alpha == inst['mis']['alpha'] and list(best) == inst['mis']['chosen_indices'] and count == inst['mis']['number_of_maximum_independent_sets'], 'MIS')
    result = {'schema': 'q4repair_result_v1', 'instance_sha256': hashlib.sha256(open(os.path.join(HERE, 'INSTANCE.json'), 'rb').read()).hexdigest(),
              'contract_check': contract, 'extraction_recheck': {'kept': kept, 'edges': edges, 'alpha': alpha, 'mis': list(best), 'n_max_sets': count}}
    ext_path = os.path.join(HERE, 'extension_call.json')
    if os.path.exists(ext_path):
        ext = json.load(open(ext_path, encoding='utf-8'))
        result['extension'] = {k: ext.get(k) for k in ('origin_main', 'capped', 'returncode', 'elapsed_s', 'child_cpu_s_os', 'solver_status', 'solver_complete', 'solver_output_sha256', 'stats')}
        result['extension']['frontier'] = ext.get('frontier')
        w = ext.get('witness')
        if ext.get('solver_status') == 'feasible' and w is not None:
            if 'q' not in w:
                result['witness_recheck'] = 'NOT PERFORMED: algebraic witness; own exact check needs algebraic arithmetic'
                result['outcome'] = 'tool-reported feasible, not rechecked'
            else:
                q, x, y, c, s = (F(w[k]) for k in ('q', 'x', 'y', 'cos', 'sin'))
                need(c == (1 - q * q) / (1 + q * q) and s == 2 * q / (1 + q * q) and c * c + s * s == 1, 'witness frame')
                M = ccw_corners(x, y, c, s)
                wc = in_box(M, V)
                need(wc >= 0, 'witness containment')
                gaps = []
                for k, C in enumerate(obs):
                    ok, g = disjoint_interiors(M, C)
                    need(ok, 'witness overlaps obstacle %d' % k)
                    gaps.append(g)
                kmin = min(range(len(gaps)), key=lambda k: gaps[k])
                result['witness_recheck'] = {'status': 'PASS', 'x': str(x), 'y': str(y), 'q': str(q), 'cos': str(c), 'sin': str(s),
                                             'angle_rad_float': math.atan2(float(s), float(c)),
                                             'wall_clearance': str(wc), 'min_edge_gap': str(gaps[kmin]), 'min_edge_gap_obstacle': kmin,
                                             'contacts_obstacles_zero_gap': [k for k, g in enumerate(gaps) if g == 0],
                                             'wall_contact': wc == 0}
                result['outcome'] = 'one unit square added, exactly rechecked'
        elif ext.get('solver_status') == 'infeasible' and ext.get('solver_complete') is True:
            result['outcome'] = 'complete fixed-obstacle infeasibility certificate reported by Q4 v2'
        else:
            result['outcome'] = 'INCOMPLETE'
    with open(os.path.join(HERE, 'RESULT.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(result, indent=1) + '\n')
    print(json.dumps({k: result[k] for k in result if k not in ('extension',)}, indent=1)[:3000])


if __name__ == '__main__':
    main()
