"""FLOAT: frame pattern (D=4/5 at side T, centres scaled by T/L) of every atlas variant with L-U <= 0.01.
Pattern = (occupied corners, side counts B,R,T,L); E1 pattern = 4 corners, side counts (1,2,2,2) up to D4."""
import json, sys
import numpy as np
ME='/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact'
T=4675530093604551/10**15; D=0.8; U=4.675530093604551
def pattern(P, L):
    c = P[:, :2]*T/L
    corners=set(); sides={'B':0,'R':0,'T':0,'L':0}; f=0
    for x,y in c:
        near={'L':x<D,'R':T-x<D,'B':y<D,'T':T-y<D}
        nw=[k for k,v in near.items() if v]
        if not nw: continue
        f+=1
        if len(nw)==2:
            corners.add(''.join(sorted(nw)))
        elif len(nw)==1:
            sides[nw[0]]+=1
        else:
            raise ValueError('3 walls')
    return f, sorted(corners), sides
def canon(corners, sides):
    # E1 pattern test: 4 corners and multiset of side counts {1,2,2,2}
    return len(corners)==4 and sorted(sides.values())==[1,2,2,2]
out=[]
for line in open(ME+'/data/atlas_configs.jsonl'):
    d=json.loads(line)
    if d['L']-U>0.01+1e-9: continue
    P=np.array(d['P'],float)
    f,cor,sid=pattern(P,d['L'])
    # min wall-distance margin to the threshold D (robustness of the pattern)
    c=P[:,:2]*T/d['L']
    dist=np.minimum.reduce([c[:,0],T-c[:,0],c[:,1],T-c[:,1]])
    marg=float(np.min(np.abs(np.concatenate([c[:,0],T-c[:,0],c[:,1],T-c[:,1]])-D)))
    out.append(dict(level='%.6f'%d['L'],key=d['key'],f=f,corners=cor,sides=sid,e1pat=canon(cor,sid),thr_margin=marg))
json.dump(out,open(sys.argv[1],'w'),indent=0)
from collections import defaultdict
agg=defaultdict(list)
for o in out: agg[o['level']].append((o['e1pat'],o['f'],''.join(o['corners']) if False else len(o['corners']),tuple(sorted(o['sides'].values())),round(o['thr_margin'],3)))
for k in sorted(agg):
    s=set((a,b,c,d) for a,b,c,d,e in agg[k])
    print(k, len(agg[k]), s, 'min thr margin', min(e for *_,e in agg[k]))
