"""snredock-pilot-check: finite-difference check of the engine's rigid gradient, version 2 (float, discovery only).

v1 (pc_fd_grad_v1.py) found that central differences at P2-019's best state disagree with the analytic rotation
components of 4 of 6 groups while all translation components agree.  v2 tests the kink explanation:
  (a) at P2-019's best state, forward and backward one-sided differences (h = 1e-6, 1e-8) of the phi components;
  (b) at two generic states (initial params of P2-000 and P2-050; no descent, so no reason to sit on a kink),
      central differences h = 1e-7 for all 18 components.
Input: fd/fd_out2.json from `node ../snredock/sn_redock_v1.js expand fd/fd_spec2.json fd/fd_out2.json`, meta fd/fd_spec2_meta.json.
Writes pc_fd_grad_v2.json.  Never -O.
"""
import json, os, sys
if not __debug__:
    raise SystemExit('never run with -O')
HERE = os.path.dirname(os.path.abspath(__file__))
o = json.load(open(os.path.join(HERE, 'fd', 'fd_out2.json'), encoding='utf-8'))['results']
meta = json.load(open(os.path.join(HERE, 'fd', 'fd_spec2_meta.json'), encoding='utf-8'))
base = {}
for i, (sid, k, h) in enumerate(meta):
    if k is None:
        base[sid] = i
E = lambda i: float(o[i]['E_engine'])
a = {}
b019 = base['best019']
g019 = [float(v) for v in o[b019]['grad']]
for i, (sid, k, h) in enumerate(meta):
    if sid == 'best019' and k is not None:
        a.setdefault(k, {'analytic': g019[k]})[f'h={h:g}'] = (E(i) - E(b019)) / h
gen = {}
worst_gen = 0.0
for sid in ('P2-000', 'P2-050'):
    b = base[sid]
    g = [float(v) for v in o[b]['grad']]
    rows = []
    for k in range(18):
        ip = next(i for i, m in enumerate(meta) if m[0] == sid and m[1] == k and m[2] > 0)
        im = next(i for i, m in enumerate(meta) if m[0] == sid and m[1] == k and m[2] < 0)
        fd = (E(ip) - E(im)) / 2e-7
        rel = abs(fd - g[k]) / max(1e-12, abs(g[k]), abs(fd))
        worst_gen = max(worst_gen, rel)
        rows.append([k, g[k], fd, rel])
    gen[sid] = {'E0': o[b]['E_engine'], 'rows': rows}
kink = {}
for k, v in a.items():
    fw, bw = v['h=1e-08'], v['h=-1e-08']
    kink[k] = {'analytic': v['analytic'], 'forward_1e-8': fw, 'backward_1e-8': bw, 'forward_1e-6': v['h=1e-06'], 'backward_1e-6': v['h=-1e-06'],
               'one_sided_differ': abs(fw - bw) > 1e-3 * max(abs(fw), abs(bw), 1e-12),
               'analytic_equals_a_one_sided': min(abs(v['analytic'] - fw), abs(v['analytic'] - bw)) <= 1e-4 * max(abs(v['analytic']), 1e-12)}
out = {'tool': 'pc_fd_grad_v2.py', 'label': 'float discovery check', 'kink_test_P2-019_best': kink,
       'generic_states_max_rel_diff': worst_gen, 'generic': gen,
       'PASS': worst_gen < 1e-4}
with open(os.path.join(HERE, 'pc_fd_grad_v2.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, indent=1)
    f.write('\n')
print(json.dumps({'kink': kink, 'generic_max_rel': worst_gen, 'PASS': out['PASS']}, indent=1))
sys.exit(0 if out['PASS'] else 1)
