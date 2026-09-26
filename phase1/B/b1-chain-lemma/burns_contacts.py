"""burns_contacts.py -- physical contact type of every link of Burns's chain certificate (FLOAT, F2 data):
for each used u-link (j,k): distance between the squares, which vertices realise the u-extremes,
and whether the extreme vertex lies on a face (V-E) or the faces overlap (E-E)."""
import sys, json, math
from fractions import Fraction as F
HERE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma'
d = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-local-e1/burns_F2_exact.json'))
L = float(F(d['L']))
P = [(float(F(s['x'])), float(F(s['y'])), math.atan2(float(F(s['sin'])), float(F(s['cos'])))) for s in d['squares']]
psi = math.radians(50.36811877244678); u = (math.cos(psi), math.sin(psi)); v = (-u[1], u[0])
def verts(x, y, ph):
    c, s = math.cos(ph), math.sin(ph)
    return [(x + (e1*c - e2*s)/2, y + (e1*s + e2*c)/2) for e1, e2 in ((1,1),(-1,1),(-1,-1),(1,-1))]
def dot(a, b): return a[0]*b[0] + a[1]*b[1]
out = {}
links = [(3, 14), (14, 1), (1, 4), (4, 6)]
for j, k in links:
    Vj, Vk = verts(*P[j]), verts(*P[k])
    hj = max(dot(u, p) for p in Vj); lk = min(dot(u, p) for p in Vk)
    topj = [i for i, p in enumerate(Vj) if dot(u, p) > hj - 1e-7]
    botk = [i for i, p in enumerate(Vk) if dot(u, p) < lk + 1e-7]
    # transverse ranges of the extreme sets
    tj = sorted(dot(v, Vj[i]) for i in topj); tk = sorted(dot(v, Vk[i]) for i in botk)
    kind = ('E-E' if len(topj) == 2 and len(botk) == 2 else 'V-E' if (len(topj) == 1) != (len(botk) == 1) else 'V-V')
    # does the extreme vertex/edge of j meet the extreme face of k (transverse overlap)?
    overl = min(tj[-1], tk[-1]) - max(tj[0], tk[0])
    out[f'{j}->{k}'] = dict(gap=lk - hj, top_vertices_of_j=topj, bottom_vertices_of_k=botk, kind=kind,
                            transverse_overlap=overl, angle_j_deg=math.degrees(P[j][2]), angle_k_deg=math.degrees(P[k][2]))
# walls / axis links
out['3 walls (x,y)'] = (min(p[0] for p in verts(*P[3])), min(p[1] for p in verts(*P[3])))
out['6 right wall'] = L - max(p[0] for p in verts(*P[6]))
out['6|8 y-gap'] = min(p[1] for p in verts(*P[8])) - max(p[1] for p in verts(*P[6]))
out['6|8 x-overlap'] = min(max(p[0] for p in verts(*P[6])), max(p[0] for p in verts(*P[8]))) - max(min(p[0] for p in verts(*P[6])), min(p[0] for p in verts(*P[8])))
out['8 ceiling'] = L - max(p[1] for p in verts(*P[8]))
for k2, v2 in out.items(): print(k2, v2)
json.dump(out, open(HERE + '/results/burns_contacts.json', 'w'), indent=1)
