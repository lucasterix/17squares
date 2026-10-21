"""Task 4: nonuniform coverage lemma (lem:cover), exact edge cases.

Part A (exhaustive, a proof for each probe set): an open interval K=(al,om) that misses
all four probes lies in one of the five closed cells (-inf,q0], [q0,q1], [q1,q2],
[q2,q3], [q3,inf) (open interval, probes may sit on its endpoints).  Cell 0 forces
om <= q0 < 1-E, cell 4 forces al >= q3 > V-1+E, a middle cell forces om-al <= gap < S.
For each MP row and each of the 8 corners of the pin box (eq:pins) the three
families are decided exactly; no missing admissible interval exists.

Part B (sharpness, exact counterexamples to weakened hypotheses): q0 = 1-E, q3 = V-1+E,
or a gap equal to S each admit an admissible interval missing all probes.  The
certificate rows satisfy the strict versions with the named margins.

Part C (endpoint grid): intervals with length exactly S (and S + 10^-12) whose endpoints
are placed on probes, on 1-E, on V-1+E, and 10^-12 off them; all admissible ones
contain a probe.  Also actual A-square windows: w on a rational grid of [1, w_delta_lo]
(tilt <= delta), centres p in [w/2, V-w/2] including both walls and every position at
which a window endpoint lands on a probe; each window contains a probe.

Replay: /opt/homebrew/bin/python3 coverage_edge_cases.py -> coverage_edge_cases.json
"""
import itertools
import json
from fractions import Fraction as Fr
from pathlib import Path

import my_kernel as K

HERE = Path(__file__).resolve().parent
V = Fr(11689, 2500)
EPS = Fr(1, 10**6)
ROWS = {
    'MP6a': dict(delta=('1/64', 'rad'), b=Fr(176684463, 200000000), S=Fr(492128691, 500000000), E=Fr(120161, 10**9)),
    'MP6b': dict(delta=('24/5', 'deg'), b=Fr(176684463, 200000000), S=Fr(182680391, 200000000), E=Fr(3213671, 10**9)),
    'MP7a': dict(delta=('1/64', 'rad'), b=Fr(44374951, 50000000), S=Fr(492128691, 500000000), E=Fr(120161, 10**9)),
    'MP7b': dict(delta=('21/4', 'deg'), b=Fr(44374951, 50000000), S=Fr(45253551, 50000000), E=Fr(3811217, 10**9)),
}


def pins(b):
    return [(1 + Fr(2 * k - 1, 2) * b, V - 1 - Fr(7 - 2 * k, 2) * b) for k in (1, 2, 3)]


def probes(u, E):
    return [1 - E - EPS, (u[0] + u[1]) / 2, (u[1] + u[2]) / 2, V - 1 + E + EPS]


def admissible(al, om, S, E):
    return om - al >= S and al <= V - 1 + E and om >= 1 - E


def contains_probe(al, om, q):
    return any(al < x < om for x in q)


def cell_decision(q, S, E):
    """Exact decision of the three missing-interval families (Part A)."""
    ok = q[0] < q[1] < q[2] < q[3]
    ok &= q[0] < 1 - E            # cell 0: om <= q0 < 1-E violates om >= 1-E
    ok &= q[3] > V - 1 + E        # cell 4: al >= q3 > V-1+E violates al <= V-1+E
    gaps = [q[j + 1] - q[j] for j in range(3)]
    ok &= all(g < S for g in gaps)  # middle cells: length <= gap < S
    return ok, min(S - g for g in gaps)


def main():
    out = {'rows': {}}
    allok = True
    tiny = Fr(1, 10**12)
    for name, r in ROWS.items():
        b, S, E = r['b'], r['S'], r['E']
        P = pins(b)
        rec = {'corners': 0, 'partA_all_corners': True, 'min_gap_slack_over_corners': None,
               'partB_sharpness_counterexamples': {}, 'partC_grid_intervals': 0, 'partC_all_contain': True,
               'actual_windows_tested': 0, 'actual_windows_all_contain': True}
        slack = None
        corners = list(itertools.product(*P))
        for u in corners:
            q = probes(u, E)
            ok, sl = cell_decision(q, S, E)
            rec['corners'] += 1
            rec['partA_all_corners'] &= ok
            slack = sl if slack is None else min(slack, sl)
            # Part C: endpoint grid
            specials = q + [1 - E, V - 1 + E]
            ends = set()
            for x in specials:
                for d in (-tiny, 0, tiny):
                    ends.add(x + d)
            for al in ends:
                for L in (S, S + tiny):
                    for (a0, o0) in ((al, al + L), (al - L, al)):
                        if admissible(a0, o0, S, E):
                            rec['partC_grid_intervals'] += 1
                            if not contains_probe(a0, o0, q):
                                rec['partC_all_contain'] = False
            # actual A windows (H = 1): w grid in [1, w_delta_lo]
            wdl, _ = K.width_encl(*r['delta'])
            for kw in range(0, 11):
                w = 1 + (wdl - 1) * kw / 10
                ell = K.ell(1, w)
                ps = {w / 2, V - w / 2, V / 2}
                for x in q:
                    ps |= {x - ell / 2, x + ell / 2, x - ell / 2 + tiny, x + ell / 2 - tiny}
                ps |= {w / 2 + (V - w) * k / 40 for k in range(41)}
                for p in ps:
                    if w / 2 <= p <= V - w / 2:
                        rec['actual_windows_tested'] += 1
                        if not contains_probe(p - ell / 2, p + ell / 2, q):
                            rec['actual_windows_all_contain'] = False
        rec['min_gap_slack_over_corners'] = str(slack)
        # Part B: weaken each strict hypothesis to equality -> exact counterexample interval
        u = tuple(x[0] for x in P)
        q = probes(u, E)
        qB = [1 - E, q[1], q[2], q[3]]
        K0 = (1 - E - S, 1 - E)
        rec['partB_sharpness_counterexamples']['q0=1-E'] = admissible(*K0, S, E) and not contains_probe(*K0, qB)
        qB = [q[0], q[1], q[2], V - 1 + E]
        K3 = (V - 1 + E, V - 1 + E + S)
        rec['partB_sharpness_counterexamples']['q3=V-1+E'] = admissible(*K3, S, E) and not contains_probe(*K3, qB)
        qB = [q[0], q[1], q[1] + S, q[1] + S + Fr(1, 10)]
        KB = (q[1], q[1] + S)
        rec['partB_sharpness_counterexamples']['gap=S'] = admissible(*KB, S, E) and not contains_probe(*KB, qB)
        good = rec['partA_all_corners'] and rec['partC_all_contain'] and rec['actual_windows_all_contain'] and \
            all(rec['partB_sharpness_counterexamples'].values())
        rec['verdict'] = 'PASS' if good else 'FAIL'
        allok &= good
        out['rows'][name] = rec
        print(name, rec['verdict'], 'corners', rec['corners'], 'min gap slack', float(slack),
              'grid', rec['partC_grid_intervals'], 'windows', rec['actual_windows_tested'],
              'sharpness', rec['partB_sharpness_counterexamples'])
    out['note'] = ('Part A is an exact proof of lem:cover for each corner probe set; lem:cover itself is a '
                   'one-line argument valid for all probe sets satisfying its strict hypotheses (see REPORT.md). '
                   'No genericity assumption enters: probes on window endpoints are simply not counted, and the '
                   'strict hypotheses (q0<1-E, q3>V-1+E, gaps<S) are exactly what Part B shows to be necessary.')
    out['overall'] = 'PASS' if allok else 'FAIL'
    (HERE / 'coverage_edge_cases.json').write_text(json.dumps(out, indent=1) + '\n')
    print('OVERALL', out['overall'])


if __name__ == '__main__':
    main()
