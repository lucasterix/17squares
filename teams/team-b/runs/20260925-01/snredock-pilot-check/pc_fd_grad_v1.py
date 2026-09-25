"""snredock-pilot-check: finite-difference check of the engine's rigid gradient at the best P2 state (float, discovery only).

Input: fd/fd_out_P2-019.json written by `node ../snredock/sn_redock_v1.js expand fd/fd_spec_P2-019.json fd/fd_out_P2-019.json`
(case 0 = P2-019 best params; cases 2k+1, 2k+2 = param k shifted by +h, -h, h = 1e-7).  Compares the engine's analytic
18-component gradient with central differences of the engine energy.  Writes pc_fd_grad_v1.json.  Never -O.
"""
import json, os, sys
if not __debug__:
    raise SystemExit('never run with -O')
HERE = os.path.dirname(os.path.abspath(__file__))
o = json.load(open(os.path.join(HERE, 'fd', 'fd_out_P2-019.json'), encoding='utf-8'))
res = o['results']
g = [float(v) for v in res[0]['grad']]
h = 1e-7
rows, worst = [], 0.0
for k in range(len(g)):
    fd = (float(res[2 * k + 1]['E_engine']) - float(res[2 * k + 2]['E_engine'])) / (2 * h)
    rel = abs(fd - g[k]) / max(1e-12, abs(g[k]), abs(fd))
    worst = max(worst, rel)
    rows.append({'k': k, 'analytic': g[k], 'central_fd': fd, 'rel_diff': rel})
out = {'tool': 'pc_fd_grad_v1.py', 'label': 'float discovery check', 'E0': res[0]['E_engine'], 'engine_sha256': o['engine_sha256'],
       'core_sha256': o['core_sha256'], 'max_rel_diff': worst, 'rows': rows, 'PASS': worst < 1e-4}
with open(os.path.join(HERE, 'pc_fd_grad_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, indent=1)
    f.write('\n')
print(json.dumps({k: out[k] for k in ('E0', 'max_rel_diff', 'PASS')}))
for r in rows:
    print(r['k'], '%.6e %.6e %.2e' % (r['analytic'], r['central_fd'], r['rel_diff']))
sys.exit(0 if out['PASS'] else 1)
