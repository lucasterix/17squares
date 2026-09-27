from independent_physical import *
def box(coords,L='4'):
 return {'L':[L,L],'sq':[{'x':[str(x)]*2,'y':[str(y)]*2,'t':['0','0']} for x,y in coords]}
b=box([(F(1,2),F(1,2)),(F(3,2),1)]);status,old,new,_=geometry(b)
checks={'phantom_removed':('pair',0,1,2,3) in old and ('pair',0,1,2,3) not in new,
 'first_endpoint':('pair',0,1,2,0) in new,'other_owner_endpoint':('pair',1,0,0,2) in new,
 'walls_preserved':{d for d in old if d[0]=='wall'}=={d for d in new if d[0]=='wall'}}
vb=box([(F(1,2),F(1,2)),(F(3,2),F(3,2))]);_,_,rows,_=geometry(vb)
checks['vertex_vertex_two_normals']=('pair',0,1,2,0) in rows and ('pair',0,1,3,0) in rows
_,_,walls,_=geometry(box([(F(1,2),F(1,2))],'1'))
checks['positive_L_walls_exist']=any(d[0]=='wall' and d[-1]==1 and g[3]==iv(1) for d,g in walls.items())
checks['pure_L_at_optimum_rejected']=any(g.get(3,iv(0))[1]>0 for g in walls.values())
checks['zero_dot_allowed']=mul(iv(1),0)[0]>=0
checks['tiny_negative_not_allowed']=mul(iv(1),-F(1,10**20))[0]<0
for lo,hi in [('-1/5','0'),('0','1/5'),('-1/5','1/5')]:
 q={'x':['0','0'],'y':['0','0'],'t':[lo,hi]};_,ns,_=pose(q);co,si=ns[0]
 checks['chart_'+lo+'_'+hi]=all(co[0]<=(1-t*t)/(1+t*t)<=co[1] and si[0]<=2*t/(1+t*t)<=si[1] for t in [F(lo),F(hi),(F(lo)+F(hi))/2])
assert all(checks.values()),checks
r={'ok':True,'checks':checks,'scope':'Independent interval/physical-contact controls; producer tests separately retained.'}
(P/'INDEPENDENT_CONTROLS.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
