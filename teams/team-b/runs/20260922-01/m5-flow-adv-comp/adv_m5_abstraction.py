"""Check of certify_m5.py's combinatorial claims with the independent enumerator (no pin filter,
producer universe 'len4' and geometric universe): m = 3, 4 have no surviving pattern; every m = 5
survivor has capacity sum 2*(17-m), cap(r3) = cap(q3) = 3 and two different extras with
J >= {q0,r3} and J >= {q3,r0}; the labelled (ordered-extras) m = 6 count equals 552 (F1).
Usage: python adv_m5_abstraction.py
"""
from math import factorial
from collections import Counter
import adv_kernel as AK
import adv_patterns as AP

ok = True
for row in AK.ROWS:
    K = AK.row_constants(row)
    line = [row]
    for mode in ('len4', 'geo'):
        n3 = len(AP.enumerate_cases(K, 3, use_pin=False, keep=False, mode=mode)['patterns'])
        n4 = len(AP.enumerate_cases(K, 4, use_pin=False, keep=False, mode=mode)['patterns'])
        p5 = AP.enumerate_cases(K, 5, use_pin=False, keep=False, mode=mode)['patterns']
        split = True
        lab5 = 0
        for key, caps in p5.items():
            ex = key[3]
            ys = [i for i, J in enumerate(ex) if {0, 1} <= set(J)]
            xs = [i for i, J in enumerate(ex) if {6, 7} <= set(J)]
            split &= (sum(caps) == 2 * 12 and caps[1] == 3 and caps[6] == 3 and any(i != j for i in ys for j in xs))
            cnt = Counter(ex); lab = factorial(len(ex))
            for v in cnt.values():
                lab //= factorial(v)
            lab5 += lab
        line.append('%s: m3 %d m4 %d m5 %d (labelled %d) split-tails %s' % (mode, n3, n4, len(p5), lab5, split))
        ok &= (n3 == 0 and n4 == 0 and split)
    if row == 'F1':
        p6 = AP.enumerate_cases(K, 6, use_pin=False, keep=False, mode='len4')['patterns']
        lab6 = 0
        for key in p6:
            cnt = Counter(key[3]); lab = factorial(3)
            for v in cnt.values():
                lab //= factorial(v)
            lab6 += lab
        line.append('m6 labelled (len4) %d' % lab6)
        ok &= lab6 == 552
    print(' | '.join(line), flush=True)
print('M5 ABSTRACTION', 'OK' if ok else 'MISMATCH')
