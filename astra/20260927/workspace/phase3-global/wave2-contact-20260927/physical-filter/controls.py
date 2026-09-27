from core import P,I,F,prepare,verify,binding,load
import json,time,copy
start=time.process_time();out=[]
def box(name,coords,L='2'):
 return {'id':name,'L':[L,L],'sq':[{'x':[x,x],'y':[y,y],'t':['0','0']} for x,y in coords]}
b=box('partial_edge_contact',[('1/2','1/2'),('3/2','1')]);m=prepare(b)
old={tuple(d) for d,g in m['old_union']};new={tuple(d) for d,g in m['physical']}
checks={
 'phantom_vertex_in_old':('pair',0,1,2,3) in old,
 'phantom_vertex_removed':('pair',0,1,2,3) not in new,
 'true_endpoint_owned_by_A_kept':('pair',0,1,2,0) in new,
 'true_endpoint_owned_by_B_kept':('pair',1,0,0,2) in new,
 'all_walls_preserved':{d for d in old if d[0]=='wall'}=={d for d in new if d[0]=='wall'},
 'right_top_wall_L_coefficient_one':all(g.get(6).lo==g.get(6).hi==1 for d,g in m['physical'] if d[0]=='wall' and d[-1]==1),
}
# Verifier arithmetic controls, explicitly synthetic generator list.
toy={'base':{'kind':'OPEN'},'physical':[(['toy'],{0:I(1)})],'old_union':[]}
c={'id':b['id'],'stage':'physical','kind':'NO_MINIMIZER_CONE','binding':binding(b),'v':['0']*6+['-1']}
checks['exact_zero_dot_accepted']=verify(toy,b,c)[0]
bad=copy.deepcopy(c);bad['v'][0]='-1/100000000000000000000';checks['minus_1e20_rejected']=not verify(toy,b,bad)[0]
bad=copy.deepcopy(c);bad['v'][-1]='0';checks['zero_L_rejected']=not verify(toy,b,bad)[0]
bad=copy.deepcopy(c);bad['v']=bad['v'][:-1];checks['short_vector_rejected']=not verify(toy,b,bad)[0]
bad=copy.deepcopy(c);bad['binding']['box_sha256']='0'*64;checks['wrong_binding_rejected']=not verify(toy,b,bad)[0]
bad=copy.deepcopy(c);bad['v'][0]='NaN';checks['NaN_rejected']=not verify(toy,b,bad)[0]
# Actual optimum cannot pass a direction that only decreases L.
opt=box('one_square_exact_optimum',[('1/2','1/2')],'1');mopt=prepare(opt)
zero={'id':opt['id'],'stage':'physical','kind':'NO_MINIMIZER_CONE','binding':binding(opt),'v':['0','0','0','-1']}
checks['exact_optimum_pure_L_direction_rejected']=not verify(mopt,opt,zero)[0]
if not all(checks.values()):raise ValueError(str(checks))
r={'status':'PASS_CONTROLS','checks':checks,'cpu_s':time.process_time()-start,'scope':'Geometry endpoint controls and verifier arithmetic controls; primary39 production still separate'}
(P/'CONTROLS.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
