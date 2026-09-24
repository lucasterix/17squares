"""adv_e1k.py -- E1 control in its exact number field with the adversary's own TLS evaluator.

Field arithmetic: kfield.K imported from worker rti's ORIGINAL location
teams/team-b/runs/20260923-01/rti/kfield.py (commit 2781838, sha256 00b51ed9...), not from the
producer's copy; the E1 builder e1_exact() there rebuilds E1 from the archived formulas.  All TLS
logic (admissibility, chords, events, DP) is adv_tls.py.

python adv_e1k.py  ->  'ADV E1K DONE'
"""
import json
import os
import sys
import time
from fractions import Fraction as Fr

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', '20260923-01', 'rti')))
import adv_tls as T   # noqa: E402
import kfield as KF   # noqa: E402

if __name__ == '__main__':
    t0 = time.time()
    E = KF.e1_exact()
    L = E['L']
    if not ((L - Fr(46755, 10000)).sign() > 0 and (Fr(11689, 2500) - L).sign() > 0):
        raise AssertionError('U not in (4.6755, V)')
    if not ((L - Fr(4675530093, 10 ** 9)).sign() > 0):
        raise AssertionError('U_- < U fails')
    axis, tilted = [], []
    for (cx, cy, c, s) in E['sq']:
        if not (c * c + s * s - 1).is_zero():
            raise AssertionError('unit vector')
        P = T.square_verts(cx, cy, c, s)
        w = abs(c) + abs(s) if False else None
        (axis if s.is_zero() else tilted).append((P, c, s))
    print('E1: %d axis, %d tilted squares; U - 4.6755 > 0 and V - U > 0 and U - U_- > 0 (exact signs)' % (len(axis), len(tilted)))
    allv = [p for p, _, _ in axis + tilted]
    ok, msg, nc = T.admissible(allv, L)
    print('E1 admissible in K (own SAT): %s, contacts %d (%.0f s)' % (ok, nc, time.time() - t0))
    if not ok:
        raise AssertionError(msg)
    res = {'admissible': ok, 'contacts': nc}
    for w0 in (Fr(1), Fr(2031, 2000), Fr(2539, 2500)):
        # width split: tilted widths > w0 (c, s > 0 or signs handled by abs via sign())
        for (_, c, s) in tilted:
            w = (c if c.sign() > 0 else -c) + (s if s.sign() > 0 else -s)
            if not (w - w0).sign() > 0:
                raise AssertionError('tilted square not wider than w0')
        h, v = T.both_directions([p for p, _, _ in tilted], L, w0)
        res[str(w0)] = {'H': h['min'], 'V': v['min'], 'H_window_min': h['window_min'], 'V_window_min': v['window_min'],
                        'H_window_max': h['window_max'], 'V_window_max': v['window_max'], 'cells': [h['ncells'], v['ncells']]}
        print('E1 in K, w0=%-10s: min H %d, V %d; window min H%s V%s; max H%s V%s; cells %s (%.0f s)' % (
            w0, h['min'], v['min'], h['window_min'], v['window_min'], h['window_max'], v['window_max'],
            [h['ncells'], v['ncells']], time.time() - t0))
        if h['min'] < 10 or v['min'] < 10:
            raise AssertionError('TLS violated on E1')
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    with open(os.path.join(HERE, 'out', 'e1k.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
    print('ADV E1K DONE (%.0f s)' % (time.time() - t0))
