"""NUMERISCH: ganze Graph-/Zeilenverträglichkeit neuer Belegungsnachbarn.

Kein negativer Suchausgang ist ein Ausschluss des ganzen Knotens.
"""
import argparse,json,os,sys,time
from pathlib import Path
import numpy as np,highspy
from scipy.sparse import csc_array
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--tag',required=True)
    ap.add_argument('--model',default='state/charge_grid_0_global_clique_pilot_restart.mps')
    ap.add_argument('--guide',default='data/charge_grid_0_window_candidate0_guide.json')
    ap.add_argument('--domains',default='data/charge_grid_0_angle_ends_domains.json')
    ap.add_argument('--graph',default='state/charge_grid_0_angle_ends_graph.npz');a=ap.parse_args();start=time.process_time()
    d=json.load(open(a.domains));guide=json.load(open(a.guide));poses=d['pose_classes'];K=len(poses)
    lookup={tuple(p):i for i,p in enumerate(poses)};Q=[lookup[tuple(p)] for p in guide['selected_assignment']]
    G=np.load(a.graph)['graph'];h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('threads',1);h.readModel(a.model);lp=h.getLp()
    assert lp.num_col_==K and lp.col_names_==['p'+str(i) for i in range(K)]
    m=lp.a_matrix_;assert m.format_==highspy.MatrixFormat.kColwise
    A=csc_array((m.value_,m.index_,m.start_),shape=(lp.num_row_,K));lb=np.asarray(lp.row_lower_);ub=np.asarray(lp.row_upper_)
    colub=np.asarray(lp.col_upper_);colub[d.get('empty_indices',[])]=0
    root=np.asarray(A[:,Q].sum(axis=1)).ravel();records=[];counts=[]
    for label,old in enumerate(Q):
        rest=Q[:label]+Q[label+1:]
        if np.any(G[np.ix_(rest,rest)]):
            counts.append(dict(label=label,graph_compatible_candidates=0,all_model_rows_compatible=0,
                               reason='unchanged squares already contain a refined graph conflict'))
            continue
        compatible=~np.any(G[np.asarray(rest)],axis=0)
        candidates=np.flatnonzero(compatible&(colub>.5)&(np.asarray([p[0] for p in poses])==poses[old][0])&(np.arange(K)!=old))
        base=root-A[:,old].toarray().ravel();accepted=0
        for new in candidates:
            rv=base+A[:,int(new)].toarray().ravel()
            if np.all(rv>=lb-1e-7) and np.all(rv<=ub+1e-7):
                ids=list(Q);ids[label]=int(new)
                assert not np.any(G[np.ix_(ids,ids)])
                records.append(dict(changed_label=label,selected=ids,
                  selected_assignment=[poses[i] for i in ids],row_violation=float(max(np.max(lb-rv,initial=0),np.max(rv-ub,initial=0))),
                  all_graph_pair_conflicts=0,actual_packing=False));accepted+=1
        counts.append(dict(label=label,graph_compatible_candidates=len(candidates),all_model_rows_compatible=accepted))
    out=dict(type='new_model_pose_neighbours_v1',evidence='NUMERISCH',model=a.model,guide=a.guide,
      graph=a.graph,domains=a.domains,baseline_row_violation=float(max(np.max(lb-root,initial=0),np.max(root-ub,initial=0))),
      baseline_graph_conflicts=int(np.triu(G[np.ix_(Q,Q)],1).sum()),neighbours=records,
      per_label=counts,cpu=time.process_time()-start,whole_test_node_closed=False)
    Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2))
    print('RESULT '+json.dumps({k:v for k,v in out.items() if k!='neighbours'}),flush=True)

if __name__=='__main__':main()
