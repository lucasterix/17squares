"""check_gap_arb.py -- independent arb replay of runs/window_gap_cases.json: every certified box (tags rp0, rp@0.01, ra_max)
must be accepted by handover_arb.check_labels, every negative control (1.5x radius + 0.001) must be rejected
(the primary's verdict on the NC is recorded in 'expect' and must also be False).  Integer counts, exit 0 iff all agree."""
import sys, os, json, time
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from types_def import make_types
import handover_arb as HA

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
t0 = time.process_time()
TY = make_types(load_cells=True)
cases = json.load(open(HERE + '/runs/window_gap_cases.json'))
cnt = dict(pos=0, pos_ok=0, nc=0, nc_rejected_both=0, nc_primary_accepts=0, disagree=0)
bad = []
for c in cases:
    ok, fails = HA.check_labels(TY, c['type'], c['domain'], c['lab'])
    if c.get('nc'):
        cnt['nc'] += 1
        if c['expect']:
            cnt['nc_primary_accepts'] += 1
        if (not ok) and (not c['expect']):
            cnt['nc_rejected_both'] += 1
        if ok != c['expect']:
            cnt['disagree'] += 1; bad.append((c['level'], c['idx'], c['type'], c['domain'], c['tag'], ok, c['expect']))
    else:
        cnt['pos'] += 1
        if ok and c['expect']:
            cnt['pos_ok'] += 1
        if ok != c['expect']:
            cnt['disagree'] += 1; bad.append((c['level'], c['idx'], c['type'], c['domain'], c['tag'], ok, c['expect'], [list(map(str, f)) for f in fails][:3]))
cnt['cpu_s'] = time.process_time() - t0
json.dump(dict(counts=cnt, disagreements=bad), open(HERE + '/runs/window_gap_cases_arb.json', 'w'), indent=1)
print('ARB REPLAY window-gap:', cnt)
for b in bad[:20]:
    print('DISAGREE', b)
allgood = (cnt['pos_ok'] == cnt['pos'] and cnt['disagree'] == 0 and cnt['nc_rejected_both'] == cnt['nc'])
sys.exit(0 if allgood else 1)
