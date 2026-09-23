"""sc1-audit: adversarial probes of SAME_CELL Lemma 2 (no double poke in interior cells).  Exact rationals.

(P1) Exact-angle check of the lemma's CONCLUSION from its hypotheses: for interior cells (k,r) in {1,2}^2 and exact
     rational orientations theta (both signs, 0 < |theta| <= 45 deg, dense near 45 deg), compute the exact centre set
     {containment, eq:box with exact f, the 24 open rectangles (eq:rows + Lemma 1)} with the exact square (rho = 1), and
     test whether it meets any of the four open double-poke quadrants (exact w).  Lemma 2 predicts: never.
     (A finite set of angles: COMPUTED evidence consistent with the analytic proof, not a proof.)
     The smallest positive "distance" of the admissible set from the upper-right double-poke quadrant is reported as
     max over admissible extreme points of min(x - xr, y - yt) (negative = outside the open quadrant).
(P2) Load-bearing test: my robust leaf test WITHOUT the Lemma-2 quadrants on all interior-cell OK leaves (4 x 92) and on
     tiny boxes at (0, 45) deg.  If some leaf fails, Lemma 2 is load-bearing for the certificate.
Replay: /opt/homebrew/bin/python3 lemma2_probe.py   (writes out/lemma2_probe.json)
"""
import json, os
from fractions import Fraction as Fr
import sc1_exact as E

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', '..', '..', '..', 'archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-B')
out = {}


def exact_region(k, r, fr):
    w = abs(fr[0]) + abs(fr[1])
    A = {'wmin': w, 'fmin': E.ffun(w), 'fc': fr, 'rho': Fr(1)}
    return E.region(k, r, A, use_quadrants=False, use_rects=True), w


def quadrant_hits(pieces, k, r, w):
    """exact: does the closed region meet any of the four OPEN double-poke quadrants?  also the max depth."""
    xr = (k + 1) * E.s + E.d - w / 2; xl = k * E.s + w / 2; yt = (r + 1) * E.s + E.d - w / 2; yb = r * E.s + w / 2
    quads = [((-1, -xr), (-1, -yt)), ((1, xl), (1, yb)), ((1, xl), (-1, -yt)), ((-1, -xr), (1, yb))]
    hit = False; depth = None
    for (sx, cx), (sy, cy) in quads:
        for P in pieces:
            # clip P to the closed quadrant  sx*x <= cx,  sy*y <= cy
            Q = E.clip(P, (Fr(sx), Fr(0)), cx, False)
            Q = E.clip(Q, (Fr(0), Fr(sy)), cy, False) if Q else Q
            if Q and any(sx * p[0] < cx for p in Q) and any(sy * p[1] < cy for p in Q):
                hit = True
            for p in P:
                dd = min(cx - sx * p[0], cy - sy * p[1])     # > 0 iff p strictly inside the quadrant
                if depth is None or dd > depth:
                    depth = dd
    return hit, depth


# (P1)
angles = []
for num in list(range(1, 41422, 1500)) + list(range(41000, 41422, 20)) + [41420, 41421]:
    u = Fr(num, 100000)
    if (u + 1) ** 2 <= 2:                     # theta(u) <= 45 deg
        angles += [u, -u]
angles += [Fr(4060 - 4059, 4059 + 4060)]     # a frame close to the 4059/5741 diamond is covered by the list above too
P1 = {'angles': 0, 'cells': 0, 'hits': [], 'max_depth': None}
for k in (1, 2):
    for r in (1, 2):
        for u in angles:
            fr = E.frame(u)
            pieces, w = exact_region(k, r, fr)
            P1['angles'] += 1
            if not pieces:
                continue
            hit, depth = quadrant_hits(pieces, k, r, w)
            if hit:
                P1['hits'].append({'cell': [k, r], 'u': str(u)})
            if depth is not None and (P1['max_depth'] is None or depth > Fr(P1['max_depth'])):
                P1['max_depth'] = str(depth); P1['max_depth_float'] = float(depth); P1['argmax'] = [k, r, str(u)]
        P1['cells'] += 1
print('(P1) exact orientations tested: %d over 4 interior cells; double-poke hits: %d; max depth of admissible '
      'extreme points into a quadrant: %.3e (negative = never inside)' % (P1['angles'], len(P1['hits']), P1['max_depth_float']))
out['P1'] = P1

# (P2)
P2 = {'interior_OK_leaves': 0, 'fail_without_lemma2': 0, 'min_margin_without_lemma2': None, 'tiny_box_tests': []}
for k in (1, 2):
    for r in (1, 2):
        for l in open(os.path.join(SRC, 'cert_k%dr%d.jsonl' % (k, r))):
            o = json.loads(l)
            if o['status'] != 'OK':
                continue
            st, m = E.leaf_test(k, r, Fr(o['u1'][0]), Fr(o['u1'][1]), Fr(o['u2'][0]), Fr(o['u2'][1]), use_quadrants=False)
            P2['interior_OK_leaves'] += 1
            if st == 'FAIL':
                P2['fail_without_lemma2'] += 1
            if m is not None and (P2['min_margin_without_lemma2'] is None or m < Fr(P2['min_margin_without_lemma2'])):
                P2['min_margin_without_lemma2'] = str(m); P2['min_margin_without_lemma2_float'] = float(m)
u45 = Fr(41421, 100000)
for hw in (Fr(1, 10 ** 4), Fr(1, 10 ** 5), Fr(1, 10 ** 6)):
    for with_q in (False, True):
        st, m = E.leaf_test(1, 1, -hw, hw, u45 - hw, min(u45 + hw, E.UMAX), use_quadrants=with_q)
        P2['tiny_box_tests'].append({'cell': [1, 1], 'box_halfwidth_u': str(hw), 'lemma2': with_q, 'status': st,
                                     'margin_float': (float(m) if m is not None else None)})
        print('(P2) cell (1,1) tiny box half-width %s at (0,45) deg, Lemma 2 %s: %s margin %s'
              % (hw, 'ON ' if with_q else 'OFF', st, (float(m) if m is not None else None)))
print('(P2) interior OK leaves without Lemma 2: %d tested, %d fail; min margin %.4g'
      % (P2['interior_OK_leaves'], P2['fail_without_lemma2'], P2['min_margin_without_lemma2_float']))
out['P2'] = P2
json.dump(out, open(os.path.join(HERE, 'out', 'lemma2_probe.json'), 'w'), indent=1)
