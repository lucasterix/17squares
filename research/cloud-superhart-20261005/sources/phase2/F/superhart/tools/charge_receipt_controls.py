"""Reject corrupted bound receipts; not a native class-minimum check."""
import copy,hashlib,json,os,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(os.environ['S'])/'tools'))
from charge_profile_subtree import verify
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    root=Path('data/charge_receipt_controls');root.mkdir(exist_ok=True)
    source=Path('state/tree_reuse_weight_160_receipts_bound.json');base=json.loads(source.read_text());records=[]
    def trial(name,d,expected):
        p=root/(name+'.json');p.write_text(json.dumps(d,indent=2)+'\n')
        try:verify(p);py=True
        except (AssertionError,KeyError,ValueError):py=False
        with Path('logs','charge_control_'+name+'_js.log').open('w') as f:
            r=subprocess.run(['/opt/homebrew/bin/node','tools/verify_charge_profile_subtree.js',str(p)],stdout=f,stderr=subprocess.STDOUT)
        js=r.returncode==0;assert py==js==expected,(name,py,js,expected)
        records.append(dict(name=name,expected_acceptance=expected,python_accepted=py,js_accepted=js,
                            certificate=str(p),sha256=sha(p)))
    trial('valid_bound_leaf',base,True)
    for key in ['python_report','js_report','js_input']:
        d=copy.deepcopy(base);b=d['nodes']['r']['certificate'];q=root/(key+'_altered.json');q.write_bytes(Path(b[key]).read_bytes()+b'\n');b[key]=str(q)
        trial(key+'_changed_bytes',d,False)
        d=copy.deepcopy(base);d['nodes']['r']['certificate'][key+'_sha256']='0'*64
        trial(key+'_wrong_sha',d,False)
    d=copy.deepcopy(base);d['nodes']['r']['classes'][0]['n']+=1;trial('wrong_original_class',d,False)
    d=copy.deepcopy(base);d['nodes']['r']['certificate']['sha256']='0'*64;trial('wrong_certificate_sha',d,False)
    d=copy.deepcopy(base);d['whole_original_node_closed']=False;trial('false_leaf_completion',d,False)
    out=dict(status='PASS_CHARGE_RECEIPT_BINDING_CONTROLS',records=records,
             positive_controls=1,rejected_mutations=9,native_minima_recomputed=False,
             scope='Bindung bereits ausgeführter nativer Prüfungen; ersetzt diese nicht')
    Path('data/charge_receipt_controls.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='records'}))
if __name__=='__main__':main()
