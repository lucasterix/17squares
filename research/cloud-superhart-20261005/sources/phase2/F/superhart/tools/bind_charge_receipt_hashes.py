"""Bind native reports without changing previously checked tree snapshots."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(os.environ['S'])/'tools'))
from charge_profile_subtree import verify
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def bind(p):
    src=Path(p);d=json.loads(src.read_text());b=d['nodes']['r']['certificate']
    for k in ['python_report','js_report','js_input']:b[k+'_sha256']=sha(b[k])
    dest=src.with_name(src.stem+'_receipts_bound.json');dest.write_text(json.dumps(d,indent=2)+'\n')
    r=verify(dest)
    with Path('logs',dest.stem+'_js.log').open('w') as f:
        q=subprocess.run(['/opt/homebrew/bin/node','tools/verify_charge_profile_subtree.js',str(dest)],stdout=f,stderr=subprocess.STDOUT)
    assert q.returncode==0
    return dict(tree=str(dest),tree_sha256=sha(dest),original_tree=str(src),original_tree_sha256=sha(src),original_node_id=d['original_node_id'],family=d['fam'],native_minima_recomputed=False)
def main():
    imported=json.loads(Path('data/imported_charge_subtrees.json').read_text());records=[]
    for r in imported['records']:records.append(dict(r,**bind(r['tree'])))
    out=dict(imported,records=records,type='historical_charge_subtrees_report_hash_bound_v1')
    Path('data/imported_charge_subtrees_bound.json').write_text(json.dumps(out,indent=2)+'\n')
    own=[]
    for i in [160,310,527,528]:
        p=Path('state',f'tree_reuse_weight_{i}.json')
        if p.exists():own.append(dict(census_index=i,**bind(p)))
    Path('data/own_charge_subtrees_bound.json').write_text(json.dumps(dict(records=own),indent=2)+'\n')
    print(json.dumps(dict(status='PASS_NATIVE_REPORT_HASH_BINDINGS',historical=len(records),own=len(own),native_minima_recomputed=False)))
if __name__=='__main__':main()
