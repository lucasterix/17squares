#!/usr/bin/env python3
"""Check handoff portability and complete tree structure; no charge-minimum claim."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import pickle
import shutil
import subprocess
import sys
from fractions import Fraction

PACKAGE=Path(__file__).resolve().parents[1]
def sha(path):
    with open(path,'rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def signature(classes):
    return sorted((c['n'],tuple(str(Fraction(v)) for v in c['box']),c['k0'],c['k1'],tuple(c.get('signs',[1]))) for c in classes if c['n'])

def audit(work):
    runtime=work/'runtime';ff=runtime/'phase2/F'
    manifest=json.loads((PACKAGE/'SNAPSHOT_MANIFEST.json').read_text())
    relocation=json.loads((work/'PREPARE_REPORT.json').read_text())
    assert relocation['snapshot_manifest_sha256']==sha(PACKAGE/'SNAPSHOT_MANIFEST.json')
    relocated={r['path']:r['runtime_sha256'] for r in relocation['filename_relocations']}
    for row in manifest['files']:
        assert sha(runtime/row['path'])==relocated.get(row['path'],row['sha256']),row['path']
    assert shutil.which('node'),'Node.js is required for independent JS checks'
    import numpy, scipy, numba, highspy, llvmlite
    high=highspy.Highs();high.setOptionValue('threads',1);high.setOptionValue('output_flag',False)
    high.addVar(1.0,2.0);high.changeColCost(0,1.0);high.run()
    assert high.getObjectiveValue()==1.0 and high.getOptionValue('threads')[1]==1
    sys.path[:0]=[str(ff/'schranke/tools'),str(ff/'schranke/code')]
    import tree_certify as tree_checker
    import tbnb_certify as replay_kernel
    trees=[]
    for item in manifest['targets']:
        path=runtime/item['path'];assert sha(path)==item['sha256']
        tree=json.loads(path.read_text());fam=item['family'];rid=item['root']
        original=json.loads((ff/'schranke/data'/('tbnb_'+fam)/'root.json').read_text())
        assert signature(tree['nodes'][rid]['classes'])==signature(original['cases'][int(rid.split('.')[1])])
        nodes,results=tree_checker.prod_lines(fam,tree)
        nodes['r']=dict(id='r',parent=None,depth=0,classes=None)
        for j,classes in enumerate(original['cases']):
            nodes.setdefault('r.'+str(j),dict(id='r.'+str(j),parent='r',depth=1,classes=classes))
        results['r']=dict(id='r',status='cases',n=len(original['cases']),rule=original.get('case_rule'))
        leaves,opened=replay_kernel.replay(original,nodes,results,partial=True)
        current=[p for p in opened if p==rid or p.startswith(rid+'.')]
        checked=set();mismatches=[]
        for nid,node in tree['nodes'].items():
            for key in ['src_state','final_state']:
                value=node.get(key)
                if not value:continue
                with open(value,'rb') as stream:state=pickle.load(stream)
                assert isinstance(state,dict) and sum(c['n'] for c in state['classes'])==17,value
                checked.add(value)
                if key=='final_state' and signature(state['classes'])!=signature(node['classes']):mismatches.append(nid)
        assert not mismatches,('LP/tree class mismatch',mismatches)
        assert len(checked)==item['referenced_lp_states']
        available=missing=0;missing_nodes=[]
        folder=ff/'schranke'/Path(item['path']).parts[-3]
        for nid,node in tree['nodes'].items():
            if node['status']!='excluded':continue
            stem=f'{fam}_{nid}_{node["final_tag"]}'
            if (folder/'certs'/(stem+'_cert.json')).is_file() and (folder/'certs'/(stem+'_cert_js.json')).is_file():available+=1
            else:missing+=1;missing_nodes.append(nid)
        trees.append(dict(family=fam,root=rid,snapshot_sha256=item['sha256'],nodes=len(tree['nodes']),statuses=dict(Counter(n['status'] for n in tree['nodes'].values())),structural_open=len(current),lp_states_loaded=len(checked),final_lp_class_bindings='PASS',excluded_with_certificate_inputs=available,excluded_missing_certificate_inputs=missing,missing_certificate_nodes=missing_nodes,whole_root_closed=False,charge_minima_replayed=False))
    # Both readers must resolve a historic absolute filename to the identical bytes.
    row=manifest['targets'][0];old='/Users/lucas/Documents/ChatGPT/maths/17squares-solo/'+row['path']
    assert sha(old)==row['sha256']
    code='const fs=require("fs"),c=require("crypto");process.stdout.write(c.createHash("sha256").update(fs.readFileSync(process.argv[1])).digest("hex"));'
    actual=subprocess.check_output(['node','-e',code,old],text=True)
    assert actual==row['sha256']
    report=dict(status='PASS_CLOUD_HANDOFF_INTEGRITY_AND_STRUCTURE',file_count=len(manifest['files']),snapshot_manifest_sha256=sha(PACKAGE/'SNAPSHOT_MANIFEST.json'),python=sys.version,node=subprocess.check_output(['node','--version'],text=True).strip(),dependencies=dict(numpy=numpy.__version__,scipy=scipy.__version__,numba=numba.__version__,llvmlite=llvmlite.__version__,highspy=high.version()),historical_path_reads_python_and_js='PASS_BYTE_IDENTICAL',highs_one_thread_probe='PASS',targets=trees,mathematical_root_closure_claim=False)
    (work/'HANDOFF_AUDIT.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--work-dir',type=Path,default=PACKAGE/'work');args=parser.parse_args()
    if not os.environ.get('CLOUD_PATH_MAP'):raise SystemExit('Source the generated work/env.sh first.')
    audit(args.work_dir.resolve())
