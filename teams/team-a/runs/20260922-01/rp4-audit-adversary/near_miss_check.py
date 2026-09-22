"""Task (d), EXACT part. Reads a float candidate (near_miss_candidates_<row>.json,
written by the HEURISTIC discovery script), converts it to exact rational data
(centres rounded to 10^-6, rotations replaced by rational rotations
tan(theta/2)=m with the tilt kept inside the row's angle domain, checked
against the auditor's tan enclosures), then certifies exactly:
  * pairwise disjoint interiors (SAT, non-strict, touching allowed),
  * the exact minimal container side L' (translate so the min coordinates are 0),
  * L' - V (the exact near-miss distance, > 0 expected).
Then it evaluates the theorem's own abstraction on the exact packing with the
container side replaced by L' and by V, to name the step that kills it at V:
  * five-chain via the interval-graph colouring of the inscribed boxes (exact),
  * chain cost versus V (Lemma lem:chain), pins, and the wall/cover conditions.
Writes near_miss.json. Replay: /opt/homebrew/bin/python3 near_miss_check.py <row>
"""
from fractions import Fraction as Fr
import json, sys, math
from exact_geom import cs, verts, width, tan_tilt, interiors_disjoint, extent, check_packing, vertical_chord
from trig_kernel import V, tan_enclosure, width_enclosure, ell, e_fun
from abstract_config_search import F_ROWS, Abstraction

ROWS = {'F13': F_ROWS[12], 'F1': F_ROWS[0]}

def rational_rotation(theta, lo_tan, hi_tan):
    """rational m ~ tan(theta/2) such that tan(|tilt|)=2|m|/(1-m^2) lies in (lo_tan, hi_tan] (exact)."""
    sgn = 1 if theta >= 0 else -1
    for den in (10**6, 10**7, 10**8):
        m = Fr(round(abs(math.tan(theta/2))*den), den)
        t = 2*m/(1 - m*m)
        if lo_tan < t <= hi_tan: return sgn*m
    # fall back: midpoint of the allowed tan range
    tm = (lo_tan + hi_tan)/2 if lo_tan > 0 else hi_tan/2
    # solve 2m/(1-m^2)=tm approximately then verify
    mm = Fr(round((math.sqrt(1 + float(tm)**2) - 1)/float(tm)*10**8), 10**8)
    t = 2*mm/(1 - mm*mm); assert lo_tan < t <= hi_tan
    return sgn*mm

def five_chain(boxes):
    """boxes: list of (lo, hi) open x-projections. Greedy interval-graph colouring by
    left endpoint; returns (kind, chain indices): a colour class of size>=5 (pairwise
    disjoint open x-projections) or a 5-clique (pairwise intersecting), exactly."""
    order = sorted(range(len(boxes)), key=lambda i: boxes[i][0])
    colour = {}
    for i in order:
        used = {colour[j] for j in colour if boxes[j][1] > boxes[i][0] and boxes[j][0] < boxes[i][1]}
        k = 0
        while k in used: k += 1
        colour[i] = k
    classes = {}
    for i, k in colour.items(): classes.setdefault(k, []).append(i)
    big = [c for c in classes.values() if len(c) >= 5]
    if big: return 'x-chain', sorted(big[0], key=lambda i: boxes[i][0])
    return 'clique', None

def analyse(sqs, L, row):
    ab = Abstraction(row)
    n = len(sqs)
    ws = [width(s) for s in sqs]; hs = [1/w for w in ws]
    # x-direction boxes then y-direction boxes
    res = {}
    for axis in (0, 1):
        boxes = [(Fr(s[axis]) - hs[i]/2, Fr(s[axis]) + hs[i]/2) for i, s in enumerate(sqs)]
        kind, chain = five_chain(boxes)
        if chain:
            p = [Fr(sqs[i][axis]) for i in chain]; h = [hs[i] for i in chain]; w = [ws[i] for i in chain]
            # take the first five in order
            chain5 = chain[:5]; p = p[:5]; h = h[:5]; w = w[:5]
            cost = (w[0] + h[0])/2 + h[1] + h[2] + h[3] + (w[4] + h[4])/2
            types = ['A' if tan_tilt(sqs[i]) <= ab_tan_delta_hi else 'T' for i in chain5]
            res[f'axis{axis}'] = {'kind': kind, 'chain': chain5, 'types': types, 'centres': [str(x) for x in p],
                                  'cost': str(cost), 'cost_le_V': cost <= V, 'cost_le_Lprime': cost <= L,
                                  'interior_all_T': all(t == 'T' for t in types)}
        else:
            res[f'axis{axis}'] = {'kind': kind}
    return res

if __name__ == '__main__':
    rowname = sys.argv[1] if len(sys.argv) > 1 else 'F13'
    row = ROWS[rowname]; ab = Abstraction(row)
    d = json.load(open(f'near_miss_candidates_{rowname}.json'))['best']
    if d is None:
        json.dump({'row': rowname, 'status': 'no float candidate found'}, open('near_miss.json', 'w'), indent=1); print('no candidate'); sys.exit(0)
    delta_tan = tan_enclosure(row[1], row[2]); beta_tan = tan_enclosure(row[3], 'deg')
    ab_tan_delta_hi = delta_tan[1]
    sqs = []
    for i, (x, y, t) in enumerate(d['squares']):
        if i < 13: m = rational_rotation(t, Fr(-1), delta_tan[0]) if abs(t) > 1e-9 else Fr(0)   # A: tan(tilt) <= tan_lo(delta) -> tilt <= delta
        else:      m = rational_rotation(t, delta_tan[1], beta_tan[0])                           # T: tan_hi(delta) < tan(tilt) <= tan_lo(beta)
        sqs.append((Fr(round(x*10**6), 10**6), Fr(round(y*10**6), 10**6), m))
    xmin, xmax, ymin, ymax = extent(sqs)
    sqs = [(x - xmin, y - ymin, m) for x, y, m in sqs]
    Lp = max(xmax - xmin, ymax - ymin)
    bad_in, bad_pair = check_packing(sqs, Lp)
    tilt_ok = all(tan_tilt(s) <= delta_tan[0] for s in sqs[:13]) and all(delta_tan[1] < tan_tilt(s) <= beta_tan[0] for s in sqs[13:])
    out = {'row': rowname, 'float_L_reported': d['L'], 'exact_L_prime': str(Lp), 'exact_L_prime_float': float(Lp), 'L_prime_minus_V': str(Lp - V),
           'L_prime_minus_V_float': float(Lp - V), 'pairs_overlapping': bad_pair, 'outside_container': bad_in,
           'tilt_domain_ok': tilt_ok, 'squares_exact': [tuple(map(str, s)) for s in sqs],
           'is_admissible_packing_at_L_prime': (not bad_pair) and (not bad_in) and tilt_ok}
    out['theorem_abstraction'] = analyse(sqs, Lp, row)
    # which hypothesis of thm:four fails if V is replaced by L' (with the row's constants)?
    H, S, a, b, E = ab.H, ab.S, ab.a, ab.b, ab.E
    out['thm_four_conditions_with_V_replaced_by_Lprime'] = {
        '5H>L': 5*H > Lp, '2+a+2b>L': 2 + a + 2*b > Lp, 'R=L-4H<H': Lp - 4*H < H,
        'cover 4S>L-1+E': 4*S > Lp - 1 + E}
    json.dump(out, open('near_miss.json', 'w'), indent=1)
    print(rowname, 'exact L\' =', float(Lp), 'L\'-V =', float(Lp - V), 'admissible at L\':', out['is_admissible_packing_at_L_prime'],
          'overlaps', len(bad_pair), 'tilt ok', tilt_ok)
    print('abstraction:', json.dumps(out['theorem_abstraction'])[:600])
    print('thm:four conditions at L\':', out['thm_four_conditions_with_V_replaced_by_Lprime'])
