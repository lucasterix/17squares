"""Task 5: packing-dependent probes q1=(u1+u2)/2, q2=(u2+u3)/2 over the pin box (eq:pins).

For each MP row: all 8 corners of the pin box plus 300 seeded random exact rational
interior points (sampling; labelled as such).  Rigour comes from the corners: every
quantity checked below is an affine function of (u1,u2,u3) (q1-q0, q2-q1, q3-q2, u1-q0,
q3-u3, g1, g2, (g1+g2)/2), so its maximum over the box is attained at a corner;
min(g1,g2) <= (g1+g2)/2 handles the six-T case.  The pin box is a superset of the pinned
triples of actual chains (it ignores the separations u_{k+1}-u_k >= b), so checking it
is sufficient.

Checked per point: ordering q0<q1<q2<q3; gap inequalities q1-q0 < S, q2-q1 < S, q3-q2 < S;
T-chord distances u1-q0 < L_R/2, q3-u3 < L_R/2, g1/2 < L_R/2, g2/2 < L_R/2; strong middle
chords (MP6: min(g1,g2) < L_J; MP7: g1 < L_J and g2 < L_J).  Geometric replay: exact
rational rotations with tilt in (delta, beta] (w < w_beta_lo certified) are placed at
the extreme distances found, and the interior chord on the probe line is computed by
exact polygon intersection and compared with R and J.

Replay: /opt/homebrew/bin/python3 probe_dependence.py -> probe_dependence.json
"""
import itertools
import json
import math
import random
from fractions import Fraction as Fr
from math import gcd
from pathlib import Path

import my_kernel as K
from window_geometry_check import interior_chord, square_vertices

HERE = Path(__file__).resolve().parent
V = Fr(11689, 2500)
EPS = Fr(1, 10**6)
R, J = V - 4, (V - 3) / 2
ROWS = {
    'MP6a': dict(mode=6, delta=('1/64', 'rad'), beta='817/100', b=Fr(176684463, 200000000),
                 S=Fr(492128691, 500000000), E=Fr(120161, 10**9), LR=Fr(470945181, 500000000), LJ=Fr(896257547, 10**9)),
    'MP6b': dict(mode=6, delta=('24/5', 'deg'), beta='817/100', b=Fr(176684463, 200000000),
                 S=Fr(182680391, 200000000), E=Fr(3213671, 10**9), LR=Fr(470945181, 500000000), LJ=Fr(896257547, 10**9)),
    'MP7a': dict(mode=7, delta=('1/64', 'rad'), beta='391/50', b=Fr(44374951, 50000000),
                 S=Fr(492128691, 500000000), E=Fr(120161, 10**9), LR=Fr(944625337, 10**9), LJ=Fr(900897487, 10**9)),
    'MP7b': dict(mode=7, delta=('21/4', 'deg'), beta='391/50', b=Fr(44374951, 50000000),
                 S=Fr(45253551, 50000000), E=Fr(3811217, 10**9), LR=Fr(944625337, 10**9), LJ=Fr(900897487, 10**9)),
}


def rational_rotations_between(wlo, whi):
    """Exact Pythagorean rotations with wlo < w < whi (discovery by floats, certified exactly)."""
    res = []
    for m in range(2, 300):
        for n in range(1, m):
            if gcd(m, n) == 1 and (m - n) % 2 == 1 and n * 2.414 < m:
                c = Fr(m * m - n * n, m * m + n * n)
                s = Fr(2 * m * n, m * m + n * n)
                if wlo < c + s < whi:
                    res.append((c + s, c, s))
    res.sort()
    if not res:
        return []
    pick = [res[0], res[len(res) // 2], res[-1]]
    return [(c, s) for _, c, s in pick]


def evaluate(u, r):
    b, S, E, LR, LJ, mode = r['b'], r['S'], r['E'], r['LR'], r['LJ'], r['mode']
    q0, q3 = 1 - E - EPS, V - 1 + E + EPS
    q1, q2 = (u[0] + u[1]) / 2, (u[1] + u[2]) / 2
    g1, g2 = u[1] - u[0], u[2] - u[1]
    vals = {
        'q1-q0': q1 - q0, 'q2-q1': q2 - q1, 'q3-q2': q3 - q2,
        'u1-q0': u[0] - q0, 'q3-u3': q3 - u[2], 'g1': g1, 'g2': g2, 'avg_g': (g1 + g2) / 2,
        'min_g': min(g1, g2),
    }
    ok = q0 < q1 < q2 < q3 and vals['q1-q0'] < S and vals['q2-q1'] < S and vals['q3-q2'] < S
    ok &= vals['u1-q0'] < LR / 2 and vals['q3-u3'] < LR / 2 and g1 / 2 < LR / 2 and g2 / 2 < LR / 2
    ok &= u[0] > q0 and u[2] < q3
    if mode == 6:
        ok &= vals['min_g'] < LJ and vals['avg_g'] < LJ
    else:
        ok &= g1 < LJ and g2 < LJ
    return ok, vals


def main():
    rng = random.Random(20260923)
    out = {'rows': {}}
    allok = True
    for name, r in ROWS.items():
        b = r['b']
        P = [(1 + Fr(2 * k - 1, 2) * b, V - 1 - Fr(7 - 2 * k, 2) * b) for k in (1, 2, 3)]
        corners = list(itertools.product(*P))
        interior = [tuple(lo + (hi - lo) * Fr(rng.randrange(1, 10**6), 10**6) for lo, hi in P) for _ in range(300)]
        rec = {'corner_count': 8, 'interior_samples': 300, 'all_pass': True, 'extremes': {}}
        ext = {}
        for tag, pts in (('corner', corners), ('interior', interior)):
            for u in pts:
                ok, vals = evaluate(u, r)
                rec['all_pass'] &= ok
                for k, v in vals.items():
                    if k not in ext or v > ext[k][0]:
                        ext[k] = (v, tag, [str(x) for x in u])
        # extremes over corners are the suprema over the box for affine quantities
        caps = {'q1-q0': r['S'], 'q2-q1': r['S'], 'q3-q2': r['S'], 'u1-q0': r['LR'] / 2, 'q3-u3': r['LR'] / 2,
                'g1': r['LJ'] if r['mode'] == 7 else r['LR'], 'g2': r['LJ'] if r['mode'] == 7 else r['LR'],
                'avg_g': r['LJ'], 'min_g': r['LJ']}
        for k, (v, tag, u) in ext.items():
            rec['extremes'][k] = {'max': str(v), 'attained_at': tag, 'u': u, 'bound': str(caps[k]),
                                  'slack': str(caps[k] - v)}
            rec['all_pass'] &= tag == 'corner' or k == 'min_g'  # affine maxima must occur at corners
        # geometric replay of T chords at the extreme distances with exact rotations of tilt in (delta, beta]
        wdl, wdh = K.width_encl(*r['delta'])
        wbl, wbh = K.width_encl(r['beta'], 'deg')
        rots = rational_rotations_between(wdh, wbl)
        geo = []
        dR = max(Fr(ext['u1-q0'][0]), Fr(ext['q3-u3'][0]), Fr(ext['g1'][0]) / 2, Fr(ext['g2'][0]) / 2)
        dJ = Fr(ext['avg_g'][0]) / 2 if r['mode'] == 6 else max(Fr(ext['g1'][0]), Fr(ext['g2'][0])) / 2
        for c, s in rots:
            for sc, ss in ((c, s), (c, -s)):
                verts = square_vertices(Fr(0), Fr(0), sc, ss)
                chR = interior_chord(verts, dR)
                chJ = interior_chord(verts, dJ)
                geo.append({'w': str(c + s), 'sign': 1 if ss > 0 else -1, 'chord_at_max_R_distance_minus_R': str(chR - R),
                            'chord_at_max_J_distance_minus_J': str(chJ - J)})
                rec['all_pass'] &= chR > R and chJ > J
        rec['geometric_T_chords'] = geo
        rec['max_R_distance'] = str(dR)
        rec['max_J_distance'] = str(dJ)
        rec['verdict'] = 'PASS' if rec['all_pass'] else 'FAIL'
        allok &= rec['all_pass']
        out['rows'][name] = rec
        print(name, rec['verdict'], 'min slack', min(float(Fr(e['slack'])) for e in rec['extremes'].values()),
              'at', min(rec['extremes'], key=lambda k: Fr(rec['extremes'][k]['slack'])),
              '| T rotations', len(geo), 'min chord-R', min(float(Fr(g['chord_at_max_R_distance_minus_R'])) for g in geo),
              'min chord-J', min(float(Fr(g['chord_at_max_J_distance_minus_J'])) for g in geo))
    out['overall'] = 'PASS' if allok else 'FAIL'
    (HERE / 'probe_dependence.json').write_text(json.dumps(out, indent=1) + '\n')
    print('OVERALL', out['overall'])


if __name__ == '__main__':
    main()
