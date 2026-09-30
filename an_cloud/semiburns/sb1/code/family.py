"""Collect Burns-family configurations (FLOAT poses) into data/family.json."""
import json, math, ast, glob
import numpy as np
from fractions import Fraction as F
from chart import *
E3=P2+'/E2/e3-burns-rim/runs/'
T=4.675530093604551
fam=[]
def add(name,L,P,src):
    fam.append(dict(name=name,L=float(L),P=[[float(a) for a in r] for r in P],src=src))
LB,R=burns_ref(); add('burns_F2',LB,R,'le4/burns_F2_exact.json')
for fn in ['burns_f10c4_exact.json','burns_f11c3_exact.json']:
    L,P=load_exact(P2+'/F/fa-nearpack/'+fn); add(fn.split('_exact')[0],L,P,'fa-nearpack/'+fn)
for x in (json.loads(l) for l in open(P2+'/E/le4-atlas-exact/data/atlas_configs.jsonl')):
    if str(x['L']).startswith('4.67764'):
        P=[[p[0],p[1],wrap90(p[2])] for p in x['P']]; add('atlas_'+x['key'],x['L'],P,'le4/atlas_configs.jsonl')
def conf_file(fn,tag):
    for l in open(fn):
        d=json.loads(l); sq=d['squares']
        if isinstance(sq,str): sq=ast.literal_eval(sq)
        P=[]
        for s in sq:
            x,y,c,s_=(float(F(v)) for v in s[:4]); P.append([x,y,wrap90(math.atan2(s_,c))])
        add(tag+':'+d['id'][:60],float(F(d['L'])),P,fn.split('phase2/')[-1])
for fn,tag in [('conf_band_f10c4.jsonl','band10'),('conf_band_f11c3.jsonl','band11'),('conf_f10c4.jsonl','cen10'),
               ('conf_f11c3r1.jsonl','cen11'),('conf_mirror_surv5.jsonl','mirror')]:
    conf_file(E3+fn,tag)
json.dump(fam,open('../data/family.json','w'))
print(len(fam), 'configs;', 'L-T range %.5f..%.5f'%(min(f['L'] for f in fam)-T, max(f['L'] for f in fam)-T))
