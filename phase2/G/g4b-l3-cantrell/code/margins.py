"""Cell margins of the word links at the basins (FLOAT): for link j with Delta = zB - zA,
margin_j = min( rho - |m.Delta| over transverse axes m,  n.Delta + rho over candidate normals n ),
i.e. how far Delta lies inside the open forcing cell F_j (sup-norm-type slack).  Also the separation gap of the
realised normal (0 = contact)."""
import sys, math, json
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code')
from closed import *
import numpy as np

out = {}
for nm, W, P, keepH, keepF in (('C', C_WORD, C_P, C_ARCH, None), ('L3', L3_WORD, L3_P, L3_H, L3_F)):
    ang = {q: P[q, 2] for q in W.SQ}
    rows = []
    for link in W.LINKS:
        name, A, B, kind, nom = link
        psi, sep, rho, axes = W.link_data(link, ang, 0)
        D = P[B, :2] - P[A, :2]
        ms = []
        for (a, kd) in axes:
            m = unit(a)
            ms.append(rho - abs(m @ D) if kd == 'T' else (m @ D) + rho)
        gap = unit(psi) @ D - sep
        tag = ('H' if name in keepH else '') + ('F' if keepF and name in keepF else '')
        rows.append((name, kind, tag, float(min(ms)), float(gap)))
    rows.sort(key=lambda r: r[3])
    out[nm] = rows
    print('==', nm)
    for r in rows:
        print('  %-6s %-2s %-3s cell margin %.4f  gap %.1e' % r)
json.dump(out, open(DIR + '/runs/margins.json', 'w'), indent=1)
