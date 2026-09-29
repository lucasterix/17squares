"""g10 node test with FREE rattlers: rattler classes enlarged to +-R (position) and angle window A (deg; 45 = any angle)."""
import sys, json, math
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/scripts')
import nodes_b2 as nb, g10_nodebox as gn, rattlers as rt
from fractions import Fraction as F
B = nb.load_basins()
out = open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/runs/g10_rattler.jsonl', 'a')
for spec in sys.argv[1:]:
    parts = spec.split(':'); bn, R, A = parts[0], float(parts[1]), float(parts[2]); OFF = float(parts[3]) if len(parts) > 3 else 0.0
    cls = nb.build_classes(B[bn], 0.05, 1.0, None, 0)
    rats = [i for i, _ in rt.rattlers(B[bn])]
    P = nb.scaled_poses(B[bn])
    for i in rats:
        x, y, d = P[i]
        RF = F(R).limit_denominator(1000); X, Y = nb.rat(x), nb.rat(y)
        cls[i]['box'] = [str(max(F(0), X - RF)), str(min(nb.T, X + RF)), str(max(F(0), Y - RF)), str(min(nb.T, Y + RF))]
        if A >= 45:
            cls[i]['k0'], cls[i]['k1'], cls[i]['signs'] = 0, nb.NFULL, [1, -1]
        else:
            dd = d + OFF
            dd = dd - 90 if dd > 45 else (dd + 90 if dd <= -45 else dd)
            k0, k1, s = nb.angle_slice(dd, A); cls[i]['k0'], cls[i]['k1'], cls[i]['signs'] = k0, k1, s
    r = gn.certify(cls, 'rat_%s_R%g_A%g_O%g' % (bn, R, A, OFF), rounds=10, max_nodes=300)
    r.update(spec=spec, rattlers=rats)
    json.dump(dict(classes=cls), open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/runs/g10nodes/rat_%s_R%g_A%g_O%g.json' % (bn, R, A, OFF), 'w'))
    out.write(json.dumps(r, default=str) + '\n'); out.flush()
    print(json.dumps({k: r[k] for k in ('tag', 'ok', 'rounds', 'cpu', 'rmax', 'wmax_deg', 'last_bound', 'rattlers')}, default=str), flush=True)
