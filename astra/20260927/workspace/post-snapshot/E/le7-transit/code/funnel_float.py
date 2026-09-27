"""FLOAT: box minima of the exact fixed-angle LP of a basin's full single-normal type (centres free) over angle boxes of half-width W
around the basin angles -- the geometric reach of a 'funnel theorem' within the basin's own separation type.
-> runs/funnel_float.json"""
import sys, os, json, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lpbox import Word, adv_min, full_type, U, n
from passes import to_X, BAS
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit'
bas = json.load(open(BAS))
out = {}
for lv in (4.680125, 4.681980, 4.681990, 4.682716, 4.677648, 4.678926, 4.678575):
    b = sorted([x for x in bas if abs(x['L'] - lv) < 2e-6], key=lambda x: x['L'])[0]
    X = to_X(b['sq']); th = X[2 * n:]
    Wd = Word([a[:3] for a in full_type(X)])
    rng = np.random.default_rng(3)
    row = {'level_minus_U': b['L'] - U}
    for Wdeg in (1, 2, 3, 5):
        m, x, ne = adv_min(Wd, th, math.radians(Wdeg), rng, budget=900)
        row['%d' % Wdeg] = m - U
    out['%.6f' % lv] = row
    print('%.6f' % lv, {k: round(v, 5) for k, v in row.items()}, flush=True)
json.dump(out, open(ME + '/runs/funnel_float.json', 'w'), indent=1)
