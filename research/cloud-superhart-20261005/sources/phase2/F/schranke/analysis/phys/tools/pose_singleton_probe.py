"""NUMERISCH: vollständiges Rest-LP bei einer gewählten geometrischen Pose.
Ein Stichprobenlauf ist kein Ganzknotenausschluss. Komplette Einerguppen
müssen als vollständige Fallüberdeckung ausdrücklich ausgewiesen werden.
"""
import argparse,json,time
from pathlib import Path
import numpy as np,highspy
from scipy.sparse import csr_array
from conditional_core_capacity import sha

def main():
    ap=argparse.ArgumentParser();ap.add_argument('model');ap.add_argument('domains');ap.add_argument('graph');ap.add_argument('--tag',required=True);ap.add_argument('--group',default='mixed');ap.add_argument('--count',type=int,default=20);ap.add_argument('--seconds',type=float,default=20);ap.add_argument('--rounds',type=int,default=5);a=ap.parse_args();start=time.process_time();d=json.load(open(a.domains));G=np.load(a.graph)['graph'];poses=np.asarray(d['pose_classes']);roles=np.asarray(d['pose_roles']);K=len(poses)
    base=highspy.Highs();base.setOptionValue('output_flag',False);base.setOptionValue('threads',1);base.readModel(a.model);lp=base.getLp();ub=np.asarray(lp.col_upper_);assert lp.num_col_==K and lp.col_names_==['p'+str(i) for i in range(K)]
    x=np.load('state/charge_grid_0_chiral_corner_root_solution.npz')['x'];live=ub>.5
    if a.group=='hug':ids=np.flatnonzero(live&(poses[:,0]==1))
    elif a.group.startswith('corner'):ids=np.flatnonzero(live&(poses[:,0]==0)&(roles==int(a.group[-1])))
    elif a.group=='core':ids=np.flatnonzero(live&(poses[:,0]==4))
    elif a.group=='mid':ids=np.flatnonzero(live&(poses[:,0]==2))
    else:
        assert a.group=='mixed';ids=np.concatenate([np.flatnonzero(live&(poses[:,0]==ci))[np.argsort(-x[live&(poses[:,0]==ci)])[:4]] for ci in range(5)])
    selected=ids[np.argsort(-x[ids])][:a.count].tolist();complete=len(selected)==len(ids) and a.group in ['hug','corner1','corner2','corner3']
    z=np.load('state/charge_grid_0_fixed_hug_root_lp.npz');r=json.load(open('data/charge_grid_0_fixed_hug.json'));A=csr_array((z['values'],z['columns'],z['row_starts']),shape=(len(z['row_lower']),K));first=len(z['row_lower'])-r['cliques']-len(r['group_cuts']);cliques=A[first:first+r['cliques']]
    records=[]
    for trigger in selected:
        now=time.process_time();h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('threads',1);h.setOptionValue('solver','ipm');h.setOptionValue('run_crossover','off');h.passModel(lp);h.changeColsCost(K,np.arange(K,dtype=np.int32),np.zeros(K));bounds=ub.copy();bounds[G[trigger]!=0]=0;bounds[trigger]=1;lo=np.zeros(K);lo[trigger]=1;h.changeColsBounds(K,np.arange(K,dtype=np.int32),lo,bounds)
        seen=set();status='';history=[]
        for it in range(a.rounds):
            h.setOptionValue('time_limit',h.getRunTime()+a.seconds);h.run();status=h.modelStatusToString(h.getModelStatus());history.append(status)
            if h.getModelStatus()!=highspy.HighsModelStatus.kOptimal:break
            val=np.asarray(h.getSolution().col_value);violation=np.asarray(cliques@val).ravel()-1;new=[int(i) for i in np.argsort(-violation) if violation[i]>1e-6 and int(i) not in seen][:150]
            if not new:break
            block=cliques[new];h.addRows(len(new),np.full(len(new),-highspy.kHighsInf),np.ones(len(new)),len(block.data),block.indptr[:-1].astype(np.int32),block.indices.astype(np.int32),block.data);seen.update(new)
        excluded=h.getModelStatus()==highspy.HighsModelStatus.kInfeasible;model=None
        if excluded:model='state/'+a.tag+'_p'+str(trigger)+'.mps';h.writeModel(model)
        row=dict(trigger=trigger,pose=poses[trigger].tolist(),source_fraction=float(x[trigger]),class_name=['corner','hug','mid','ring','core'][poses[trigger,0]],status=status,lp_history=history,excluded=excluded,new_cliques=len(seen),remaining_variables=int((bounds>.5).sum()),model=model,cpu=time.process_time()-now);records.append(row);print('PROBE '+json.dumps(row),flush=True)
    out=dict(type='geometric_pose_singleton_lp_probe_v1',evidence='NUMERISCH',source_model_sha256=sha(a.model),source_domains_sha256=sha(a.domains),source_graph_sha256=sha(a.graph),group=a.group,total_group_candidates=len(ids),probed=len(selected),complete_forced_group_cover=complete,excluded=sum(r['excluded'] for r in records),records=records,cpu=time.process_time()-start,whole_test_node_numerically_excluded=complete and all(r['excluded'] for r in records),whole_test_node_verified_exact=False);Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps({k:v for k,v in out.items() if k!='records'}),flush=True)
if __name__=='__main__':main()
