"""scan node bounds over (r, w) grids for named configurations; writes JSONL"""
import sys
import json
import time
from fractions import Fraction as F
import os
import configs
import assemble
assemble.Node.PARVER = int(os.environ.get('PARVER', '1'))

U = 4.675530093604551
U_hi = F(6516737830346070288263373431971037812025159, 1393796574908163946345982392040522594123776)

names = sys.argv[1].split(',')
rs = [F(x) for x in sys.argv[2].split(',')]
ws = [F(x) for x in sys.argv[3].split(',')]
out = sys.argv[4]
maxn = int(sys.argv[5]) if len(sys.argv) > 5 else 60
with open(out, 'a') as fo:
    for name in names:
        sq, L = configs.get(name)
        cfg = assemble.Config(name, sq, L)
        for r in rs:
            for w in ws:
                t = time.time()
                res = assemble.node_bound(cfg, r, w, target=U_hi, max_nodes=maxn)
                b = res['bound_f']
                rec = {'name': name, 'Lref': L, 'r': str(r), 'w': str(w), 'r_f': float(r), 'w_f': float(w),
                       'bound': b, 'bound_minus_U': (b - U) if isinstance(b, float) else None,
                       'loss_vs_Lref': (L - b) if isinstance(b, float) else None,
                       'bound_exact': str(res['bound']) if res.get('bound') is not None else res.get('bound'),
                       'certified_gt_U': (res.get('bound') is not None and not isinstance(res['bound'], str)
                                          and res['bound'] > U_hi and res.get('ok', False)),
                       'ok': res.get('ok'), 'nforced': res['nforced'], 'nunforced': res['nunforced'],
                       'nodes': res.get('nodes'), 'capped': res.get('capped'), 'time': time.time() - t}
                fo.write(json.dumps(rec) + '\n'); fo.flush()
                print(name, float(r), float(w), b, rec['bound_minus_U'], rec['certified_gt_U'], res.get('nodes'),
                      res['nforced'], round(rec['time'], 2), flush=True)
