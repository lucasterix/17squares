"""build the (h) tables for the 33 validated cases (k=64), one per (L, |angle|)."""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cases33 import CASES33
from instrument import case_params
from charge6 import get_table
from engine6 import fold90
k = int(sys.argv[1]) if len(sys.argv) > 1 else 64
done = set()
t0 = time.process_time()
for case in CASES33:
    ang, L, ekw = case_params(case)
    for a in ang:
        deg = round(abs(fold90(float(a))), 6)
        key = (L, deg)
        if key in done:
            continue
        done.add(key)
        get_table(L, deg, k)
print('tables', len(done), 'cpu %.1f' % (time.process_time() - t0), flush=True)
