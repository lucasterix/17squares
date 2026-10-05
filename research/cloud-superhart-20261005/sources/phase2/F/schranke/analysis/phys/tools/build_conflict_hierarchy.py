"""NUMERISCH: erweitert ein notwendiges Posemodell um sämtliche Graphkanten.
Stetige Maximal-Hilfsvariablen und vollständige Baumrechtecke.
"""
import argparse,json,time
from pathlib import Path
import numpy as np,highspy
from conditional_core_capacity import sha

def main():
    p=argparse.ArgumentParser();p.add_argument('report');p.add_argument('--tag',required=True);p.add_argument('--lp-seconds',type=float,default=300);p.add_argument('--exact-or',action='store_true');p.add_argument('--skip-lp',action='store_true');a=p.parse_args();start=time.process_time();r=json.load(open(a.report));assert r['complete_edge_cover'] and r['all_blocks_checked'] and r['all_oriented_edges_replayed'];assert sha(r['source_model'])==r['source_model_sha256'];assert sha(r['blocks_file'])==r['blocks_sha256'];d=np.load(r['blocks_file']);tree=d['tree'];live=d['live_variables'];blocks=d['block_pairs'];N=len(live)
    h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('threads',1);h.readModel(r['source_model']);lp=h.getLp();K=lp.num_col_;assert lp.col_names_==['p'+str(i) for i in range(K)];assert np.array_equal(np.sort(live),np.flatnonzero(np.asarray(lp.col_upper_)>.5))
    col=np.empty(len(tree),np.int32);inner=np.flatnonzero(tree[:,2]>=0);assert len(inner)==N-1;col[inner]=K+np.arange(len(inner),dtype=np.int32)
    for i,(lo,hi,l,rr) in enumerate(tree):
        if l<0:assert hi==lo+1;col[i]=live[lo]
    h.addCols(len(inner),np.zeros(len(inner)),np.zeros(len(inner)),np.ones(len(inner)),0,np.zeros(len(inner),np.int32),np.empty(0,np.int32),np.empty(0,float))
    for i in inner:h.passColName(int(col[i]),'a'+str(int(i)))
    parent=np.repeat(col[inner],2);children=col[tree[inner,2:4].ravel()];linkcols=np.stack([children,parent],axis=1);linkvals=np.tile([1.,-1.],len(parent));bc=col[blocks];cols=np.r_[linkcols.ravel(),bc.ravel()].astype(np.int32);values=np.r_[linkvals,np.ones(bc.size)];nr=len(parent)+len(blocks);ub=np.r_[np.zeros(len(parent)),np.ones(len(blocks))];h.addRows(nr,np.full(nr,-highspy.kHighsInf),ub,len(cols),np.arange(0,len(cols),2,dtype=np.int32),cols,values)
    T=K+len(inner)
    if a.exact_or:
        ocols=np.column_stack([col[inner],col[tree[inner,2]],col[tree[inner,3]]]).ravel().astype(np.int32);ovals=np.tile([1.,-1.,-1.],len(inner));h.addRows(len(inner),np.full(len(inner),-highspy.kHighsInf),np.zeros(len(inner)),len(ocols),np.arange(0,len(ocols),3,dtype=np.int32),ocols,ovals);h.changeColsIntegrality(T,np.arange(T,dtype=np.int32),np.full(T,highspy.HighsVarType.kInteger));nr+=len(inner)
    h.changeColsCost(T,np.arange(T,dtype=np.int32),np.zeros(T));f=Path('state',a.tag+'.mps');h.writeModel(str(f));build_cpu=time.process_time()-start;print('BUILD '+json.dumps(dict(columns=T,rows=h.getLp().num_row_,added_nonzeros=len(cols),exact_or=a.exact_or,cpu=build_cpu)),flush=True)
    point=None;status='NOT_RUN'
    if not a.skip_lp:
        if a.exact_or:h.changeColsIntegrality(T,np.arange(T,dtype=np.int32),np.full(T,highspy.HighsVarType.kContinuous))
        h.setOptionValue('solver','ipm');h.setOptionValue('run_crossover','off');h.setOptionValue('time_limit',h.getRunTime()+a.lp_seconds);h.run();status=h.modelStatusToString(h.getModelStatus())
    if h.getModelStatus()==highspy.HighsModelStatus.kOptimal:
        fpoint=Path('state',a.tag+'_lp_solution.npz');np.savez_compressed(fpoint,x=np.asarray(h.getSolution().col_value));point=str(fpoint)
    out=dict(type='full_conflict_hierarchy_model_numerical_v1',evidence='NUMERISCH',source_cover=a.report,source_cover_sha256=sha(a.report),source_model=r['source_model'],source_model_sha256=r['source_model_sha256'],source_graph=r['source_graph'],source_graph_sha256=r['source_graph_sha256'],source_domains=r['source_domains'],source_domains_sha256=r['source_domains_sha256'],complete_graph_edges=r['total_edges'],occupancy_columns=K,continuous_auxiliary_columns=0 if a.exact_or else len(inner),integer_auxiliary_columns=len(inner) if a.exact_or else 0,exact_or=a.exact_or,added_rows=nr,added_nonzeros=len(cols)+(len(ocols) if a.exact_or else 0),model=str(f),model_sha256=sha(f),lp_status=status,lp_solution=point,build_cpu=build_cpu,cpu=time.process_time()-start,given_model_numerically_excluded=h.getModelStatus()==highspy.HighsModelStatus.kInfeasible,whole_test_node_verified_exact=False,whole_test_node_numerically_excluded=False);Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps(out),flush=True)

if __name__=='__main__':main()
