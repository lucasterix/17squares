# test_charge_engine.py -- tests for charge_engine.min_charge (own code, S8).
# Data: Kleddamag v1.1.0 (MIT, Copyright (c) 2026 Kleddamag and contributors).
# Run: python src/test_charge_engine.py   (exit 0 = all pass)
import sys, os, json
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from charge_engine import load_bundle, min_charge

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T0 = Fr(232001, 50000)


def main():
    b = load_bundle()
    rec = {r['interval']: r['minimum_units'] for r in
           json.load(open(os.path.join(HERE, 'data', 'receipt_r464002-global-python.json')))['rows']}
    fails = []
    # 1. certificate target reproduces receipts on selected intervals (incl. non-corner minima)
    r = min_charge(b, T0, intervals=[4, 330, 1790])
    for k, v in r['per_interval'].items():
        if v != rec[k]:
            fails.append(('receipt', k, v, rec[k]))
    # 2. a box containing the whole container changes nothing
    L = b['L']
    r2 = min_charge(b, T0, intervals=[330], box=(0, L, 0, L))
    if r2['per_interval'][330] != r['per_interval'][330]:
        fails.append(('fullbox', r2))
    # 3. 2x2 split: min over boxes == envelope min; every box min >= envelope min
    rows = b['rows_cache'][T0]
    rr = rows[330]['r']
    mid = L / 2
    boxes = [(0, mid, 0, mid), (mid, L, 0, mid), (0, mid, mid, L), (mid, L, mid, L)]
    bm = [min_charge(b, T0, intervals=[330], box=bx)['per_interval'][330] for bx in boxes]
    if min(bm) != r['per_interval'][330] or any(v < r['per_interval'][330] for v in bm):
        fails.append(('split', bm, r['per_interval'][330]))
    # 4. D4 symmetry of box minima: mirror boxes (x -> L-x combined with y -> L-y is a rotation by pi,
    #    which keeps the orientation) must give equal minima for the same interval
    if bm[0] != bm[3] or bm[1] != bm[2]:
        fails.append(('rot180', bm))
    # 5. sub-box monotonicity and empty region
    sub = min_charge(b, T0, intervals=[330], box=(Fr(1), Fr(2), Fr(1), Fr(2)))['per_interval'][330]
    big = min_charge(b, T0, intervals=[330], box=(Fr(1, 2), Fr(5, 2), Fr(1, 2), Fr(5, 2)))['per_interval'][330]
    if not sub >= big:
        fails.append(('mono', sub, big))
    emp = min_charge(b, T0, intervals=[330], box=(Fr(0), Fr(1, 10), Fr(0), Fr(1, 10)))['per_interval'][330]
    if emp is not None:
        fails.append(('empty', emp))
    # 6. monotonicity in T (smaller parents -> smaller cores and larger envelope -> lower minima)
    a1 = min_charge(b, Fr(4645, 1000), intervals=[330])['per_interval'][330]
    if not a1 <= r['per_interval'][330]:
        fails.append(('T-mono', a1))
    print(json.dumps(dict(fails=fails, receipt_checked=r['per_interval'], split=bm, sub=sub, big=big, T4645_330=a1)))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
