"""
g10 SECOND CHECKER for chain certificates (box tightening under L <= T, then a node certificate).
Independent of src/ (uses only check2/check_node.py: mpmath.iv + Fractions).
Usage:  python check_chain.py chain.json [target_rational]
Exit 0 iff the certificate proves: NO packing of n unit squares (closed, disjoint interiors, contact allowed)
in [0,L]^2 with L <= T has its centres/angles in the initial box B0.

Re-verified for every step m (box B_m = B0 for m = 0, else the 'next' box of step m-1):
  (a) the step's box data equal B_m exactly (X, Y, t, rx, ry, w);
  (b) stored wall/H lines are certified underestimators on B_m; (c) forced options re-proved on B_m;
  (d) every tightening bound is re-derived exactly: safe bound of +-v over the verified rows with L in [0, T];
  (e) the 'next' box contains the proven ranges: [X'-rx', X'+rx'] contains [max(lo, lb), min(hi, ub)] for x, y;
      angles: same Pythagorean reference t, w' >= max|e| over [max(-w, lb), min(w, ub)], w' <= w;
  closed steps: Farkas value > 0 (bounds with L in [0, T]), an empty pair (all 8 options impossible), or a
  crossed range lb > ub.  Final node certificate: box = last 'next' box, Lmax >= T, checked by check_node.Chk
  with target T.
"""
import sys
import os
import json
import hashlib
from fractions import Fraction as Q
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_node import Chk

U_HI = Q(6516737830346070288263373431971037812025159, 1393796574908163946345982392040522594123776)
BOXKEYS = ('X', 'Y', 't', 'rx', 'ry', 'elo', 'ehi')


def norm_box(b):
    """box dict with explicit angle ranges (old records: symmetric [-w, w])"""
    d = dict(b)
    if 'elo' not in d:
        d['elo'] = [str(-Q(v)) for v in d['w']]; d['ehi'] = [str(Q(v)) for v in d['w']]
    return d


E1_JSON = os.environ.get('E1_EXACT_JSON') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'e1_exact.json')  # c3-adapter: path only
LOCAL_E1_CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]


def e1_poses_iv():
    """mpmath.iv enclosures of E1's exact centres and angles (checker's own evaluation of e1_exact.json)"""
    from mpmath import iv
    iv.prec = 200
    d = json.load(open(E1_JSON))
    a, b = [Q(v) for v in d['t0_isolating_interval']]
    t0 = iv.mpf([iv.mpf(a.numerator) / a.denominator, iv.mpf(b.numerator) / b.denominator])
    t0 = iv.mpf([t0.a, t0.b])

    def ev(cs):
        acc = iv.mpf(0)
        for c in reversed(cs):
            q = Q(c)
            acc = acc * t0 + iv.mpf(q.numerator) / q.denominator
        return acc
    out = []
    for sq in d['squares']:
        x, y, c, s_ = ev(sq['x']), ev(sq['y']), ev(sq['cos']), ev(sq['sin'])
        out.append((x, y, iv.atan2(s_, c)))
    return out


def localised_ok(box, radius):
    """every point of the box has all LOCAL-E1 core squares within 'radius' of E1 (sup norm, angle mod pi/2)"""
    from mpmath import iv
    import math
    poses = e1_poses_iv()
    b = norm_box(box)
    R = iv.mpf(radius.numerator) / radius.denominator
    worst = 0.0
    for i in LOCAL_E1_CORE:
        x, y, th = poses[i]
        for key, rk, e in (('X', 'rx', x), ('Y', 'ry', y)):
            c, r = Q(b[key][i]), Q(b[rk][i])
            for v in (c - r, c + r):
                dev = abs(iv.mpf(v.numerator) / v.denominator - e)
                worst = max(worst, float(dev.b))
                if not (dev.b <= R.a):
                    return False, worst
        t = Q(b['t'][i])
        tt = iv.mpf(t.numerator) / t.denominator
        phi0 = iv.atan2(2 * tt, 1 - tt * tt)
        for ee in (Q(b['elo'][i]), Q(b['ehi'][i])):
            dd = phi0 + iv.mpf(ee.numerator) / ee.denominator - th
            k = round(float(dd.mid) / (math.pi / 2))
            dd = dd - k * iv.pi / 2
            dev = abs(dd)
            worst = max(worst, float(dev.b))
            if not (dev.b <= R.a):
                return False, worst
    return True, worst


def same_box(a, b):
    a, b = norm_box(a), norm_box(b)
    return all([Q(v) for v in a[k]] == [Q(v) for v in b[k]] for k in BOXKEYS)


def var_key(v, n):
    v = int(v)
    if v < 2 * n:
        return ('x', v // 2) if v % 2 == 0 else ('y', v // 2)
    if v < 3 * n:
        return ('e', v - 2 * n)
    raise ValueError('bad var %d' % v)


def step_chk(cert, step, T):
    d = {'n': cert['n'], 'X': step['X'], 'Y': step['Y'], 't': step['t'], 'r': step['rx'], 'rx': step['rx'],
         'ry': step['ry'], 'w': step['w'], 'Lmax': str(T), 'wall_lines': step['wall_lines'],
         'elo': norm_box(step)['elo'], 'ehi': norm_box(step)['ehi'],
         'H_lines': step['H_lines'], 'forced': step['forced'], 'parver': cert.get('parver', 1),
         'choices': cert.get('choices', [])}
    return Chk(d)


def check(cert, T):
    fails = []
    n = cert['n']
    if Q(cert['target']) < T:
        fails.append('certificate target below requested target')
    box = norm_box(cert['B0'])
    for i in range(n):
        if not (Q(box['ehi'][i]) - Q(box['elo'][i]) <= Q(3, 2)):
            fails.append('B0 angle range of %d too long' % i)
    for m, step in enumerate(cert['steps']):
        if not same_box(step, box):
            fails.append('step %d: box differs from expected' % m)
            break
        ch = step_chk(cert, step, T)
        rows = ch.verified_base_rows()
        rows.update(ch.choice_rows())
        fails += ['step %d: ' % m + f for f in ch.fail]
        ch.fail = []
        lo, hi = ch.bounds()
        if 'closed' in step:
            cl = step['closed']
            if cl['kind'] == 'farkas':
                fv = ch.safe(rows, cl['mult'], farkas=True)
                if fv is None or not (fv > 0):
                    fails.append('step %d: Farkas closure not certified' % m)
            elif cl['kind'] == 'empty':
                i, j = cl['pair']
                for o in ch.all_options(i, j):
                    if not ch.impossible(i, j, *o):
                        fails.append('step %d: empty pair has a possible option' % m)
            elif cl['kind'] == 'crossed':
                pass  # handled below with the tightening records
            else:
                fails.append('step %d: unknown closure' % m)
            if cl['kind'] != 'crossed':
                fails += ['step %d: ' % m + f for f in ch.fail]
                return fails, {'closed_at_step': m, 'kind': cl['kind']}
        plo = dict(lo); phi = dict(hi)
        for tr in step.get('tight', []):
            key = var_key(tr['var'], n)
            sg = int(tr['sense'])
            b = ch.safe(rows, tr['mult'], obj={key: Q(sg)})
            if b is None or b < Q(tr['bound']):
                fails.append('step %d: tightening %s sense %d not certified' % (m, key, sg))
                continue
            if sg == 1:
                plo[key] = max(plo[key], b)
            else:
                phi[key] = min(phi[key], -b)
        fails += ['step %d: ' % m + f for f in ch.fail]
        if 'closed' in step and step['closed']['kind'] == 'crossed':
            crossed = any(plo[k] > phi[k] for k in plo)
            if not crossed:
                fails.append('step %d: crossed closure not certified' % m)
            return fails, {'closed_at_step': m, 'kind': 'crossed'}
        nx = norm_box(step['next'])
        X2 = [Q(v) for v in nx['X']]; Y2 = [Q(v) for v in nx['Y']]
        rx2 = [Q(v) for v in nx['rx']]; ry2 = [Q(v) for v in nx['ry']]
        el2 = [Q(v) for v in nx['elo']]; eh2 = [Q(v) for v in nx['ehi']]; t2 = [Q(v) for v in nx['t']]
        for i in range(n):
            if rx2[i] < 0 or ry2[i] < 0 or el2[i] > eh2[i]:
                fails.append('step %d: negative half-width %d' % (m, i))
            if not (X2[i] - rx2[i] <= plo[('x', i)] and X2[i] + rx2[i] >= phi[('x', i)]):
                fails.append('step %d: next x-range of %d misses proven range' % (m, i))
            if not (Y2[i] - ry2[i] <= plo[('y', i)] and Y2[i] + ry2[i] >= phi[('y', i)]):
                fails.append('step %d: next y-range of %d misses proven range' % (m, i))
            if t2[i] != Q(step['t'][i]):
                fails.append('step %d: reference angle of %d changed' % (m, i))
            if not (el2[i] <= plo[('e', i)] and eh2[i] >= phi[('e', i)]):
                fails.append('step %d: next angle range of %d misses proven range' % (m, i))
        box = nx
    if 'final' not in cert:
        fails.append('no final certificate and no closure')
        return fails, {}
    fin = cert['final']
    if fin is not None and 'localised' in fin:
        rad = Q(fin['localised']['radius'])
        if rad > Q(1, 100) or sorted(fin['localised']['core']) != LOCAL_E1_CORE:
            fails.append('localisation claim exceeds LOCAL-E1 (radius 1/100, 13 core squares)')
        ok, worst = localised_ok(box, rad)
        if not ok:
            fails.append('last box not localised: core deviation up to %.6f' % worst)
        return fails, {'localised': ok, 'core_dev_max': worst, 'steps': len(cert['steps'])}
    if 'split_pair' in fin:
        # pair split on the last box: the kids' option groups must cover every option not impossible on that box
        i, j = [int(u) for u in fin['split_pair']]
        lastb = norm_box(box)
        d = {'n': n, 'X': lastb['X'], 'Y': lastb['Y'], 't': lastb['t'], 'r': lastb['rx'], 'rx': lastb['rx'],
             'ry': lastb['ry'], 'elo': lastb['elo'], 'ehi': lastb['ehi'],
             'w': [str(max(abs(Q(a)), abs(Q(b)))) for a, b in zip(lastb['elo'], lastb['ehi'])],
             'Lmax': str(T), 'wall_lines': {}, 'H_lines': {}, 'forced': [], 'parver': cert.get('parver', 1)}
        chl = Chk(d)
        covered = set()
        parent_ch = sorted([[a, b, sorted([list(o) for o in g])] for a, b, g in cert.get('choices', [])])
        if any(a == i and b == j for a, b, g in parent_ch):
            fails.append('split pair already decided')
        leaves = 0
        for kidx, kid in enumerate(fin['kids']):
            if not same_box(kid['B0'], lastb):
                fails.append('pair-split kid %d box differs from the last box' % kidx)
            kch = sorted([[a, b, sorted([list(o) for o in g])] for a, b, g in kid.get('choices', [])])
            extra = [c for c in kch if c not in parent_ch]
            if len(extra) != 1 or extra[0][0] != i or extra[0][1] != j or len(kch) != len(parent_ch) + 1:
                fails.append('pair-split kid %d choices inconsistent' % kidx)
                continue
            g = [tuple(o) for o in extra[0][2]]
            if not chl.group_ok(i, j, g):
                fails.append('pair-split kid %d bad group' % kidx)
            covered.update(g)
            if Q(kid['target']) < T:
                fails.append('kid target below T')
            kf, kinfo = check(kid, T)
            fails += ['pkid%d/' % kidx + f for f in kf]
            leaves += kinfo.get('tree_leaves', 1)
        for o in chl.all_options(i, j):
            if o not in covered and not chl.impossible(i, j, *o):
                fails.append('pair split %d,%d misses possible option %s' % (i, j, o))
        fails += chl.fail
        return fails, {'tree_leaves': leaves}
    if 'split' in fin:
        # window tree: the kids' initial boxes must partition the last box along one angle range
        i = int(fin['split']); at = Q(fin['at'])
        lastb = norm_box(box)
        a, b = Q(lastb['elo'][i]), Q(lastb['ehi'][i])
        if not (a < at < b) or len(fin['kids']) != 2:
            fails.append('bad split')
            return fails, {}
        leaves = 0
        for kidx, kid in enumerate(fin['kids']):
            exp = {k: list(lastb[k]) for k in BOXKEYS}
            if kidx == 0:
                exp['ehi'][i] = str(at)
            else:
                exp['elo'][i] = str(at)
            if not same_box(kid['B0'], exp):
                fails.append('split kid %d box is not the half of the last box' % kidx)
            if sorted(map(str, kid.get('choices', []))) != sorted(map(str, cert.get('choices', []))):
                fails.append('split kid %d choices differ from parent' % kidx)
            if Q(kid['target']) < T:
                fails.append('kid target below T')
            kf, kinfo = check(kid, T)
            fails += ['kid%d/' % kidx + f for f in kf]
            leaves += kinfo.get('tree_leaves', 1)
        return fails, {'tree_leaves': leaves}
    fb = {k: fin[k] for k in ('X', 'Y', 't', 'w')}
    fb['rx'] = fin.get('rx', fin['r']); fb['ry'] = fin.get('ry', fin['r'])
    if 'elo' in fin:
        fb['elo'] = fin['elo']; fb['ehi'] = fin['ehi']
    if not same_box(fb, box):
        fails.append('final certificate box differs from the last tightened box')
    if Q(fin['Lmax']) < T:
        fails.append('final Lmax < T')
    if sorted(map(str, fin.get('choices', []))) != sorted(map(str, cert.get('choices', []))):
        fails.append('final certificate choices differ from the chain choices')
    ch = Chk(fin)
    leaves, mb = ch.check(T)
    fails += ['final: ' + f for f in ch.fail]
    return fails, {'final_leaves': leaves, 'final_min_leaf_bound': float(mb) if mb is not None else None}


def main():
    fn = sys.argv[1]
    cert = json.load(open(fn))
    T = Q(sys.argv[2]) if len(sys.argv) > 2 else U_HI
    fails, info = check(cert, T)
    if cert.get('choices'):
        fails.append('root certificate carries branch hypotheses (choices): statement would be conditional')
    b0 = json.dumps(cert['B0'], sort_keys=True).encode()
    out = {'cert': fn, 'name': cert.get('name'), 'ok': not fails, 'steps': len(cert['steps']),
           'B0_sha256': hashlib.sha256(b0).hexdigest()[:16], 'info': info, 'nfail': len(fails),
           'fail_sample': fails[:5]}
    print(json.dumps(out))
    sys.exit(0 if not fails else 1)


if __name__ == '__main__':
    main()
