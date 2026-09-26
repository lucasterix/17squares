"""extra negative controls for the normalisation-based variant (g+) and the strongest propagation variants:
at s_prof + eps for eps in {1e-4, 1e-2} every run must find a packing that passes verify_packing."""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from engine6 import *            # noqa
import engine6 as E6
sys.path.insert(0, E6.BASE)
from engine import verify_packing
from instrument import case_params
from realrun import build
G = os.path.dirname(HERE)
CASES = ['n5_mix_e3', 'n5_2x30_e3_v', 'n6_3x0_3x45_e2_v', 'n6_4x0_2x30_e3_v', 'n7_6x0_1x45_e3_v', 'n7_4x0_3x30_e2_v',
         'n8_5x0_3x20fix_e2_v', 'n8_4x0_4x45fix_e2_v']
out = []
ok_all = True
for var in sys.argv[1:]:
    for case in CASES:
        ang, L, ekw = case_params(case)
        r0 = json.load(open(os.path.join(G, 'base', 'results', case + '.json')))
        for eps in (1e-4, 1e-2):
            Lc = r0['s_prof'] + eps
            pr = Profile(ang, Lc, case)
            eng = build(var, pr, ekw)
            t0 = time.process_time()
            r = eng.dfs(stop_on_packing=True, max_nodes=300000, time_limit=300)
            d = dict(var=var, case=case, eps=eps, nodes=r['nodes'], found=r['packing'] is not None, cpu=time.process_time() - t0)
            if r['packing'] is not None:
                ov, cont = verify_packing(pr, r['packing'])
                d.update(overlap=float(ov), container=float(cont), ok=bool(ov <= 1e-6 and cont <= 1e-6))
            else:
                d['ok'] = False
                d['complete'] = r['complete']
            ok_all &= d['ok']
            out.append(d)
            print(d, flush=True)
json.dump(dict(runs=out, all_ok=ok_all), open(os.path.join(G, 'results', 'ctrl_extra_%s.json' % '-'.join(sys.argv[1:])), 'w'), indent=1)
print('ALL OK' if ok_all else 'SOME CONTROL FAILED', sum(d['ok'] for d in out), '/', len(out))
sys.exit(0 if ok_all else 1)
