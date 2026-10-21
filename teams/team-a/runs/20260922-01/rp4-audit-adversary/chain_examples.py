"""Task (b): explicit rational five-chain examples at row F1 parameters with the
extra type-T square Q* at a chain ENDPOINT, followed through both grids exactly;
plus an abstract box configuration containing two different five-chains with
different interior members (why "reverse the same chain" is required).
Squares are (x, y, m) with rational rotation tan(theta/2)=m (exact_geom.py).
Replay: /opt/homebrew/bin/python3 chain_examples.py   -> chain_examples.json
"""
from fractions import Fraction as Fr
import json
from exact_geom import cs, verts, width, tan_tilt, interiors_disjoint, inside, vertical_chord
from trig_kernel import V, tan_enclosure, width_enclosure, ell, SQRT2_HI
from abstract_config_search import F_ROWS, Abstraction

row = F_ROWS[0]      # F1: delta = 1/64 rad, beta = 8.28 deg
ab = Abstraction(row)
H, R, S, b, E, ZH, ZR = ab.H, ab.R, ab.S, ab.b, ab.E, ab.ZH, ab.ZR
tan_delta = tan_enclosure('1/64', 'rad'); tan_beta = tan_enclosure('8.28', 'deg')

mT = Fr(7, 97)                       # T rotation: tan(theta)=2m/(1-m^2)
cT, qT = cs(mT); wT = cT + qT; hT = 1/wT
assert tan_delta[1] < qT/cT <= tan_beta[0], 'T tilt must lie in (delta, beta]'
wA = Fr(1); hA = Fr(1)               # A squares axis-parallel (tilt 0 <= delta)

def chain_positions(order):
    """order: list of 'A'/'T' for positions 1..5. Returns centres p_1<...<p_5 with the
    boxes touching (open projections disjoint, non-strict), p_1 at the left wall."""
    hs = [hA if t == 'A' else hT for t in order]; ws = [wA if t == 'A' else wT for t in order]
    p = [ws[0]/2]
    for j in range(1, 5): p.append(p[-1] + (hs[j-1] + hs[j])/2)
    return p, hs, ws

def follow(order, name, spread):
    p, hs, ws = chain_positions(order)
    # spread the chain slightly to the right so it is strictly inside the wall constraints
    p = [pi + spread*i for i, pi in enumerate(p)]
    cost = ws[0]/2 + hs[0]/2 + hs[1] + hs[2] + hs[3] + hs[4]/2 + ws[4]/2
    assert p[4] + ws[4]/2 <= V, 'chain must fit'
    # actual squares with disjoint interiors: stagger T's vertically
    y0 = Fr(2); sqs = []
    for stagger in (Fr(9, 10), Fr(1), Fr(11, 10), Fr(12, 10), Fr(13, 10)):
        sqs = []
        for i, t in enumerate(order):
            m = Fr(0) if t == 'A' else mT
            y = y0 + (stagger if i % 2 == 1 else Fr(0))
            sqs.append((p[i], y, m))
        pairs_ok = all(interiors_disjoint(sqs[i], sqs[j]) for i in range(5) for j in range(i+1, 5))
        if pairs_ok: break
    inside_ok = all(inside(sq, V) for sq in sqs)
    # box projections pairwise disjoint (open): p_{j+1}-p_j >= (h_j+h_{j+1})/2
    boxes_ok = all(p[j+1] - p[j] >= (hs[j] + hs[j+1])/2 for j in range(4))
    # pins for interior positions 2,3,4 (k=1,2,3)
    pins_ok = {k: ab.P[k][0] <= p[k] <= ab.P[k][1] for k in (1, 2, 3)}
    pins_ok_refl = {k: ab.P[k][0] <= V - p[4-k] <= ab.P[k][1] for k in (1, 2, 3)}
    iQ = order.index('T') if order[0] == 'T' else 4     # the endpoint T is Q*
    assert order.count('T') == 4 and iQ in (0, 4)
    c = (ab.cmin + ab.cmax)/2
    q = [c + j*S for j in range(4)]
    pQ = p[iQ]; KR = (pQ - ell(R, wT)/2, pQ + ell(R, wT)/2); proj = (pQ - wT/2, pQ + wT/2)
    vis_orig = [j for j in range(4) if KR[0] < q[j] < KR[1]]
    vis_refl = [j for j in range(4) if KR[0] < V - q[j] < KR[1]]   # reflected grid lines in original coordinates
    chords_orig = {j: str(vertical_chord(sqs[iQ], q[j])) for j in range(4)}
    chords_refl = {j: str(vertical_chord(sqs[iQ], V - q[j])) for j in range(4)}
    # pinned chords on q_k (original) and on V-q_k (reflected chain)
    pinned_orig = {k: str(vertical_chord(sqs[k], q[k])) for k in (1, 2, 3)}
    pinned_refl = {k: str(vertical_chord(sqs[4-k], V - q[k])) for k in (1, 2, 3)}
    forced = {'q3': str(q[3]), 'V-q3': str(V - q[3]), 'proj_contains_q3': proj[0] < q[3] < proj[1],
              'proj_contains_V-q3': proj[0] < V - q[3] < proj[1], '2q3-V': str(2*q[3] - V), 'sqrt2_hi': str(SQRT2_HI),
              'incompatible': 2*q[3] - V > SQRT2_HI}
    # capacity consequence: in the grid where Q* is visible on line j in {0,1,2}, the A-slot total drops to <=12
    def slots(vis):
        cap = [4, 3, 3, 3]
        for j in vis:
            if j == 0: cap[0] = 3
            elif j in (1, 2): cap[j] = 2
        return cap
    return {'name': name, 'order': order, 'T_rotation_m': str(mT), 'T_tan_tilt': str(qT/cT),
            'T_width': str(wT), 'T_box': str(hT), 'centres': [str(x) for x in p], 'squares': [tuple(map(str, s)) for s in sqs],
            'chain_cost': str(cost), 'vertical_stagger': str(stagger), 'chain_cost_le_V': cost <= V, 'boxes_disjoint_open_proj': boxes_ok,
            'squares_interiors_disjoint': pairs_ok, 'inside_container_V': inside_ok,
            'pins_hold_original': pins_ok, 'pins_hold_reflected_chain': pins_ok_refl,
            'phase_c': str(c), 'window': [str(ab.cmin), str(ab.cmax)], 'lines_q': [str(x) for x in q],
            'Qstar_index_in_chain(0-based)': iQ, 'Qstar_KR': [str(KR[0]), str(KR[1])], 'Qstar_projection': [str(proj[0]), str(proj[1])],
            'Qstar_visible_lines_original_grid': vis_orig, 'Qstar_visible_lines_reflected_grid': vis_refl,
            'Qstar_exact_chords_original_lines': chords_orig, 'Qstar_exact_chords_reflected_lines': chords_refl,
            'pinned_exact_chords_original': pinned_orig, 'pinned_exact_chords_reflected': pinned_refl,
            'A_slot_capacities_original': slots(vis_orig), 'A_slot_capacities_reflected': slots(vis_refl),
            'forced_lines': forced, 'R': str(R), 'H': str(H)}

ex1 = follow(['A', 'T', 'T', 'T', 'T'], 'ATTTT_Qstar_right_endpoint', Fr(1, 200))
ex2 = follow(['T', 'T', 'T', 'T', 'A'], 'TTTTA_Qstar_left_endpoint', Fr(1, 200))

# ---- two different five-chains with different interior members (abstract boxes) ----
# boxes (x-centre, y-centre, side). A_L, A_R axis-parallel unit boxes; T1..T4 boxes of side hT.
# T4 sits directly above T1 (same x-range) -> chains (A_L,T1,T2,T3,A_R) and (A_L,T4,T2,T3,A_R).
pA, hs, ws = chain_positions(['A', 'T', 'T', 'T', 'A'])
boxes = {'A_L': (pA[0], Fr(1), Fr(1)), 'T1': (pA[1], Fr(1), hT), 'T2': (pA[2], Fr(1), hT), 'T3': (pA[3], Fr(1), hT),
         'A_R': (pA[4], Fr(1), Fr(1)), 'T4': (pA[1], Fr(1) + wT + Fr(1, 100), hT)}
def xdisjoint(u, v):
    (x1, _, s1), (x2, _, s2) = boxes[u], boxes[v]; return abs(x1 - x2) >= (s1 + s2)/2
chains = {'chain1': ['A_L', 'T1', 'T2', 'T3', 'A_R'], 'chain2': ['A_L', 'T4', 'T2', 'T3', 'A_R']}
chain_valid = {k: all(xdisjoint(ch[i], ch[j]) for i in range(5) for j in range(i+1, 5)) for k, ch in chains.items()}
two_chain = {'boxes': {k: tuple(map(str, v)) for k, v in boxes.items()}, 'chains': chains, 'both_valid_five_chains': chain_valid,
             'interior_sets': {k: ch[1:4] for k, ch in chains.items()},
             'extra_T_if_this_chain_is_used': {'chain1': 'T4', 'chain2': 'T1'},
             'note': 'T1 and T4 are different squares with the same x-range (T4 stacked above T1, y-gap 1/100). Both chains satisfy Lemma lem:chain. If the reflected argument re-invoked the lemma and obtained the other chain, the "extra square" would change identity and the two forced-line conclusions would concern different squares. Reflecting the SAME chain keeps the interior set and hence Q*.'}

out = {'row': 'F1', 'examples': [ex1, ex2], 'two_chain_example': two_chain}
json.dump(out, open('chain_examples.json', 'w'), indent=1)
for ex in (ex1, ex2):
    print(ex['name'], '| cost<=V', ex['chain_cost_le_V'], '| boxes ok', ex['boxes_disjoint_open_proj'], '| squares disjoint', ex['squares_interiors_disjoint'],
          '| inside', ex['inside_container_V'], '| pins', ex['pins_hold_original'], ex['pins_hold_reflected_chain'])
    print('   Q* visible on original lines', ex['Qstar_visible_lines_original_grid'], 'reflected lines', ex['Qstar_visible_lines_reflected_grid'],
          '| A-slot caps orig', ex['A_slot_capacities_original'], 'refl', ex['A_slot_capacities_reflected'],
          '| forced (q3, V-q3) incompatible:', ex['forced_lines']['incompatible'])
    print('   Q* exact chords original lines', {k: float(Fr(v)) for k, v in ex['Qstar_exact_chords_original_lines'].items()},
          'reflected lines', {k: float(Fr(v)) for k, v in ex['Qstar_exact_chords_reflected_lines'].items()})
    print('   pinned exact chords original', {k: float(Fr(v)) for k, v in ex['pinned_exact_chords_original'].items()},
          'reflected', {k: float(Fr(v)) for k, v in ex['pinned_exact_chords_reflected'].items()}, 'H', float(H), 'R', float(R))
print('two-chain example valid:', chain_valid)
