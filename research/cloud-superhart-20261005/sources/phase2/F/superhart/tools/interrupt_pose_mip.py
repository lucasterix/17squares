"""NUMERISCH: dokumentierter HiGHS-Interrupt, äußere Konfliktseparation.

Es werden keine Zeilen in einem laufenden Solver ergänzt. Alle Kandidaten
werden gegen das vollständige aktuelle Zeilenmodell und den ganzen Graph
kontrolliert. Solver-Interrupt und negatives Suchergebnis sind kein Beweis.
"""
import argparse,json,time,hashlib
from pathlib import Path
import numpy as np,highspy
from scipy.sparse import csc_array

def main():
    p=argparse.ArgumentParser();p.add_argument('model');p.add_argument('--tag',required=True)
    p.add_argument('--rounds',type=int,default=10);p.add_argument('--round-cpu',type=float,default=30)
    p.add_argument('--solver-log',action='store_true');p.add_argument('--budget-cpu',type=float,default=400);p.add_argument('--solver-seconds',type=float,default=120)
    p.add_argument('--domains',default='data/charge_grid_0_angle_ends_domains.json');p.add_argument('--graph',default='state/charge_grid_0_angle_ends_graph.npz');p.add_argument('--resume-cuts',action='append',default=[]);a=p.parse_args();start=time.process_time()
    domains=json.load(open(a.domains));poses=domains['pose_classes'];K=len(poses)
    G=np.load(a.graph)['graph'];h=highspy.Highs()
    h.setOptionValue('output_flag',bool(a.solver_log));h.setOptionValue('threads',1)
    if a.solver_log:h.setOptionValue('log_to_console',False);h.setOptionValue('log_file',str(Path('logs',a.tag+'_solver.log')))
    h.readModel(a.model)
    lp=h.getLp();T=lp.num_col_;assert T>=K and lp.col_names_[:K]==['p'+str(i) for i in range(K)]
    assert all(name.startswith('a') for name in lp.col_names_[K:]),'unrecognised auxiliary columns'
    h.changeColsCost(T,np.arange(T,dtype=np.int32),np.zeros(T))
    h.changeColsIntegrality(K,np.arange(K,dtype=np.int32),np.full(K,highspy.HighsVarType.kInteger))
    integer_ids=np.flatnonzero(np.asarray(h.getLp().integrality_)==highspy.HighsVarType.kInteger)
    assert np.array_equal(integer_ids[:K],np.arange(K))
    flag=dict(stop=False,point=None,round_start=0.)
    def solution(event):
        z=np.asarray(event.data_out.mip_solution)
        if z.shape==(T,) and abs(z[:K].sum()-17)<1e-6 and np.max(abs(z[integer_ids]-np.rint(z[integer_ids])),initial=0)<1e-6:
            flag['point']=z.copy();flag['stop']=True
    def interrupt(event):
        if flag['stop'] or time.process_time()-flag['round_start']>=a.round_cpu or time.process_time()-start>=a.budget_cpu:event.interrupt()
    h.cbMipSolution.subscribe(solution);h.cbMipInterrupt.subscribe(interrupt)
    history=[];cuts=[];seen=set();excluded=False;graph_point=None;resumed=[]
    for file in a.resume_cuts:
        previous=json.load(open(file));assert previous['domains'] and previous['graph']
        for c in previous['added_cliques']:
            key=tuple(sorted(c));assert len(key)==len(set(key)) and np.all(G[np.ix_(key,key)]+np.eye(len(key),dtype=np.uint8)),'resumed clique is not valid in current graph'
            if key in seen:continue
            seen.add(key);cuts.append(list(key));resumed.append(list(key))
    if resumed:
        rs=np.r_[0,np.cumsum([len(c) for c in resumed])[:-1]].astype(np.int32);cs=np.asarray([j for c in resumed for j in c],np.int32);h.addRows(len(resumed),np.full(len(resumed),-highspy.kHighsInf),np.ones(len(resumed)),len(cs),rs,cs,np.ones(len(cs)))
    for iteration in range(a.rounds):
        if time.process_time()-start>=a.budget_cpu:break
        flag.update(stop=False,point=None,round_start=time.process_time())
        h.setOptionValue('time_limit',h.getRunTime()+min(a.solver_seconds,max(1.,a.budget_cpu-(time.process_time()-start))));h.run();status=h.getModelStatus()
        record=dict(iteration=iteration,status=h.modelStatusToString(status),cpu=time.process_time()-start,round_cpu=time.process_time()-flag['round_start'],nodes=h.getInfo().mip_node_count)
        if status==highspy.HighsModelStatus.kInfeasible:
            excluded=True;history.append(record);print('MIP '+json.dumps(record),flush=True);break
        sol=h.getSolution();z=np.asarray(sol.col_value)
        if flag['point'] is not None:z=flag['point']
        lp=h.getLp();m=lp.a_matrix_;assert m.format_==highspy.MatrixFormat.kColwise
        A=csc_array((m.value_,m.index_,m.start_),shape=(lp.num_row_,T));rv=np.asarray(A@z).ravel()
        violation=max(float(np.max(np.asarray(lp.row_lower_)-rv,initial=0)),float(np.max(rv-np.asarray(lp.row_upper_),initial=0)),float(np.max(np.asarray(lp.col_lower_)-z,initial=0)),float(np.max(z-np.asarray(lp.col_upper_),initial=0)))
        ids=np.flatnonzero(z[:K]>.5).tolist();valid=len(ids)==17 and np.max(abs(z[integer_ids]-np.rint(z[integer_ids])),initial=0)<1e-6 and violation<1e-6
        record.update(integer_candidate=bool(valid),maximum_model_violation=violation)
        if not valid:history.append(record);print('MIP '+json.dumps(record),flush=True);break
        ei,ej=np.nonzero(np.triu(G[np.ix_(ids,ids)],1));record.update(selected=ids,selected_assignment=[poses[i] for i in ids],pair_conflicts=len(ei),actual_packing=False)
        history.append(record);print('MIP '+json.dumps({k:v for k,v in record.items() if k not in ['selected','selected_assignment']}),flush=True)
        if not len(ei):
            graph_point=record;pointfile=Path('state',a.tag+'_graph_candidate.npz');np.savez_compressed(pointfile,x=z,selected=np.asarray(ids,np.int32));record['point_file']=str(pointfile);record['point_sha256']=hashlib.sha256(pointfile.read_bytes()).hexdigest();break
        batch=[];order=np.argsort(-G.sum(axis=1));rank=np.empty(K,np.int32);rank[order]=np.arange(K)
        for u,v in zip(ei,ej):
            c=[ids[u],ids[v]];available=G[c[0]].astype(bool)&G[c[1]].astype(bool)&(np.asarray(lp.col_upper_[:K])>.5)
            while np.any(available):
                options=np.flatnonzero(available);j=int(options[np.argmin(rank[options])]);c.append(j);available&=G[j].astype(bool)
            key=tuple(sorted(c))
            if key in seen:continue
            seen.add(key);assert np.all(G[np.ix_(key,key)]+np.eye(len(key),dtype=np.uint8));batch.append(list(key));cuts.append(list(key))
        if not batch:break
        starts=np.r_[0,np.cumsum([len(c) for c in batch])[:-1]].astype(np.int32);cols=np.asarray([j for c in batch for j in c],np.int32)
        h.addRows(len(batch),np.full(len(batch),-highspy.kHighsInf),np.ones(len(batch)),len(cols),starts,cols,np.ones(len(cols)))
    out=dict(type='interrupt_pose_mip_numerical_v1',evidence='NUMERISCH',source_model=a.model,source_model_sha256=hashlib.sha256(Path(a.model).read_bytes()).hexdigest(),occupancy_columns=K,auxiliary_columns=T-K,continuous_auxiliary_columns=T-len(integer_ids),integer_auxiliary_columns=len(integer_ids)-K,domains=a.domains,domains_sha256=hashlib.sha256(Path(a.domains).read_bytes()).hexdigest(),graph=a.graph,graph_sha256=hashlib.sha256(Path(a.graph).read_bytes()).hexdigest(),resumed_reports=a.resume_cuts,resumed_cliques=len(resumed),history=history,added_cliques=cuts,graph_compatible_candidate=graph_point,cpu=time.process_time()-start,given_model_numerically_excluded=excluded,whole_test_node_numerically_excluded=False,whole_test_node_verified_exact=False)
    Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps({k:v for k,v in out.items() if k not in ['history','added_cliques','graph_compatible_candidate']}),flush=True)

if __name__=='__main__':main()
