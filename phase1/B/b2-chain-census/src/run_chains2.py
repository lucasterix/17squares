"""Second pass (FLOAT): straight layered chain with exact mixing (cclib, bracket version) and multi-angle
layered chain (multichain) for every item; writes out/chains2.jsonl."""
import sys, os, json, time
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from run_census import load_items, describe_trace
from cclib import normalize, best_straight_chain, verts, signed_tilt_deg
from multichain import multichain

outp = sys.argv[1]
items = load_items(4.75)
with open(outp, 'w') as f:
    for it in items:
        t0 = time.time()
        P, L, w, h = normalize(np.array(it['P'], float))
        bc = best_straight_chain(P, L, step_deg=0.01, tol=1e-7)
        Q = np.array(P, float)
        if bc['mirror']:
            Q[:, 0] = L - Q[:, 0]; Q[:, 2] = np.pi - Q[:, 2]
        tf = [signed_tilt_deg(t) for t in Q[:, 2]]
        desc = describe_trace(bc['trace'], Q, L, bc['phi_frame'], tf)
        mc = multichain(P, L)
        r = dict(id=it['id'], L=L, straight2=dict(bound=bc['bound'], slack=L - bc['bound'], phi=bc['phi'],
                                                  seq=desc['seq'], squares=desc['squares']),
                 multi=mc, time=time.time() - t0)
        f.write(json.dumps(r) + '\n'); f.flush()
        print(it['id'], '%.7f' % L, 'straight2 %.3e' % (L - bc['bound']), 'multi %.3e' % mc['slack'], mc['nonaxis'],
              'turns', mc['n_turn'], 'conv', mc['converged'], flush=True)
