"""check_cases_arb.py -- independent replay of runs/proto_cases.json (or another case file) with handover_arb.py.
Compares the arb verdict with the expectation; prints integer counts; exit 0 iff every case behaves."""
import sys, os, json, time, copy
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from types_def import make_types
import handover_arb as HA

t0 = time.process_time()
fn = sys.argv[1]
need_cells = len(sys.argv) > 2 and sys.argv[2] == 'cells'
TY = make_types(load_cells=need_cells)
cases = json.load(open(fn))


def conv(x):
    if isinstance(x, str):
        try:
            return Fr(x)
        except ValueError:
            return x
    return x


def patched(types, patch):
    if not patch:
        return types
    types = copy.deepcopy(types)
    if patch[0] == 't1':
        _, tn, dn, t1 = patch
        types[tn]['domains'][dn]['t1'] = [tuple(conv(v) if i >= 2 else v for i, v in enumerate(c)) for c in t1]
    elif patch[0] == 'link':
        _, tn, ln, A, B, N, TT = patch
        types[tn]['links'][ln] = (A, B, [tuple(n) for n in N], [tuple(t) for t in TT])
    return types


n_ok = n_bad = 0
agree = 0
rows = []
for cs in cases:
    cert = dict(cs['cert'])
    cert['labels'] = {int(k): v for k, v in cert['labels'].items()}
    types = patched(TY, cs.get('patch'))
    ok, fails = HA.check(types, cert, cs['cls'], s_hi=Fr(cs['s_hi']), s_lo=Fr(cs['s_lo']))
    beh = (ok == cs['expect'])
    n_ok += beh; n_bad += (not beh)
    rows.append(dict(name=cs['name'], expect=cs['expect'], arb_ok=ok, behaves=beh, fails=[list(map(str, f)) for f in fails][:5]))
    print(('OK  ' if beh else 'BAD ') + cs['name'], ok, [list(map(str, f)) for f in fails][:3])
cpu = time.process_time() - t0
out = dict(file=fn, cases=len(cases), behave=n_ok, misbehave=n_bad, cpu_s=cpu, rows=rows)
json.dump(out, open(fn.replace('.json', '_arb.json'), 'w'), indent=1)
print('ARB CHECKER: cases %d behave %d misbehave %d cpu %.2f s' % (len(cases), n_ok, n_bad, cpu))
sys.exit(0 if n_bad == 0 else 1)
