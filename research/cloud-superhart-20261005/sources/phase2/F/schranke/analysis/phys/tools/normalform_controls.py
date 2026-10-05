"""Gegenkontrollen für die zwei neuen notwendigen Normalformen."""
import copy,json,subprocess,time
from pathlib import Path
from axis_pair_normalform import verify as pair_verify,sha,T
from upper_left_corner_normalform import verify as ul_verify
def main():
    start=time.process_time();records=[]
    for name,source,verify,js in [('pair','data/focus_f11c3_low180_pocket8_axis_pair.json',pair_verify,'tools/verify_axis_pair_normalform.js'),('ul','data/focus_f11c3_low180_pocket8_pair_ul.json',ul_verify,'tools/verify_upper_left_corner_normalform.js')]:
        original=json.loads(Path(source).read_text())
        mutations=[]
        d=copy.deepcopy(original);d['proof']['inner_center'][0]='100';mutations.append(('endpoint',d))
        d=copy.deepcopy(original);d['proof']['pairs'][0][('corner' if name=='pair' else 'proof')]['gap']='10';mutations.append(('gap',d))
        d=copy.deepcopy(original);d['T']='5';mutations.append(('container',d))
        d=copy.deepcopy(original);d['input_sha256']='0'*64;mutations.append(('source_hash',d))
        d=copy.deepcopy(original);src=json.loads(Path(d['input']).read_text());idx=d.get('neighbor',d['corner']);src['center'][3*idx+2]='-1/200';src['radii'][3*idx+2]='0';p=Path('data',f'control_{name}_negative_angle_input.json');p.write_text(json.dumps(src,indent=2)+'\n');d['input']=str(p);d['input_sha256']=sha(p);d['center']=src['center'];d['radii']=src['radii'];mutations.append(('negative_angle_domain',d))
        d=copy.deepcopy(original)
        if name=='pair':d['constants_sha256']='0'*64
        else:d['corner']=6
        mutations.append(('hypothesis_binding',d))
        for label,d in mutations:
            p=Path('data',f'control_{name}_{label}.json');p.write_text(json.dumps(d,indent=2)+'\n')
            try:verify(p);py=False
            except (AssertionError,KeyError,ValueError):py=True
            q=subprocess.run(['/opt/homebrew/bin/node',js,str(p)],capture_output=True,text=True);assert py and q.returncode!=0,(name,label,py,q.returncode)
            records.append(dict(type=name,mutation=label,certificate=str(p),sha256=sha(p),python_rejected=True,js_rejected=True))
    out=dict(status='PASS_EXACT_NORMALFORM_NEGATIVE_CONTROLS',controls=records,cpu=time.process_time()-start)
    Path('data/normalform_negative_controls.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
