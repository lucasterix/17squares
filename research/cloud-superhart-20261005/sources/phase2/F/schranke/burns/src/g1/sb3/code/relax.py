"""Which chart relaxation would admit the out-of-chart rim members?  For every e3 census member (all branches, r.2
excluded: same guides as r.1) whose point node is NOT in the certified union (layers EF, A, B, C), test hypothetical
(UNCERTIFIED) layers with sbh_core's exact search.  Output: counts per relaxation (VERMUTUNG-level guidance for
the next certification layer; nothing here is a theorem)."""
import os, sys, json, math
from fractions import Fraction as Q
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import sbh_core as SB, subnode
E3 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E2/e3-burns-rim/runs'
DEG = Q(314159265358979, 18 * 10 ** 15)
EF = SB.LAYERS['EF']
REL = {
    'R1_beta_down_-6': dict(EF, beta=(-6 * DEG, EF['beta'][1])),
    'R2_beta_up_+1.25': dict(EF, beta=(EF['beta'][0], Q(5, 4) * DEG)),
    'R3_rp_0.075': dict(EF, rp=Q(3, 40)),
    'R4_ra_2deg': dict(EF, ra=2 * DEG, beta=(-Q(7, 2) * DEG, Q(1, 4) * DEG)),
    'R5_sb1_slides': dict(EF, s14=(Q(-3, 20), Q(1, 20)), s4=(Q(-13, 50), Q(1, 20)), s16=(Q(-2, 25), Q(1, 20))),
    'R6_SBrec_0.15_2deg_[-6,3]': dict(rp=Q(3, 20), ra=2 * DEG, beta=(-6 * DEG, 3 * DEG), s14=(Q(-3, 20), Q(1, 20)),
                                     s4=(Q(-13, 50), Q(1, 20)), s16=(Q(-2, 25), Q(1, 20))),
}
tri = {}
for br in ('f11c3r1', 'f10c4'):
    for l in open(os.path.join(ROOT, 'runs', 'triage2_%s.jsonl' % br)):
        r = json.loads(l); tri[r['sib']] = r
out = dict(n_out=0, admitted={k: 0 for k in REL}, any=0, examples=[])
for br in ('f11c3r1', 'f10c4'):
    for l in open(os.path.join(E3, 'conf_%s.jsonl' % br)):
        rec = json.loads(l)
        t = tri.get(rec['id'])
        if not t or t.get('M', {}).get('in_chart'):
            continue
        out['n_out'] += 1
        pn = subnode.point_node(subnode.load_conf(rec)); sq = SB.node_squares(pn)
        hit = []
        for name, ly in REL.items():
            SB.LAYERS['_R'] = ly
            SB._LYF['_R'] = dict(rp=float(ly['rp']), ra=float(ly['ra']), b0=float(ly['beta'][0]), b1=float(ly['beta'][1]),
                                 s14=tuple(map(float, ly['s14'])), s4=tuple(map(float, ly['s4'])), s16=tuple(map(float, ly['s16'])))
            w = SB.search_piece(sq, SB.LMIN, SB.T, layers=('_R',))
            if w:
                out['admitted'][name] += 1; hit.append(name)
        out['any'] += bool(hit)
        if len(out['examples']) < 8:
            out['examples'].append(dict(sib=rec['id'][-20:], dL=round(float(Q(rec['L']) - SB.T), 4), hit=hit))
json.dump(out, open(os.path.join(ROOT, 'runs', 'relax.json'), 'w'), indent=1)
print(json.dumps(out))
