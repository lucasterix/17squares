"""Unabhängige positive und negative Kontrollen der erweiterten Rahmenformen."""
import json,copy,subprocess
from pathlib import Path
from fractions import Fraction as Q
from axis_pair_normalform import T,sha
from axis_pair_quadrant_normalform import construct as pair,verify as pair_verify
from upper_left_corner_quadrant_normalform import construct as corner,verify as corner_verify
from wall_angle_restriction import construct as wall,verify as wall_verify
from right_wall_axis_normalform import construct as right,verify as right_verify
from free_pack_witness import verify as witness_verify
NODE='/opt/homebrew/bin/node'
def write(p,d):Path(p).write_text(json.dumps(d,indent=2)+'\n')
def js(tool,p,expect=True):
 r=subprocess.run([NODE,'tools/'+tool,p],capture_output=True,text=True);assert (r.returncode==0)==expect,(p,r.stderr);return json.loads(r.stdout) if expect else dict(rejected=True)
def witness(inp,tag,poses):
 p='data/'+tag+'_witness.json';write(p,dict(type='free_rational_subpacking_witness_v1',T=str(T),input=inp,input_sha256=sha(inp),poses=[[str(x) for x in row] for row in poses],scope='Nur positive Unterpackungskontrolle'));return dict(path=p,python=witness_verify(p),js=js('verify_free_pack_witness.js',p))
def certify(tag,d,typ,params,construct,verify,checker,poses):
 inp='data/'+tag+'_input.json';write(inp,d);proof=construct(d);p='data/'+tag+'.json';cert=dict(type=typ,T=str(T),input=inp,input_sha256=sha(inp),labels=d['labels'],center=d['center'],radii=d['radii'],**params,proof=proof);write(p,cert);inner='data/'+tag+'_inner_input.json';write(inner,dict(type='geometric_local_poly_input_v1',labels=d['labels'],center=proof['inner_center'],radii=proof['inner_radii']));out=dict(path=p,python=verify(p),js=js(checker,p),before=witness(inp,tag+'_before',poses));return out,cert,inner

def main():
 records=[];sources=[]
 a=Q(1,10);ca=(1-a*a)/(1+a*a);ha=(ca+2*a/(1+a*a))/2;C=[ha,ha,a];A=[ha+1/ca,ha,a];B=[A[0]+Q(19,20),ha+Q(19,20),-Q(1,5)];poses=[C,A,B];d=dict(type='geometric_local_poly_input_v1',labels=[0,1,2],center=[str(v) for row in poses for v in row],radii=['1/10000']*9)
 for i in [0,1]:d['center'][3*i+2]='0';d['radii'][3*i+2]='31/100'
 pp='data/large_axis_pair_quadrant_dominance_constants.json';r,cert,inner=certify('control_general_pair',d,'axis_pair_quadrant_normalform_v2',dict(neighbor=1,corner=0,constants=pp,constants_sha256=sha(pp)),lambda d:pair(d,1,0,True),pair_verify,'verify_axis_pair_quadrant_normalform.js',poses);r['after']=witness(inner,'control_general_pair_after',[[Q(1,2),Q(1,2),Q(0)],[Q(3,2),Q(1,2),Q(0)],B]);r['conditional_options']=sum('off_cone_exclusion' in row for row in cert['proof']['pairs'][0]['wall_neighbor']['directions']);assert r['conditional_options']>=1;records.append(r);sources.append((cert,pair_verify,'verify_axis_pair_quadrant_normalform.js'))
 for sign in [1,-1]:
  a=sign*Q(3,10);co=(1-a*a)/(1+a*a);si=2*a/(1+a*a);h=(co+abs(si))/2;poses=[[h,T-h,a],[h+Q(19,20),T-h-Q(19,20),-sign*Q(1,5)]];tag='control_general_corner_'+('positive' if sign>0 else 'negative');d=dict(type='geometric_local_poly_input_v1',labels=[0,1],center=[str(v) for row in poses for v in row],radii=['1/10000']*6);d['center'][2]='0';d['radii'][2]='31/100';r,cert,inner=certify(tag,d,'upper_left_corner_quadrant_normalform_v1',dict(corner=0),lambda d:corner(d,0),corner_verify,'verify_upper_left_corner_quadrant_normalform.js',poses);r['after']=witness(inner,tag+'_after',[[Q(1,2),T-Q(1,2),Q(0)],poses[1]]);records.append(r);sources.append((cert,corner_verify,'verify_upper_left_corner_quadrant_normalform.js'))
 d=dict(type='geometric_local_poly_input_v1',labels=[0],center=['11/20','11/20','0'],radii=['1/20','1/20','1/2']);r,cert,inner=certify('control_general_wall_restriction',d,'wall_angle_restriction_v1',dict(restrictions=[[0,'17/100']]),lambda d:wall(d,[[0,'17/100']]),wall_verify,'verify_wall_angle_restriction.js',[[Q(11,20),Q(11,20),Q(0)]]);r['after']=witness(inner,'control_general_wall_restriction_after',[[Q(11,20),Q(11,20),Q(0)]]);records.append(r);sources.append((cert,wall_verify,'verify_wall_angle_restriction.js'))
 a=-Q(1,10);co=(1-a*a)/(1+a*a);si=2*a/(1+a*a);h=(co+abs(si))/2;poses=[[T-h,Q(5,2),a],[Q(14,5),Q(11,5),-Q(2,5)]];d=dict(type='geometric_local_poly_input_v1',labels=[0,1],center=[str(v) for row in poses for v in row],radii=['0']*6);r,cert,inner=certify('control_general_right_wall',d,'right_wall_axis_normalform_v3',dict(square=0),lambda d:right(d,0,True,True),right_verify,'verify_right_wall_axis_normalform.js',poses);r['after']=witness(inner,'control_general_right_wall_after',[[T-Q(1,2),Q(5,2),Q(0)],poses[1]]);records.append(r);sources.append((cert,right_verify,'verify_right_wall_axis_normalform.js'))
 negatives=[]
 for k,(cert,verify,checker)in enumerate(sources):
  for name in ['proof','input_sha']:
   c=copy.deepcopy(cert)
   if name=='input_sha':c['input_sha256']='0'*64
   else:c['proof']['inner_center'][0]='0'
   p=f'data/control_general_bad_{k}_{name}.json';write(p,c)
   try:verify(p)
   except AssertionError:pass
   else:raise AssertionError(('mutation accepted',p))
   negatives.append(dict(path=p,python_rejected=True,js=js(checker,p,False)))
 out=dict(status='PASS_EXACT_GENERAL_FRAME_CONTROLS',positive=records,negative=negatives,whole_root_closed=False);write('data/general_frame_controls.json',out);print(json.dumps(dict(status=out['status'],positive=len(records),before_after_witnesses=2*len(records),negative=len(negatives))))
if __name__=='__main__':main()
