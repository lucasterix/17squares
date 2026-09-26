"""Census pipeline on the KKT levels found by archcheck that are not in basins_all (FLOAT)."""
import sys, json, glob, numpy as np
sys.dont_write_bytecode = True
from run_census import process, describe_trace
from cclib import normalize, best_straight_chain, signed_tilt_deg
from multichain import multichain
R = [json.loads(l) for f in sorted(glob.glob('../out/archcheck_w*.jsonl')) for l in open(f)]
new = [r for r in R if r.get('dist_to_catalogue', 1) > 1e-6 and r.get('kkt')]
with open('../out/census_extra.jsonl', 'w') as fo, open('../out/chains2_extra.jsonl', 'w') as fc:
    for q, r in enumerate(sorted(new, key=lambda r: r['L'])):
        it = dict(id='X%03d' % q, L=r['L'], P=r['sq'], src='arch-structural census, repolished: ' + r['path'])
        out = process(it)
        fo.write(json.dumps(out, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o)) + '\n')
        P, L, w, h = normalize(np.array(r['sq']))
        bc = best_straight_chain(P, L, step_deg=0.01, tol=1e-7)
        Q = np.array(P, float)
        if bc['mirror']:
            Q[:, 0] = L - Q[:, 0]; Q[:, 2] = np.pi - Q[:, 2]
        desc = describe_trace(bc['trace'], Q, L, bc['phi_frame'], [signed_tilt_deg(t) for t in Q[:, 2]])
        mc = multichain(P, L)
        fc.write(json.dumps(dict(id=it['id'], L=L, straight2=dict(bound=bc['bound'], slack=L - bc['bound'], phi=bc['phi'], seq=desc['seq'], squares=desc['squares']), multi=mc)) + '\n')
        tr = out['stress']['trans']
        print(it['id'], '%.9f' % L, 'types', out['types'], 'straight1 %.3e straight2 %.3e multi %.3e' % (out['straight']['slack'], L - bc['bound'], mc['slack']), mc['nonaxis'],
              'trans-min', [(m['size'], m['kind'], m['nonaxis']) for m in tr.get('minimal', [])][:4], 'alpha', [round(p.get('alpha', -1), 3) for p in out.get('pocket_decomp', [])][:1])
