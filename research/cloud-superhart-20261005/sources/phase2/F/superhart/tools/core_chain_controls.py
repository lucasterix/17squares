"""Check that composition never discards an unproved part of the product."""
import copy,hashlib,json,os,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(os.environ['S'])/'tools'))
from core_constraint_chain_cover import verify
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    folder=Path('data/core_chain_controls');folder.mkdir(exist_ok=True)
    base=json.loads(Path('data/core_chain_control_valid.json').read_text());records=[]
    def check(name,d,want):
        p=folder/(name+'.json');p.write_text(json.dumps(d,indent=2)+'\n')
        try:verify(p);py=True
        except (AssertionError,KeyError,ValueError,IndexError):py=False
        with Path('logs','core_chain_control_'+name+'_js.log').open('w') as f:
            r=subprocess.run(['/opt/homebrew/bin/node','tools/verify_core_constraint_chain_cover.js',str(p)],stdout=f,stderr=subprocess.STDOUT)
        js=r.returncode==0;assert py==js==want,(name,py,js,want)
        records.append(dict(name=name,expected_acceptance=want,python_accepted=py,js_accepted=js,
                            certificate=str(p),sha256=sha(p)))
    check('valid_transition',base,True)
    d=copy.deepcopy(base);d['restrictions']=[];check('missing_chain',d,False)
    d=copy.deepcopy(base);d['restrictions']*=2;check('repeated_wrong_parent',d,False)
    d=copy.deepcopy(base);d['restrictions'][0]['sha256']='0'*64;check('wrong_restriction_sha',d,False)
    d=copy.deepcopy(base);p='data/c4_corner_mid_high_angle_seed.json';d['polynomial_certificate']=p;d['polynomial_certificate_sha256']=sha(p);check('partial_end_chart',d,False)
    d=copy.deepcopy(base);p=folder/'smaller_end_chart.json';a=json.loads(Path(d['polynomial_certificate']).read_text());a['radii'][3]='7/80';p.write_text(json.dumps(a,indent=2)+'\n');d['polynomial_certificate']=str(p);d['polynomial_certificate_sha256']=sha(p);check('incomplete_residual_containment',d,False)
    d=copy.deepcopy(base);p=folder/'angle_gap.json';a=json.loads(Path(d['restrictions'][0]['file']).read_text());a['cells'].pop();p.write_text(json.dumps(a,indent=2)+'\n');d['restrictions'][0]=dict(file=str(p),sha256=sha(p));check('missing_angle_cell',d,False)
    out=dict(status='PASS_CORE_CHAIN_SOUNDNESS_CONTROLS',positive_controls=1,rejected_mutations=6,records=records,whole_roots_closed=False)
    Path('data/core_chain_controls.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='records'}))
if __name__=='__main__':main()
