"""adv_points.py -- exact point evaluations (worker rti-flow-adv).

  python adv_points.py grid      for every family and mode, tau in {tau0/3, tau0}: flow by the sweep
                                 (adv_geo) AND projections by the polygon method (adv_poly) must agree
  python adv_points.py prodpts   the producer's exact split points (read as DATA from
                                 ../rti-flow/logs/flow_cert_<F>.json, point pieces): sweep flow there
  python adv_points.py phases    exact coupling-gain spot check at tau0: phases {0,1/3,2/3}^2 (and
                                 {1/4,3/4} for alpha) for H4 S0, A@E1 S0, H2 S1, A@E1p S1
Writes logs/points_<what>.json.
"""
from fractions import Fraction as Fr
import json
import os
import sys
import time

import adv_fam as F
import adv_flow as A
import adv_geo as G
import adv_poly as P
from adv_geo import CTX
from adv_k import KE

HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.join(HERE, '..', 'rti-flow', 'logs')
EXPECT = {  # the producer's Table 1 (flow values)
    ('H1', 'S0'): 7, ('H1', 'S1'): 9, ('H1', 'S2'): 9,
    ('H2', 'S0'): 7, ('H2', 'S1'): 9, ('H2', 'S2'): 9,
    ('H3', 'S0'): 7, ('H3', 'S1'): 8, ('H3', 'S2'): 8,
    ('H4', 'S0'): 7, ('H4', 'S1'): 8, ('H4', 'S2'): 8,
    ('A@E1', 'S0'): 7, ('A@E1', 'S1'): 8, ('A@E1', 'S2'): 8,
    ('A@E1p', 'S0'): 7, ('A@E1p', 'S1'): 8, ('A@E1p', 'S2'): 8,
}
FAIL = []


def ok(c, m):
    print(('  ok   ' if c else '  FAIL ') + m, flush=True)
    if not c:
        FAIL.append(m)


def grid():
    out = []
    for fam in F.FAMILIES:
        tau0 = F.load_tau0()[fam]
        for mode in ('S0', 'S1', 'S2'):
            for tau in (tau0 / 3, tau0):
                CTX.delta = None
                L, obs, a, b = A.build(fam, mode, tau, piece=False)
                res = G.analyse(L, obs, a, b)
                Y, X = P.analyse_poly(L, obs, a, b)
                same = (all(P.same_comps(u, w) for u, w in zip(res['Y'], Y)) and
                        all(P.same_comps(u, w) for u, w in zip(res['X'], X)) and
                        len(Y) == len(res['Y']) and len(X) == len(res['X']))
                ok(same, f'{fam} {mode} tau={tau}: sweep and polygon projections identical')
                ok(res['flow'] == EXPECT[(fam, mode)],
                   f'{fam} {mode} tau={tau}: flow {res["flow"]} (V {res["capV"]}, H {res["capH"]}) = table {EXPECT[(fam, mode)]}')
                out.append({'fam': fam, 'mode': mode, 'tau': str(tau), 'flow': res['flow'],
                            'capV': res['capV'], 'capH': res['capH'], 'poly_agrees': same})
    return out


def num(e):
    if 'q' in e:
        return KE.of(Fr(e['q']))
    return KE([int(a) for a in e['n']], int(e['d']))


def prodpts():
    out = []
    for fam, tag in (('H4', 'H4'), ('H3', 'H3'), ('A@E1', 'AE1'), ('A@E1p', 'AE1p')):
        d = json.load(open(os.path.join(PROD, f'flow_cert_{tag}.json'), encoding='utf-8'))
        for mode in ('S0', 'S1', 'S2'):
            pts = [num(r['piece']['t_exact']) for r in d['families'][fam]['modes'][mode]['pieces']
                   if r['piece']['kind'] == 'point']
            for t in pts:
                CTX.delta = None
                res = A.eval_point(fam, mode, t)
                ok(res['flow'] == EXPECT[(fam, mode)],
                   f'{fam} {mode} producer split point tau={float(t):.10g}: flow {res["flow"]}')
                out.append({'fam': fam, 'mode': mode, 'tau_float': float(t), 'flow': res['flow']})
    return out


def phases():
    out = []
    PH = [Fr(0), Fr(1, 3), Fr(2, 3)]
    for fam, mode in (('H4', 'S0'), ('A@E1', 'S0'), ('H2', 'S1'), ('A@E1p', 'S1')):
        tau0 = F.load_tau0()[fam]
        CTX.delta = None
        L, obs, a, b = A.build(fam, mode, tau0, piece=False)
        for al in PH + [Fr(1, 4), Fr(3, 4)]:
            for be in PH:
                res = G.analyse(L, obs, a, b, alpha=al, beta=be)
                gain = min(res['sumV'], res['sumH']) - res['flow']
                print(f'   {fam} {mode} tau0 phase ({al},{be}): flow {res["flow"]} sumV {res["sumV"]} '
                      f'sumH {res["sumH"]} gain {gain}', flush=True)
                out.append({'fam': fam, 'mode': mode, 'alpha': str(al), 'beta': str(be), 'flow': res['flow'],
                            'sumV': res['sumV'], 'sumH': res['sumH'], 'gain': gain})
    return out


def main():
    what = sys.argv[1]
    t0 = time.time()
    rec = {'grid': grid, 'prodpts': prodpts, 'phases': phases}[what]()
    with open(os.path.join(HERE, 'logs', f'points_{what}.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'records': rec, 'fail': FAIL}, f, indent=1)
    print(f'time {time.time() - t0:.1f}s')
    print('ADV POINTS:', 'PASS' if not FAIL else 'FAIL ' + str(FAIL))


if __name__ == '__main__':
    main()
