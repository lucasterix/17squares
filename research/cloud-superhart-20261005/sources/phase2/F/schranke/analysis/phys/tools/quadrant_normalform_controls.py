"""Gültige Unterpackungen und verworfene Voraussetzungen der Quadrantenform."""
import json,hashlib,subprocess,os,sys,copy
from pathlib import Path
from fractions import Fraction as Q
from axis_pair_quadrant_normalform import construct,verify,T,sha,TYPE
from free_pack_witness import verify as witness_verify
NODE='/opt/homebrew/bin/node'
def write(path,d):Path(path).write_text(json.dumps(d,indent=2)+'\n')
def js(tool,path,expect=True):
    p=subprocess.run([NODE,'tools/'+tool,path],capture_output=True,text=True)
    assert (p.returncode==0)==expect,(tool,path,p.stderr)
    return json.loads(p.stdout) if expect else dict(rejected=True,exit_code=p.returncode)
def witness(inp,tag,poses):
    p='data/'+tag+'_witness.json';write(p,dict(type='free_rational_subpacking_witness_v1',T=str(T),input=inp,input_sha256=sha(inp),poses=[[str(v) for v in row] for row in poses],scope='Positive Unterpackungskontrolle, kein 17-Quadrate-Gegenbeispiel'))
    return dict(path=p,python=witness_verify(p),js=js('verify_free_pack_witness.js',p))
def main():
    positives=[];negative=[];refs=[]
    for sign in [1,-1]:
        a=sign*Q(1,10);co=(1-a*a)/(1+a*a);si=2*a/(1+a*a);h=(co+abs(si))/2
        C=[h,h,a];A=[h+1/co,h,a];B=[A[0]+(Q(26,25) if sign>0 else 1),h+(1 if sign>0 else Q(26,25)),-sign*Q(1,5)];poses=[C,A,B];tag='control_axis_pair_quadrant_'+('positive' if sign>0 else 'negative');inp='data/'+tag+'_input.json';r=Q(1,10000)
        d=dict(type='geometric_local_poly_input_v1',labels=[0,1,2],center=[str(v) for row in poses for v in row],radii=[str(r)]*9);write(inp,d);proof=construct(d,1,0);assert proof['pairs'][0]['wall_neighbor']['kind']=='quadrant_support_dominance';assert len(proof['pairs'][0]['wall_neighbor']['directions'])>=2
        p='data/'+tag+'.json';cert=dict(type=TYPE,T=str(T),input=inp,input_sha256=sha(inp),constants='data/axis_pair_quadrant_dominance_constants.json',constants_sha256=sha('data/axis_pair_quadrant_dominance_constants.json'),labels=d['labels'],center=d['center'],radii=d['radii'],neighbor=1,corner=0,proof=proof);write(p,cert)
        inner='data/'+tag+'_inner_input.json';write(inner,dict(type='geometric_local_poly_input_v1',labels=[0,1,2],center=proof['inner_center'],radii=proof['inner_radii']));new=[[Q(1,2),Q(1,2),Q(0)],[Q(3,2),Q(1,2),Q(0)],B]
        positives.append(dict(certificate=p,python=verify(p),js=js('verify_axis_pair_quadrant_normalform.js',p),before=witness(inp,tag+'_before',poses),after=witness(inner,tag+'_after',new)));refs.append(cert)
    for name in ['proof','constant_sha','input_sha','index','corner_y','neighbor_y','angle','missing_labels']:
        cert=copy.deepcopy(refs[0]);src=json.loads(Path(cert['input']).read_text())
        if name=='proof':cert['proof']['pairs'][0]['wall_neighbor']['directions']=[]
        elif name=='constant_sha':cert['constants_sha256']='0'*64
        elif name=='input_sha':cert['input_sha256']='0'*64
        elif name=='index':cert['neighbor']=0
        else:
            if name=='corner_y':src['center'][1]='81/100'
            if name=='neighbor_y':src['center'][4]='81/100'
            if name=='angle':src['center'][2]='18/100'
            if name=='missing_labels':src['labels']=[0,2,3]
            inp='data/control_axis_pair_quadrant_bad_'+name+'_input.json';write(inp,src);cert.update(input=inp,input_sha256=sha(inp),labels=src['labels'],center=src['center'],radii=src['radii'])
        p='data/control_axis_pair_quadrant_bad_'+name+'.json';write(p,cert)
        try:verify(p)
        except AssertionError:pass
        else:raise AssertionError(('Python accepted mutation',name))
        negative.append(dict(name=name,path=p,python_rejected=True,js=js('verify_axis_pair_quadrant_normalform.js',p,False)))
    out=dict(status='PASS_EXACT_QUADRANT_NORMALFORM_CONTROLS',positive_controls=positives,negative_controls=negative,whole_root_closed=False);write('data/quadrant_normalform_controls.json',out);print(json.dumps(dict(status=out['status'],positive=len(positives),before_after_witnesses=4,mutations_rejected=len(negative))))
if __name__=='__main__':main()
