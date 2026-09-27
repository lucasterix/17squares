"""Structure of the band saddles (FLOAT): for each pass file, the squares that rotate/move most along the band, their angles
at the endpoints and at the highest image, the side profile along the band, and the contact count at the highest image.
-> runs/saddle_structure.json"""
import sys, os, json, glob, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nlp import pair_gaps, tilts_deg, normalize
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit'
U = 4.675530093604550951634
n = 17
out = {}
for f in sorted(glob.glob(ME + '/runs/passes/*.json')):
    r = json.load(open(f))
    if not r.get('ok'):
        continue
    K = r['K']
    Z = np.array(r['band'])
    ims = [None] + [Z[k * 3 * n:(k + 1) * 3 * n] for k in range(K - 1)] + [None]
    s = np.array(r['sides'])
    kmax = int(np.argmax(s))
    S = np.array(r['saddle'])
    first, last = ims[1], ims[K - 1]
    dth = np.degrees(np.abs(last[2 * n:] - first[2 * n:]))
    dc = np.hypot(last[:n] - first[:n], last[n:2 * n] - first[n:2 * n])
    mov = [int(i) for i in np.argsort(-dth)[:4]]
    G = pair_gaps(normalize(S)[0])
    nc = int((G[np.triu_indices(n, 1)] < 1e-6).sum())
    prof = [round(float(v - U), 5) for v in s]
    out[os.path.basename(f)] = dict(A=r['A_level'], B=r['B_level'], pass_minus_U=r['lam_minus_U'], highest_image=kmax, K=K,
                                    rotating_squares=mov, rotation_deg=[round(float(dth[i]), 2) for i in mov],
                                    angles_first=[round(float(tilts_deg(first)[i]), 2) for i in mov],
                                    angles_saddle=[round(float(tilts_deg(S)[i]), 2) for i in mov],
                                    angles_last=[round(float(tilts_deg(last)[i]), 2) for i in mov],
                                    max_centre_move=round(float(dc.max()), 3), contacts_saddle=nc, side_profile_minus_U=prof)
    print(os.path.basename(f), json.dumps({k: v for k, v in out[os.path.basename(f)].items() if k != 'side_profile_minus_U'}))
json.dump(out, open(ME + '/runs/saddle_structure.json', 'w'), indent=1)
