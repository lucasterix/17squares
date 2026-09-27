from core import P,F,I,trig,prepare,load,binding
import json,time
start=time.process_time();out=[]
for box in load():
    model=prepare(box);poses=[]
    for q in box['sq']:
        c,s=trig(I(*q['t']));u,v=(c,s),(-s,c)
        vv=[tuple((a*u[j]+b*v[j])*F(1,2) for j in (0,1)) for a,b in [(1,1),(-1,1),(-1,-1),(1,-1)]]
        poses.append(((I(*q['x']),I(*q['y'])),(u,v,(-c,-s),(s,-c)),vv))
    rows=[]
    for desc,g in model['physical']:
        if desc[0]=='pair':
            _,a,b,e,k=desc;n=poses[b][1][e];center=poses[a][0];w=poses[a][2][k]
            point=tuple(center[h]+w[h] for h in (0,1));L_coefficient=0
        else:
            _,a,k,ax,right=desc;sg=-1 if right else 1
            n=tuple(I(sg if h==ax else 0) for h in (0,1));center=poses[a][0];w=poses[a][2][k]
            point=tuple(center[h]+w[h] for h in (0,1));L_coefficient=right
        moment=point[0]*n[1]-point[1]*n[0]
        rows.append({'row':desc,'normal':[v.arr() for v in n],'point':[v.arr() for v in point],'moment_p_cross_n':moment.arr(),'L_coefficient':L_coefficient,'original_gradient':{str(k):v.arr() for k,v in g.items()}})
    out.append({'id':box['id'],'binding':binding(box),'rows':rows})
r={'format':'physical-wrench-features-v1','cpu_s':time.process_time()-start,'scope':'All retained outer-generator features; pair normal points from B toward vertex-owner A; wall normal inward; rigorous interval bounds','boxes':out}
(P/'physical_features.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'boxes':len(out),'rows':sum(len(r['rows']) for r in out),'cpu_s':r['cpu_s']}))
