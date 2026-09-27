"""FLOAT scan: every atlas variant (235 configs, 68 levels) x every certified type x 8 D4 images -> all embeddings
satisfying the relaxed type conditions (block angles within 1 deg of the hub, frame within 1 deg, cells > -0.02);
per embedding and certified domain the float slacks.  Positive controls: the theorems' own reference basins.
Output runs/scan_float.json.  FLOAT (identification only; the exact evaluation is member_arb.py / member_iv.py)."""
import sys, json, math, time
import numpy as np
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact/code')
from lib import *
from fractions import Fraction as Fr

T = make_types()


def ref_packings():
    out = {}
    d = json.load(open(ME + '/data/burns_F2_exact.json'))
    P = np.array([[float(Fr(s['x'])), float(Fr(s['y'])), math.atan2(float(Fr(s['sin'])), float(Fr(s['cos'])))] for s in d['squares']])
    out['REF_BURNS_S42'] = (P, float(Fr(d['L'])))
    e = json.load(open(ME + '/data/e1_exact.json'))
    P = np.array([[s['float'][0], s['float'][1], math.atan2(s['float'][3], s['float'][2])] for s in e['squares']])
    out['REF_E1_EXACT'] = (P, U_FLOAT)
    B = json.load(open(ME + '/data/g4b_basins_all_copy.json'))
    B.sort(key=lambda r: r['L'])
    for nm, idx in (('REF_L3_B004', 4), ('REF_CANTRELL_B006', 6)):
        P = np.array(B[idx]['sq'], float)
        c, s = np.cos(P[:, 2]), np.sin(P[:, 2])
        V = []
        for i in range(len(P)):
            for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
                V.append(P[i, :2] + 0.5 * (e1 * np.array([c[i], s[i]]) + e2 * np.array([-s[i], c[i]])))
        V = np.array(V)
        mn, mx = V.min(0), V.max(0)
        P[:, 0] -= mn[0]; P[:, 1] -= mn[1]
        out[nm] = (P, float(max(mx - mn)))
    return out


def scan_one(P, L):
    found = []
    for tn, t in T.items():
        for g in D4:
            Pg = d4_float(P, L, g)
            for roles in embed_search(t, Pg):
                doms = []
                for dom in t['domains']:
                    sl, ph = slacks_f(t, Pg, roles, dom)
                    doms.append(dict(name=dom['name'], T1=float(sl['T1']), T2=float(sl['T2']), T3=float(sl['T3']), T4=float(sl['T4']),
                                     inside=bool(min(sl['T1'], sl['T2'], sl['T3'], sl['T4']) > 0)))
                sl, ph = slacks_f(t, Pg, roles, t['domains'][0])
                found.append(dict(type=tn, g=list(g), roles={str(k): v for k, v in roles.items()},
                                  angles={str(k): round(v, 6) for k, v in ph.items()},
                                  t1={k: float(v) for k, v in t['t1'](ph).items()}, cells={k: float(v) for k, v in sl['T4_by_link'].items()}, domains=doms))
    return found


if __name__ == '__main__':
    t0 = time.process_time()
    out = dict(refs={}, variants=[])
    for nm, (P, L) in ref_packings().items():
        f = scan_one(P, L)
        out['refs'][nm] = f
        print(nm, 'L=%.9f' % L, [(x['type'], x['g'], [d['inside'] for d in x['domains']]) for x in f], flush=True)
    A = load_atlas()
    for k, v in enumerate(A):
        f = scan_one(v['P'], v['L'])
        out['variants'].append(dict(level=v['level'], key=v['key'], id0=v['ids'][0], L=v['L'], emb=f))
        ins = sorted(set((x['type'], d['name'][:18]) for x in f for d in x['domains'] if d['inside']))
        print(k, v['level'], v['ids'][0], 'embeddings', len(f), 'inside', ins, flush=True)
    out['cpu_s'] = time.process_time() - t0
    json.dump(out, open(ME + '/runs/scan_float.json', 'w'), indent=0)
    print('cpu', out['cpu_s'])
