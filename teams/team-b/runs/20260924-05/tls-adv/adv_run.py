"""adv_run.py -- adversary re-verification of the TLS producer's exact data with adv_tls.py.

Usage (from this directory):
  python adv_run.py evaders     # the four claimed exact evaders at L = 4.9 (positive control b)
  python adv_run.py controls    # E1V (F = ten axis squares) and Team A's five 14+2 packings
  python adv_run.py nearmiss    # producer's near-misses, refine results, family bests: recompute losses
  python adv_run.py subsets     # all 64 subclusters (size >= 4) of E1V's seven tilted squares
Reads the producer's JSON data files as DATA only (no producer code is imported).
Writes results to out/<mode>.json (newline '\n').  Exact Fractions throughout.
"""
import itertools
import json
import os
import random
import sys
import time
from fractions import Fraction as Fr

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import adv_tls as T   # noqa: E402

PROD = os.path.join(HERE, '..', 'tls')
OUT = os.path.join(HERE, 'out')
W_TEST = Fr(2031, 2000)
W_DESIGN = Fr(2539, 2500)
V = Fr(11689, 2500)


def load_obstacles(D):
    L = Fr(D['L'])
    vl, ws = [], []
    for o in D['obstacles']:
        c, s = T.rot_t(Fr(o['t']))
        vl.append(T.square_verts(Fr(o['cx']), Fr(o['cy']), c, s))
        ws.append(T.width_cs(c, s))
    return L, vl, ws


def evaluate(L, vl, w0=W_TEST, brute=0, seed=1):
    ok, msg, nc = T.admissible(vl, L)
    if not ok:
        return {'admissible': False, 'msg': msg}
    h, v = T.both_directions(vl, L, w0)
    r = {'admissible': True, 'contacts': nc, 'H': h['min'], 'V': v['min'],
         'H_window_min': h['window_min'], 'V_window_min': v['window_min'],
         'H_window_max': h['window_max'], 'V_window_max': v['window_max'],
         'ncells': [h['ncells'], v['ncells']],
         'H_witness_y': [str(y) for y in h['witness_y']], 'V_witness_x': [str(y) for y in v['witness_y']]}
    if brute:
        rnd = random.Random(seed)
        H = [T.Poly(P) for P in vl]
        Vv = [T.Poly(T.transpose(P)) for P in vl]
        bh = T.brute_check(H, L, w0, rnd, brute)
        bv = T.brute_check(Vv, L, w0, rnd, brute)
        if (bh is not None and bh < h['min']) or (bv is not None and bv < v['min']):
            raise AssertionError('random tight quadruple below the DP minimum: DP BUG')
        r['brute_min'] = [bh, bv]
    return r


def tilt_deg_float(t):
    import math
    th = abs(2 * math.atan(float(Fr(t))))
    th = th % (math.pi / 2)
    th = min(th, math.pi / 2 - th)
    return round(math.degrees(th), 3)


def mode_evaders():
    res = {}
    d = os.path.join(PROD, 'scan', 'positive_control')
    for fn in sorted(os.listdir(d)):
        if not (fn.startswith('pc4_L4.9_exact_') and fn.endswith('.json')):
            continue
        D = json.load(open(os.path.join(d, fn), encoding='utf-8'))
        L, vl, ws = load_obstacles(D)
        t0 = time.time()
        r = evaluate(L, vl, W_TEST, brute=300, seed=7)
        # also at w0* bracket end w_design (tight sets shrink: capacity min can only go up)
        h2, v2 = T.both_directions(vl, L, W_DESIGN)
        r['H_design'], r['V_design'] = h2['min'], v2['min']
        r['widths_gt_design'] = all(w > W_DESIGN for w in ws)
        r['tilts_deg_float'] = [tilt_deg_float(o['t']) for o in D['obstacles']]
        r['EVADER'] = bool(r.get('admissible') and r['H'] >= 13 and r['V'] >= 13 and r['widths_gt_design'])
        r['sec'] = round(time.time() - t0, 1)
        res[fn] = r
        print('%-26s adm=%s H=%s V=%s (design %s/%s) widths>w_design=%s tilts=%s brute=%s EVADER=%s' % (
            fn, r['admissible'], r['H'], r['V'], r['H_design'], r['V_design'], r['widths_gt_design'],
            r['tilts_deg_float'], r.get('brute_min'), r['EVADER']))
    return res


def e1v_squares():
    D = json.load(open(os.path.join(PROD, 'inputs', 'e1v.json'), encoding='utf-8'))
    L = Fr(D['L'])
    axis, tilted = [], []
    for q in D['squares']:
        c, s = Fr(q['cos']), Fr(q['sin'])
        if c * c + s * s != 1:
            raise AssertionError('E1V rotation not exact')
        P = T.square_verts(Fr(q['x']), Fr(q['y']), c, s)
        (axis if s == 0 else tilted).append((P, T.width_cs(c, s)))
    return L, axis, tilted


def mode_controls():
    res = {}
    L, axis, tilted = e1v_squares()
    if L != V or len(axis) != 10 or len(tilted) != 7:
        raise AssertionError('E1V shape')
    allv = [p for p, _ in axis + tilted]
    ok, msg, nc = T.admissible(allv, L)
    if not ok:
        raise AssertionError('E1V not admissible: ' + msg)
    print('E1V admissible exactly at V: %d contacts' % nc)
    for w0 in (Fr(1), W_TEST, W_DESIGN):
        if not all(w <= w0 for _, w in axis) or not all(w > w0 for _, w in tilted):
            raise AssertionError('E1V width split')
        r = evaluate(L, [p for p, _ in tilted], w0, brute=300, seed=3)
        res['E1V_w0=%s' % w0] = r
        print('E1V w0=%-10s H=%d V=%d  window min H%s V%s  max H%s V%s  cells %s  brute %s  %s' % (
            w0, r['H'], r['V'], r['H_window_min'], r['V_window_min'], r['H_window_max'], r['V_window_max'],
            r['ncells'], r['brute_min'], 'OK(>=10)' if r['H'] >= 10 and r['V'] >= 10 else 'VIOLATION'))
        if r['H'] < 10 or r['V'] < 10:
            raise AssertionError('TLS violated on E1V: evaluator or lemma broken')
    # Team A 14+2 packings
    d = os.path.join(PROD, 'inputs')
    for fn in sorted(os.listdir(d)):
        if not fn.startswith('pack16_'):
            continue
        D = json.load(open(os.path.join(d, fn), encoding='utf-8'))
        sq, ws, kinds = [], [], []
        for k in sorted(D['A']):
            X, Y, m = (Fr(x) for x in D['A'][k])
            c, s = T.rot_t(m)
            sq.append(T.square_verts(X, Y, c, s))
            ws.append(T.width_cs(c, s))
            kinds.append('A')
        for (x, y), m, sg in zip(D['T'], D['m'], D['signs']):
            c, s = T.rot_t(sg * Fr(m))
            sq.append(T.square_verts(Fr(x), Fr(y), c, s))
            ws.append(T.width_cs(c, s))
            kinds.append('T')
        if len(sq) != 16:
            raise AssertionError('pack16 size')
        ok, msg, nc = T.admissible(sq, V)
        if not ok:
            raise AssertionError('pack16 %s not admissible: %s' % (fn, msg))
        wa = max(w for w, k in zip(ws, kinds) if k == 'A')
        wt = min(w for w, k in zip(ws, kinds) if k == 'T')
        w0 = W_TEST if wa <= W_TEST else W_DESIGN
        if not (wa <= w0 < wt):
            raise AssertionError('pack16 width split fails')
        r = evaluate(V, [p for p, k in zip(sq, kinds) if k == 'T'], w0, brute=200, seed=5)
        r['w0'] = str(w0)
        r['contacts_all16'] = nc
        res[fn] = r
        print('%-36s adm16 contacts=%d w0=%s H=%d V=%d window min H%s V%s brute %s %s' % (
            fn, nc, w0, r['H'], r['V'], r['H_window_min'], r['V_window_min'], r['brute_min'],
            'OK(>=14)' if r['H'] >= 14 and r['V'] >= 14 else 'VIOLATION'))
        if r['H'] < 14 or r['V'] < 14:
            raise AssertionError('TLS violated on an actual packing')
    return res


def mode_nearmiss():
    res = {}
    # near-miss files
    nm = json.load(open(os.path.join(PROD, 'nearmiss', 'nearmiss_exact.json'), encoding='utf-8'))
    for fn, verdict, ph, pv, note in nm:
        D = json.load(open(os.path.join(PROD, fn), encoding='utf-8'))
        L, vl, ws = load_obstacles(D)
        r = evaluate(L, vl)
        agree = (not r['admissible'] and verdict == 'INVALID') or (r['admissible'] and r['H'] == ph and r['V'] == pv)
        res[fn] = {'mine': [r.get('H'), r.get('V'), r['admissible']], 'producer': [ph, pv, verdict], 'agree': agree}
        print('%-30s mine %s producer %s %s' % (fn, res[fn]['mine'], res[fn]['producer'], 'AGREE' if agree else 'DISAGREE'))
    # refine results
    RR = json.load(open(os.path.join(PROD, 'nearmiss', 'refine_result.json'), encoding='utf-8'))
    for i, e in enumerate(RR):
        if 'L' not in e:
            res['refine_%d' % i] = {'skipped': e.get('status')}
            print('refine %2d %s: %s (no configuration)' % (i, e.get('start'), e.get('status')))
            continue
        L, vl, ws = load_obstacles(e)
        r = evaluate(L, vl)
        mine = [16 - r['H'], 16 - r['V']] if r['admissible'] else None
        agree = mine == list(e['final_loss'])
        wd = all(w > W_DESIGN for w in ws)
        res['refine_%d' % i] = {'mine_loss': mine, 'producer_loss': e['final_loss'], 'agree': agree,
                                'widths_gt_design': wd}
        print('refine %2d %-28s mine loss %s producer %s %s widths>wd %s' % (
            i, e['start'][-26:], mine, e['final_loss'], 'AGREE' if agree else 'DISAGREE', wd))
    # family bests
    for fam in ('dom_perp', 'hole', 'sliver'):
        FF = json.load(open(os.path.join(PROD, 'families', 'families_result_%s.json' % fam), encoding='utf-8'))
        for i, e in enumerate(FF):
            L, vl, ws = load_obstacles(e)
            r = evaluate(L, vl)
            mine = [16 - r['H'], 16 - r['V']] if r['admissible'] else None
            agree = mine == [e['lossH'], e['lossV']]
            res['fam_%s_%d' % (fam, i)] = {'mine_loss': mine, 'producer_loss': [e['lossH'], e['lossV']], 'agree': agree}
            if not agree or (mine and min(mine) <= 3):
                print('family %s %d %s %s: mine %s producer %s %s' % (fam, i, e['family'], e['Lname'], mine,
                                                                     [e['lossH'], e['lossV']], 'AGREE' if agree else 'DISAGREE'))
        print('family file %s: %d configs, disagreements %d, min mine loss %s' % (
            fam, len(FF), sum(1 for k, v in res.items() if k.startswith('fam_%s' % fam) and not v['agree']),
            min((max(v['mine_loss']) if v['mine_loss'] else 99) for k, v in res.items() if k.startswith('fam_%s' % fam))))
    return res


def mode_subsets():
    res = {}
    L, axis, tilted = e1v_squares()
    tv = [p for p, _ in tilted]
    for k in (4, 5, 6, 7):
        for S in itertools.combinations(range(7), k):
            h, v = T.both_directions([tv[i] for i in S], L, W_TEST)
            lh, lv = 16 - h['min'], 16 - v['min']
            res[','.join(map(str, S))] = [lh, lv]
        subs = {kk: vv for kk, vv in res.items() if len(kk.split(',')) == k}
        subH = sum(1 for vv in subs.values() if vv[0] <= k - 1)
        subV = sum(1 for vv in subs.values() if vv[1] <= k - 1)
        both = [kk for kk, vv in subs.items() if vv[0] <= k - 1 and vv[1] <= k - 1]
        print('size %d: %d subsets; min lossH %d min lossV %d; sub-additive H %d, V %d, both %s' % (
            k, len(subs), min(v[0] for v in subs.values()), min(v[1] for v in subs.values()), subH, subV, both))
    return res


def mode_design():
    """non-evader verdicts are computed at w_test (largest tight set).  Recompute every stored
    configuration at w_design (smallest tight set, contained in the w0* set): a configuration that
    is a non-evader at w_design is a non-evader at w0* too; one that is not decides nothing."""
    res = {}
    cfgs = []
    nm = json.load(open(os.path.join(PROD, 'nearmiss', 'nearmiss_exact.json'), encoding='utf-8'))
    for fn, verdict, ph, pv, note in nm:
        cfgs.append((fn, json.load(open(os.path.join(PROD, fn), encoding='utf-8'))))
    for i, e in enumerate(json.load(open(os.path.join(PROD, 'nearmiss', 'refine_result.json'), encoding='utf-8'))):
        if 'L' in e:
            cfgs.append(('refine_%d' % i, e))
    for fam in ('dom_perp', 'hole', 'sliver'):
        for i, e in enumerate(json.load(open(os.path.join(PROD, 'families', 'families_result_%s.json' % fam), encoding='utf-8'))):
            cfgs.append(('fam_%s_%d' % (fam, i), e))
    nflip = 0
    for name, D in cfgs:
        L, vl, ws = load_obstacles(D)
        ok, msg, nc = T.admissible(vl, L)
        if not ok:
            continue
        h1, v1 = T.both_directions(vl, L, W_TEST)
        h2, v2 = T.both_directions(vl, L, W_DESIGN)
        if h2['min'] < h1['min'] or v2['min'] < v1['min']:
            raise AssertionError('monotonicity in w0 violated: evaluator bug')
        ev1 = h1['min'] >= 13 and v1['min'] >= 13
        ev2 = h2['min'] >= 13 and v2['min'] >= 13
        flip = (not ev1) and ev2
        nflip += flip
        res[name] = {'test': [h1['min'], v1['min']], 'design': [h2['min'], v2['min']], 'flip': flip}
        if (h1['min'], v1['min']) != (h2['min'], v2['min']):
            print('%-24s w_test %s  w_design %s  %s' % (name, [h1['min'], v1['min']], [h2['min'], v2['min']],
                                                      'NON-EVADER STATUS AT w0* UNDECIDED' if flip else ''))
    print('design check: %d configurations, %d change value, %d become evaders at w_design' % (
        len(res), sum(1 for v in res.values() if v['test'] != v['design']), nflip))
    return res


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    mode = sys.argv[1]
    t0 = time.time()
    r = {'evaders': mode_evaders, 'controls': mode_controls, 'nearmiss': mode_nearmiss,
         'subsets': mode_subsets, 'design': mode_design}[mode]()
    with open(os.path.join(OUT, mode + '.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(r, f, indent=1, default=str)
    print('ADV RUN %s DONE (%.0f s)' % (mode, time.time() - t0))
