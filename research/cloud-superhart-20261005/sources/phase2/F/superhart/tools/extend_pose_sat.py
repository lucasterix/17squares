"""Ergänzt rational zertifizierte Paarkanten in eine vorhandene CNF."""
import argparse,json,time
from pathlib import Path
import numpy as np
from conditional_core_capacity import sha

def main():
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('pairs');p.add_argument('--tag',required=True);p.add_argument('--numerical-extension',action='store_true');a=p.parse_args();start=time.process_time();r=json.load(open(a.source));cert=json.load(open(a.pairs));assert r['source_domains_sha256']==cert['domains_sha256'] and r['source_graph_sha256']==cert['source_graph_sha256'];assert sha(r['cnf'])==r['cnf_sha256'];assert sha(cert['graph'])==cert['graph_sha256'];old=np.load(r['source_graph'])['graph'];new=np.load(cert['graph'])['graph'];expected=old.copy();seen=set()
    if a.numerical_extension:
        assert cert['type'] in ['tensor_bernstein_pose_pair_conflicts_numerical_v1','unit_wall_tensor_pair_conflicts_numerical_v1','chiral_contact_tensor_pair_conflicts_numerical_v1'] and sha(cert['witnesses'])==cert['witnesses_sha256'];arr=np.load(cert['witnesses'])['pairs'];assert np.all(arr[:,0]<arr[:,1]) and not np.any(old[arr[:,0],arr[:,1]]);expected[arr[:,0],arr[:,1]]=1;expected[arr[:,1],arr[:,0]]=1;assert int((expected!=old).sum())//2==len(arr);active=np.ones(len(old),bool);active[r['inactive_indices']]=False;edges=arr[active[arr[:,0]]&active[arr[:,1]]]
    else:
        assert cert['type']=='tensor_bernstein_pose_pair_conflicts_v1'
        for v in cert['pairs']:
            i,j=v['pair'];assert i<j and (i,j) not in seen and not old[i,j];seen.add((i,j));expected[i,j]=expected[j,i]=1
        inactive=set(r['inactive_indices']);edges=[(i,j) for i,j in sorted(seen) if i not in inactive and j not in inactive]
    assert np.array_equal(new,expected);target=Path('state',a.tag+'.cnf')
    with open(r['cnf'],'rb') as source,target.open('wb') as out:
        header=source.readline().decode().split();assert header==['p','cnf',str(r['variables']),str(r['clauses'])];out.write(('p cnf '+str(r['variables'])+' '+str(r['clauses']+len(edges))+'\n').encode())
        while chunk:=source.read(8*1024*1024):out.write(chunk)
        for i,j in edges:out.write(('-'+str(i+1)+' -'+str(j+1)+' 0\n').encode())
    result=dict(r,source_cnf_report=a.source,source_cnf_report_sha256=sha(a.source),pair_extension_certificate=a.pairs,pair_extension_certificate_sha256=sha(a.pairs),extension_pairs_verified_exact=not a.numerical_extension,source_graph=cert['graph'],source_graph_sha256=cert['graph_sha256'],cnf=str(target),cnf_sha256=sha(target),cnf_bytes=target.stat().st_size,clauses=r['clauses']+len(edges),new_active_pair_edges=len(edges),extension_cpu=time.process_time()-start);Path('data',a.tag+'.json').write_text(json.dumps(result,indent=2));print('RESULT '+json.dumps({k:result[k] for k in ['cnf','cnf_sha256','clauses','new_active_pair_edges','extension_cpu']}),flush=True)

if __name__=='__main__':main()
