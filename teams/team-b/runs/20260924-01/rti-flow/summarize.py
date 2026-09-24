"""summarize.py -- aggregate and re-check the flow certificates (worker rti-flow).

Replay (from this directory; Python 3.12 stdlib; never -O), after the six flow_cert runs:
    python summarize.py            -> last line  SUMMARY: PASS
Reads logs/flow_cert_<F>.json for F in H4 H3 H2 H1 AE1 AE1p (and, if present,
logs/flow_cert_H4_S0_allrel.json).  Re-checks from the exact serialised piece end points that, for
every family and mode, the pieces form an exact partition of (0, TAU0] (exact arithmetic in K / Q),
that every piece has fail-free flow <= 9 with an equal min cut, and tabulates flows, strip sums,
coupling gains, isolated-point components and piece counts.  Writes logs/summary.json.
"""
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kfield import K  # noqa: E402
from flowgeo import sgn  # noqa: E402
from families import TAU0  # noqa: E402

FAMS = [('H4', 'H4'), ('H3', 'H3'), ('H2', 'H2'), ('H1', 'H1'), ('A@E1', 'AE1'), ('A@E1p', 'AE1p')]
FAIL = []


def ok(c, m):
    if not c:
        FAIL.append(m)
        print('  FAILED:', m)
    return c


def num(e):
    if 'q' in e:
        return Fr(e['q'])
    return K([int(a) for a in e['n']], int(e['d']))


def same(a, b):
    return sgn(a - b) == 0


def coverage(pieces, tau0):
    if not pieces or pieces[0]['piece']['kind'] == 'point':
        return False
    if not same(num(pieces[0]['piece']['ta_exact']), Fr(0)):
        return False
    for k, rec in enumerate(pieces):
        pc = rec['piece']
        last = k + 1 == len(pieces)
        if pc['kind'] == 'point':
            if last:
                return False
            nx = pieces[k + 1]['piece']
            if nx['kind'] == 'point' or not same(num(nx['ta_exact']), num(pc['t_exact'])):
                return False
        else:
            ta, tb = num(pc['ta_exact']), num(pc['tb_exact'])
            if sgn(tb - ta) <= 0:
                return False
            if last:
                if pc['kind'] != 'open-closed' or not same(tb, tau0):
                    return False
            else:
                nx = pieces[k + 1]['piece']
                if pc['kind'] != 'open' or nx['kind'] != 'point' or not same(num(nx['t_exact']), tb):
                    return False
    return True


def main():
    out = {}
    rows = []
    for fam, tag in FAMS:
        path = os.path.join(HERE, 'logs', f'flow_cert_{tag}.json')
        if not ok(os.path.exists(path), f'{path} present'):
            continue
        d = json.load(open(path, encoding='utf-8'))
        ok(not d['fail'], f'{fam}: no failures recorded')
        fr = d['families'][fam]
        ok(Fr(fr['tau0']) == TAU0[fam], f'{fam}: TAU0')
        out[fam] = {}
        for mode in ('S0', 'S1', 'S2'):
            m = fr['modes'][mode]
            P = m['pieces']
            cov = coverage(P, TAU0[fam])
            ok(cov, f'{fam} {mode}: exact partition of (0, TAU0] (re-checked from serialised end points)')
            for r in P:
                ok(r['flow'] <= 9 and r['min_cut']['value'] == r['flow'], f'{fam} {mode}: piece flow <= 9 = cut')
            flows = sorted({r['flow'] for r in P})
            sv = sorted({r['sum_cap_v'] for r in P})
            sh = sorted({r['sum_cap_h'] for r in P})
            gain = sorted({r['coupling_gain_min(sum_v,sum_h)-flow'] for r in P})
            capv = sorted({tuple(r['cap_v']) for r in P})
            caph = sorted({tuple(r['cap_h']) for r in P})
            iso = sorted({tuple(r['isolated_point_components_v_h']) for r in P})
            npt = sum(1 for r in P if r['piece']['kind'] == 'point')
            rec = {'pieces': len(P), 'interval_pieces': len(P) - npt, 'point_pieces': npt, 'flows': flows,
                   'sum_v': sv, 'sum_h': sh, 'coupling_gain': gain, 'cap_v': [list(c) for c in capv],
                   'cap_h': [list(c) for c in caph], 'isolated_points_v_h': [list(c) for c in iso],
                   'coverage': cov, 'seconds': m['seconds']}
            out[fam][mode] = rec
            rows.append((fam, mode, rec))
            print(f'{fam:6s} {mode}: {len(P):3d} pieces ({len(P) - npt} intervals, {npt} points); flow {flows}; '
                  f'sum_v {sv} sum_h {sh}; gain {gain}; cap_v {capv}; cap_h {caph}; iso {iso}; {m["seconds"]} s')
    # cross-check without the relevance filter (if run)
    path = os.path.join(HERE, 'logs', 'flow_cert_H4_S0_allrel.json')
    if os.path.exists(path):
        d = json.load(open(path, encoding='utf-8'))
        m = d['families']['H4']['modes']['S0']
        cov = coverage(m['pieces'], TAU0['H4'])
        a = sorted({(r['flow'], tuple(r['cap_v']), tuple(r['cap_h'])) for r in m['pieces']})
        b = sorted({(r['flow'], tuple(r['cap_v']), tuple(r['cap_h'])) for r in
                    json.load(open(os.path.join(HERE, 'logs', 'flow_cert_H4.json'), encoding='utf-8'))
                    ['families']['H4']['modes']['S0']['pieces']})
        ok(cov and not d['fail'] and a == b, 'H4 S0 cross-check without relevance filter agrees')
        out['H4_S0_allrel'] = {'pieces': len(m['pieces']), 'coverage': cov, 'values': [list(map(str, x)) for x in a],
                               'agrees': a == b, 'seconds': m['seconds']}
        print(f'H4 S0 allrel cross-check: {len(m["pieces"])} pieces, coverage {cov}, values {a}, agrees {a == b}')
    with open(os.path.join(HERE, 'logs', 'summary.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'summary': out, 'fail': FAIL}, f, indent=1)
    if FAIL:
        print('SUMMARY: FAIL', FAIL)
        sys.exit(1)
    print('SUMMARY: PASS')


if __name__ == '__main__':
    main()
