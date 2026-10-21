"""xc_ledger.py -- checks the auditor's run files: for a box and a (mode, grid), every root file exists,
has status CLOSED, 0 leaves, the expected parameters, a root node equal to the enumeration of
xc_cert.roots(), and the sha256 of the CURRENT xc_cert.py / xc_trig.py.  Prints totals.
usage: python3 xc_ledger.py BOXSPEC DIR MODE GRID [MINEXP TMIN]"""
import sys, os, json
from fractions import Fraction as Fr
import xc_cert as X
spec, dr, mode, grid = sys.argv[1:5]
minexp = int(sys.argv[5]) if len(sys.argv) > 5 else 7
tmin = sys.argv[6] if len(sys.argv) > 6 else '1/4000'
tls = X.parse_box(spec); rts, same = X.roots(tls)
tag = spec.replace('/', 'o').replace(':', '-').replace(',', '_')
cur = X.code_hash(); bad = []; tot = 0; stat = {}
for r in range(len(rts)):
    f = os.path.join(dr, '%s__%s_%s_r%02d.json' % (tag, mode, grid, r))
    if not os.path.exists(f):
        bad.append(('missing', r)); continue
    J = json.load(open(f))
    ok = (J['status'] == 'CLOSED' and J['n_leaves'] == 0 and J['box'] == spec and J['root'] == r and
          J['mode'] == mode and J['grid'] == grid and J['minexp'] == minexp and J['tmin'] == tmin and
          J['code'] == cur and J['root_node'] == [o.ser() for o in rts[r]] and J['n_roots'] == len(rts))
    if not ok:
        bad.append(('bad', r, J['status'], J['n_leaves']))
    tot += J['nodes']
    for k, v in J['stat'].items():
        stat[k] = stat.get(k, 0) + v
print('box', spec, 'mode', mode, 'grid', grid, 'roots', len(rts), 'symmetric' if same else 'ranked',
      'nodes', tot, 'stat', stat)
if bad:
    print('XC_LEDGER FAIL', bad[:20]); sys.exit(1)
print('XC_LEDGER PASS')
