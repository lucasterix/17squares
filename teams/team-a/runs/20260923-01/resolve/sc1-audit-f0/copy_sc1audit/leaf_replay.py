"""sc1-audit leaf replay (own verifier, exact rationals, checkpointed, one shard per certificate file).

Usage (from this directory):
    /opt/homebrew/bin/python3 leaf_replay.py MODE k r [k r ...]
MODE = own   : my own enclosures (sc1_exact.leaf_test).  A leaf that my test does not certify at once is
               bisected (both angle boxes, 4 children, depth <= 4) and certified from its children; this is
               recorded ('refined').  This is the evidence of the audit.
MODE = prod  : my re-implementation of the producer's enclosures (eps = 2 atan-bound, rho = 1/(1+eps),
               W(Delta_c) - (3/4)(eps1+eps2), box-based Dg); shows the certificate AS WRITTEN passes every leaf.
Output: out/replay_<MODE>_k<k>r<r>.json (small summary; progress written every 100 leaves; resumable).
Each leaf of status F<=D is re-checked by f_max1 + f_max2 <= D (exact) in both modes.
"""
import json, os, sys, time
from fractions import Fraction as Fr
import sc1_exact as E

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
SRC = os.path.join(ROOT, 'archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-B')
OUT = os.path.join(HERE, 'out')


def fd_check(a1, b1, a2, b2):
    A1 = E.angle_data(a1, b1); A2 = E.angle_data(a2, b2)
    return A1['fmax'] + A2['fmax'] <= E.D


def certify(mode, k, r, a1, b1, a2, b2, depth):
    """returns (certified: bool, min_margin or None, n_subboxes_used)"""
    if mode == 'prod':
        st, m = E.leaf_test_producer_params(k, r, a1, b1, a2, b2)
        return st in ('OK', 'F<=D', 'EMPTY'), m, 1
    st, m = E.leaf_test(k, r, a1, b1, a2, b2)
    if st in ('OK', 'F<=D', 'EMPTY'):
        return True, m, 1
    if depth >= 4:
        return False, m, 1
    c1 = (a1 + b1) / 2; c2 = (a2 + b2) / 2
    worst = None; used = 0
    for (x, y) in ((a1, c1), (c1, b1)):
        for (u, v) in ((a2, c2), (c2, b2)):
            ok, mm, n = certify(mode, k, r, x, y, u, v, depth + 1)
            used += n
            if not ok:
                return False, mm, used
            if mm is not None and (worst is None or mm < worst):
                worst = mm
    return True, worst, used


def run_cell(mode, k, r):
    fn = os.path.join(SRC, 'cert_k%dr%d.jsonl' % (k, r))
    leaves = [json.loads(l) for l in open(fn)]
    outp = os.path.join(OUT, 'replay_%s_k%dr%d.json' % (mode, k, r))
    st = {'mode': mode, 'cell': [k, r], 'total': len(leaves), 'done': 0, 'fd_confirmed': 0, 'fd_failed': 0,
          'ok_certified': 0, 'ok_certified_directly': 0, 'ok_refined': 0, 'ok_failed': 0,
          'min_margin': None, 'min_margin_float': None, 'min_margin_leaf': None, 'failures': [], 'seconds': 0.0,
          'finished': False}
    if os.path.exists(outp):
        old = json.load(open(outp))
        if old.get('mode') == mode and old.get('total') == len(leaves):
            st = old
    t0 = time.time() - st['seconds']
    for idx in range(st['done'], len(leaves)):
        o = leaves[idx]
        a1, b1 = Fr(o['u1'][0]), Fr(o['u1'][1]); a2, b2 = Fr(o['u2'][0]), Fr(o['u2'][1])
        if o['status'] == 'F<=D':
            if fd_check(a1, b1, a2, b2):
                st['fd_confirmed'] += 1
            else:
                st['fd_failed'] += 1
                st['failures'].append({'idx': idx, 'u1': o['u1'], 'u2': o['u2'], 'why': 'F<=D not confirmed'})
        else:
            ok, m, used = certify(mode, k, r, a1, b1, a2, b2, 0)
            if ok:
                st['ok_certified'] += 1
                if used == 1:
                    st['ok_certified_directly'] += 1
                else:
                    st['ok_refined'] += 1
                if m is not None and (st['min_margin'] is None or m < Fr(st['min_margin'])):
                    st['min_margin'] = str(m); st['min_margin_float'] = float(m)
                    st['min_margin_leaf'] = {'idx': idx, 'u1': o['u1'], 'u2': o['u2']}
            else:
                st['ok_failed'] += 1
                st['failures'].append({'idx': idx, 'u1': o['u1'], 'u2': o['u2'],
                                       'margin_float': (float(m) if m is not None else None)})
        st['done'] = idx + 1
        if st['done'] % 100 == 0 or st['done'] == len(leaves):
            st['seconds'] = time.time() - t0
            st['finished'] = st['done'] == len(leaves)
            json.dump(st, open(outp, 'w'), indent=1)
    st['seconds'] = time.time() - t0
    st['finished'] = True
    json.dump(st, open(outp, 'w'), indent=1)
    passed = st['fd_failed'] == 0 and st['ok_failed'] == 0 and st['done'] == st['total']
    print('%s cell (%d,%d): done %d/%d; F<=D confirmed %d; OK certified %d (direct %d, refined %d); failures %d; '
          'min margin %s; %.0fs -> %s' % (mode, k, r, st['done'], st['total'], st['fd_confirmed'], st['ok_certified'],
                                          st['ok_certified_directly'], st['ok_refined'],
                                          st['fd_failed'] + st['ok_failed'], st['min_margin_float'], st['seconds'],
                                          'PASS' if passed else 'FAIL'), flush=True)
    return passed


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    mode = sys.argv[1]
    assert mode in ('own', 'prod')
    toks = ' '.join(sys.argv[2:]).split()            # robust to shells that do not word-split
    assert len(toks) % 2 == 0 and toks
    cells = [(int(toks[i]), int(toks[i + 1])) for i in range(0, len(toks), 2)]
    allpass = True
    for (k, r) in cells:
        allpass = run_cell(mode, k, r) and allpass
    sys.exit(0 if allpass else 1)
