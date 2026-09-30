import json, math, ast, numpy as np, collections
from fractions import Fraction as F
from rimcmp import *
spec=pocket_spec(beta=(math.radians(-10),math.radians(3)))
for tag,cf,ev in [('f10c4 r.0.4','conf_f10c4.jsonl','e2e/e3_f10c4/events.jsonl'),('f11c3 r.1','conf_f11c3r1.jsonl','e2e/e3_f11c3r1/events.jsonl')]:
    N=load_nodes(E3+ev); stat=collections.Counter(); rpn=[]; angw=[]
    for l in open(E3+'runs/'+cf):
        d=json.loads(l); L=float(F(d['L']))
        if d['id'] not in N or L-T>=0.01: continue
        sq=ast.literal_eval(d['squares']) if isinstance(d['squares'],str) else d['squares']
        P=[(float(F(s[0])),float(F(s[1])),math.atan2(float(F(s[3])),float(F(s[2])))) for s in sq]
        cls=N[d['id']]; lam,gB,m,beta,pv,av=gauge(P,L,spec,0.05,math.radians(2)); A=assign(P,L,cls)
        if A is None: stat['nomatch']+=1; continue
        posloc=True; angloc=True; worst=0.0; aw=0.0
        for i,q in enumerate(spec['core']):
            j=m[i]; k,g=A[j]; c=cls[k]; b=[float(F(v)) for v in c['box']]
            wa=math.degrees(2*math.atan(min(c['k1']/6000,THI)))-math.degrees(2*math.atan(c['k0']/6000))
            if max(b[1]-b[0],b[3]-b[2])>0.13: posloc=False
            if wa>3.1: angloc=False
            aw=max(aw,wa)
            if c['n']==1 or q in (3,13):
                for u in (b[0],b[1]):
                    for v in (b[2],b[3]):
                        x,y,_=inv_img(g,u,v,0.0); pb=d4(np.array([[x*L/T,y*L/T,0.0]]),L,gB)[0,:2]; dd=pb-REF[q,:2]
                        for (a,lo,hi) in spec['rows'][q]: worst=max(worst,lo-(a@dd),(a@dd)-hi)
        stat[('pos-loc' if posloc else 'pos-wide')+'/'+('ang-loc' if angloc else 'ang-wide')]+=1
        if posloc: rpn.append(worst)
        if angloc: angw.append(aw)
    print(tag,'members L-T<0.01:',dict(stat))
    if rpn: print('   pos-localised: needed r_p (box corners, rigid rows, slides in slots) med %.3f  p90 %.3f  max %.3f'%(np.median(rpn),np.percentile(rpn,90),max(rpn)))
    if angw: print('   ang-localised: max class angle width med %.2f max %.2f deg'%(np.median(angw),max(angw)))
