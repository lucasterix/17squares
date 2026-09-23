"""sc1-audit (optional robustness experiment): can the four interior cells be certified WITHOUT SAME_CELL Lemma 2 by
adaptive refinement of the angle boxes (own enclosures, exact)?  If yes, the interior-cell exclusion no longer depends
on Lemma 2 (which is proved analytically anyway; this is a cross-check that removes the dependency).
Each producer leaf of an interior cell is certified from sub-boxes; splitting rule: split the u-coordinate whose box is
closest (relative to its width) to +-(sqrt2-1) (the 45-degree orientation, where the double-poke sliver lives); minimum
width 2^-24; a leaf that cannot be certified is reported UNRESOLVED (no success claimed).
Replay: /opt/homebrew/bin/python3 interior_without_lemma2.py K R   (writes out/nolemma2_k<K>r<R>.json)
"""
import json, os, sys, time
from fractions import Fraction as Fr
import sc1_exact as E

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', '..', '..', '..', 'archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-B')
Q45 = Fr(41421356237, 10 ** 11)        # rational point within 1e-11 of sqrt2-1 (only used to choose split direction)
MINW = Fr(1, 2 ** 24)


def near45(a, b):
    c = (a + b) / 2
    dist = min(abs(abs(c) - Q45), abs(abs(a) - Q45), abs(abs(b) - Q45))
    return dist / (b - a)


def certify(k, r, box, stats):
    stack = [box]
    while stack:
        a1, b1, a2, b2 = stack.pop()
        st, m = E.leaf_test(k, r, a1, b1, a2, b2, use_quadrants=False)
        stats['tests'] += 1
        if st != 'FAIL':
            stats['subleaves'] += 1
            if m is not None and (stats['min'] is None or m < stats['min']):
                stats['min'] = m
            continue
        if max(b1 - a1, b2 - a2) <= MINW:
            return False
        n1, n2 = near45(a1, b1), near45(a2, b2)
        split1 = (n1 < n2) if abs(n1 - n2) > Fr(1, 4) else (b1 - a1 >= b2 - a2)
        if split1 and b1 - a1 > MINW:
            c = (a1 + b1) / 2; stack += [(a1, c, a2, b2), (c, b1, a2, b2)]
        else:
            c = (a2 + b2) / 2; stack += [(a1, b1, a2, c), (a1, b1, c, b2)]
    return True


if __name__ == '__main__':
    k, r = int(sys.argv[1]), int(sys.argv[2])
    t0 = time.time()
    stats = {'tests': 0, 'subleaves': 0, 'min': None}
    res = {'cell': [k, r], 'leaves': 0, 'certified': 0, 'unresolved': [], 'fd': 0}
    for l in open(os.path.join(SRC, 'cert_k%dr%d.jsonl' % (k, r))):
        o = json.loads(l)
        res['leaves'] += 1
        if o['status'] == 'F<=D':
            res['fd'] += 1
            continue
        box = (Fr(o['u1'][0]), Fr(o['u1'][1]), Fr(o['u2'][0]), Fr(o['u2'][1]))
        if certify(k, r, box, stats):
            res['certified'] += 1
        else:
            res['unresolved'].append([o['u1'], o['u2']])
    res.update({'tests': stats['tests'], 'subleaves': stats['subleaves'], 'min_margin': str(stats['min']),
                'min_margin_float': float(stats['min']) if stats['min'] is not None else None, 'seconds': time.time() - t0,
                'pass': not res['unresolved'] and res['certified'] + res['fd'] == res['leaves']})
    json.dump(res, open(os.path.join(HERE, 'out', 'nolemma2_k%dr%d.json' % (k, r)), 'w'), indent=1)
    print('cell (%d,%d) WITHOUT Lemma 2: OK leaves certified %d, unresolved %d, sub-leaves %d, tests %d, min margin %s, %.0fs -> %s'
          % (k, r, res['certified'], len(res['unresolved']), res['subleaves'], res['tests'], res['min_margin_float'],
             res['seconds'], 'PASS' if res['pass'] else 'UNRESOLVED'), flush=True)
