"""Adversarial metadata-only controls. NO geometric leaf or bin is executed.
The empty checkpoint is deliberately synthetic, not a claimed historical state.
"""
from pathlib import Path
from fractions import Fraction as F
import ast, hashlib, json, os, resource, subprocess, tempfile, time
resource.setrlimit(resource.RLIMIT_CPU, (5, 6))
root = Path(__file__).resolve().parent
for row in json.loads((root/'PROVENANCE.json').read_text())['sources']:
    data = (root/row['copy']).read_bytes()
    assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']

def load_function(file,name,scope):
    tree=ast.parse((root/'inputs'/file).read_text())
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
    exec(compile(ast.Module(body=[node],type_ignores=[]),file,'exec'),scope)
    return scope[name]

def forbidden(*args,**kwargs):
    raise AssertionError('Geometric execution is outside this audit step')

scope={'Fr':F,'os':os,'hashlib':hashlib,'time':time,'json':json,
       'float_leaf':forbidden,'exact_leaf':forbidden,'math':None}
ckpt_fn=load_function('xa_cert.py','certify_chunk_ckpt',scope)
geo_ok=load_function('xa_profile.py','_geo_ok',{'Fr':F})
rows=[]
with tempfile.TemporaryDirectory(prefix='rdzb-contract-') as tmp:
    for i,geo in enumerate([(F(0),F(1,10),F(0),F(0),F(1,10)),
                            (F(1,10),F(1,5),F(4),F(4),F(1,3))]):
        p=Path(tmp)/'synthetic.ckpt'
        # This state has NO input, code, weight, root or threshold identity.
        p.write_text(json.dumps({'stack':[],'leaves':1,'nodes':1,'worst':'1',
                                'fails':[],'hash':'not-a-geometric-certificate'}))
        res=ckpt_fn(object(),F(9,10),*geo,str(p),1)
        assert res['status']=='PASS' and not p.exists()
        for key,val in zip(('u1','u2','zx','zy','r'),geo): res[key]=str(val)
        del res['hash']
        assert geo_ok(res,geo,F(9,10))
        rows.append({'target_geometry':list(map(str,geo)),'checkpoint_status':res['status'],
                     'consumer_geo_ok_without_hash':True,'geometric_calls':0})
# The old shell's exact pipeline idiom masks the left command's failure.
control=subprocess.run(['/bin/sh','-c',"false | grep -v ': OK$' ; echo 'certificate files checked against certs/SHA256SUMS'"],capture_output=True,text=True)
assert control.returncode==0 and 'certificate files checked' in control.stdout
out={'status':'PASS','scope':'Synthetic metadata trust-boundary tests, NOT evidence of historical misuse or false bin bounds.',
     'checkpoint_controls':rows,'shell_pipeline_failure_exit_code':control.returncode,
     'source_files_bound':12,'geometry_replay':False,'archives_read':0}
print(json.dumps(out,indent=2))
