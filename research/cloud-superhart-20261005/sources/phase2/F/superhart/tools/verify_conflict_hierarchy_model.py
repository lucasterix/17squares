"""Unabhängiger gespeicherter Zeilenreplay der endlichen Graph-Erweiterung.
Die ursprünglichen Ladungszeilen und die Geometrie werden hier nicht exakt
verifiziert. Alle neu angehängten Koeffizienten sind exakt dargestellte ±1.
"""
import argparse,json,time
from pathlib import Path
import numpy as np,highspy
from scipy.sparse import csc_array
from conditional_core_capacity import sha

def read(path):
    h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('threads',1);assert h.readModel(path)==highspy.HighsStatus.kOk;return h.getLp()

def main():
    p=argparse.ArgumentParser();p.add_argument('report');a=p.parse_args();start=time.process_time();r=json.load(open(a.report));assert r['whole_test_node_verified_exact'] is False and sha(r['model'])==r['model_sha256'];b=json.load(open(r['source_cover']));assert sha(r['source_cover'])==r['source_cover_sha256'] and sha(b['blocks_file'])==b['blocks_sha256'];d=np.load(b['blocks_file']);tree=d['tree'];live=d['live_variables'];blocks=d['block_pairs'];base=read(r['source_model']);lp=read(r['model']);K=base.num_col_;assert lp.col_names_[:K]==base.col_names_==['p'+str(i) for i in range(K)];col=np.empty(len(tree),np.int32);inner=[]
    names=lp.col_names_;lower=lp.row_lower_;upperbounds=lp.row_upper_;collo=lp.col_lower_;colup=lp.col_upper_
    name_index={name:i for i,name in enumerate(names)}
    for i,(lo,hi,l,rr) in enumerate(tree):
        if l<0:assert hi==lo+1;col[i]=live[lo]
        else:col[i]=name_index['a'+str(i)];inner.append(i)
    m=lp.a_matrix_;assert m.format_==highspy.MatrixFormat.kColwise;A=csc_array((m.value_,m.index_,m.start_),shape=(lp.num_row_,lp.num_col_)).tocsr();idx=base.num_row_;rows=0
    assert collo[:K]==base.col_lower_ and colup[:K]==base.col_upper_
    def check(cols,vals,upper):
        nonlocal idx,rows
        begin,end=A.indptr[idx:idx+2];expected=dict(zip(map(int,cols),map(float,vals)));assert end-begin==len(expected) and dict(zip(map(int,A.indices[begin:end]),map(float,A.data[begin:end])))==expected;assert lower[idx]==-highspy.kHighsInf and upperbounds[idx]==upper;idx+=1;rows+=1
    for i in inner:
        for child in tree[i,2:4]:check([col[child],col[i]],[1,-1],0)
    for i,j in blocks:check([col[i],col[j]],[1,1],1)
    if r['exact_or']:
        for i in inner:check([col[i],col[tree[i,2]],col[tree[i,3]]],[1,-1,-1],0)
    assert idx==lp.num_row_ and rows==r['added_rows'];assert all(collo[j]==0 and colup[j]==1 for j in col[inner])
    if r['exact_or']:assert len(lp.integrality_)==lp.num_col_ and all(t==highspy.HighsVarType.kInteger for t in lp.integrality_)
    out=dict(status='PASS_EXACT_FINITE_GRAPH_MODEL_EXTENSION_ROWS',model_sha256=r['model_sha256'],source_graph_sha256=r['source_graph_sha256'],checked_added_rows=rows,source_charge_rows_verified_exact=False,source_geometry_verified_exact=False,whole_test_node_closed=False,cpu=time.process_time()-start);Path(a.report).with_name(Path(a.report).stem+'_python_verify.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))

if __name__=='__main__':main()
