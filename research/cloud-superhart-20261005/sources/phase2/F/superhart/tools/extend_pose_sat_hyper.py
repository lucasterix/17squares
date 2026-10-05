"""Dreierverbote als notwendige Klauseln; exakte/numerische Quelle getrennt."""
import argparse,json,time
from pathlib import Path
import numpy as np
from conditional_core_capacity import sha

def main():
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('triples');p.add_argument('--tag',required=True);p.add_argument('--numerical-extension',action='store_true');a=p.parse_args();start=time.process_time();r=json.load(open(a.source));t=json.load(open(a.triples))
    assert r['source_domains_sha256']==t['domains_sha256'] and sha(r['cnf'])==r['cnf_sha256'] and not t['whole_test_node_closed']
    if a.numerical_extension:assert t['type'] in ['wall_triangle_pose_conflicts_numerical_v1','corner_triangle_pose_conflicts_numerical_v1']
    else:
        assert t['type']=='wall_triangle_pose_conflicts_exact_v1'
        for suffix in ['_python_verify.json','_js_verify.json']:
            audit=json.load(open(a.triples.replace('.json',suffix)));assert audit['status']=='PASS_EXACT_WALL_TRIANGLE_CONFLICTS' and audit['certificate_sha256']==sha(a.triples)
    inactive=set(r['inactive_indices']);seen=set();triples=[]
    if 'triple_array_file' in t:
        assert a.numerical_extension and sha(t['triple_array_file'])==t['triple_array_sha256']
        records=np.load(t['triple_array_file'])['poses'];assert records.shape==(t['new_conflicts'],3)
    else:records=[record['poses'] for record in t['triples']]
    for poses in records:
        key=tuple(sorted(map(int,poses)));assert len(key)==len(set(key))==3 and all(0<=i<r['pose_variables'] for i in key)
        if key not in seen and not inactive.intersection(key):triples.append(key)
        seen.add(key)
    target=Path('state',a.tag+'.cnf')
    with open(r['cnf'],'rb') as source,target.open('wb') as out:
        header=source.readline().decode().split();assert header==['p','cnf',str(r['variables']),str(r['clauses'])]
        out.write(('p cnf '+str(r['variables'])+' '+str(r['clauses']+len(triples))+'\n').encode())
        while chunk:=source.read(8*1024*1024):out.write(chunk)
        for tri in triples:out.write((' '.join('-'+str(i+1) for i in tri)+' 0\n').encode())
    result=dict(r,source_cnf_report=a.source,source_cnf_report_sha256=sha(a.source),triangle_extension_certificate=a.triples,triangle_extension_certificate_sha256=sha(a.triples),extension_triples_verified_exact=not a.numerical_extension,cnf=str(target),cnf_sha256=sha(target),cnf_bytes=target.stat().st_size,clauses=r['clauses']+len(triples),new_active_triangle_conflicts=len(triples),triangle_extension_cpu=time.process_time()-start)
    Path('data',a.tag+'.json').write_text(json.dumps(result,indent=2));print('RESULT '+json.dumps({k:result[k] for k in ['cnf','cnf_sha256','clauses','new_active_triangle_conflicts','triangle_extension_cpu']}),flush=True)

if __name__=='__main__':main()
