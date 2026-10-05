"""Begrenzter Achtertaschen-Pilot: signierte Normalformen und frische Prüfer."""
import argparse,json,os,resource,subprocess,time
from fractions import Fraction as Q
from pathlib import Path
from axis_pair_normalform import sha
def main():
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('--tag',required=True);ap.add_argument('--budget',type=float,default=600);ap.add_argument('--body',help='Geprüften Endkasten durch exakte Enthaltenheit wiederverwenden');ap.add_argument('--body-cache',default='data/normalform_body_cache.json');ap.add_argument('--wide-angles',action='store_true');ap.add_argument('--quadrant-pair',action='store_true');ap.add_argument('--general-frames',action='store_true');a=ap.parse_args();start=time.process_time();usage=resource.getrusage(resource.RUSAGE_CHILDREN);steps=[]
    def run(argv,label,env=None):
        log=Path('logs',a.tag+'_'+label+'.log');p=subprocess.run(argv,stdout=log.open('w'),stderr=subprocess.STDOUT,env=env);steps.append(dict(label=label,command=argv,exit_code=p.returncode,log=str(log)));assert p.returncode==0,(label,p.returncode)
    py=os.environ['PY'];node='/opt/homebrew/bin/node';source=a.input;normalforms=[]
    try:
        if a.general_frames:
            tag=a.tag+'_wall_angles';cmd=[py,'tools/wall_angle_restriction.py',source,'--tag',tag]
            for i,e in [(0,'2/5'),(4,'17/100'),(5,'2/5'),(6,'2/5')]:cmd+=['--restrict',str(i),e]
            run(cmd,'wall_angles_produce');p='data/'+tag+'.json';run([node,'tools/verify_wall_angle_restriction.js',p],'wall_angles_js');normalforms.append(p);source='data/'+tag+'_inner_input.json'
        for tool,flag,idx,part in [('axis_pair_normalform.py','--neighbor',6,'pair'),('upper_left_corner_normalform.py','--corner',0,'ul'),('right_wall_axis_normalform.py','--square',4,'axis')]:
            tag=a.tag+'_'+part
            if part=='pair' and (a.quadrant_pair or a.general_frames):tool='axis_pair_quadrant_normalform.py'
            if part=='ul' and a.general_frames:tool='upper_left_corner_quadrant_normalform.py'
            cmd=[py,'tools/'+tool,source,flag,str(idx),'--tag',tag]
            if tool=='axis_pair_quadrant_normalform.py' and a.general_frames:cmd+=['--vertical-escape']
            elif tool not in ['axis_pair_quadrant_normalform.py','upper_left_corner_quadrant_normalform.py']:cmd+=['--wide-angles' if a.wide_angles or a.general_frames else '--signed-small-angles']
            if part=='pair':cmd+=['--corner','5']
            run(cmd,part+'_produce');p='data/'+tag+'.json';run([node,'tools/verify_'+tool.replace('.py','.js'),p],part+'_js');normalforms.append(p);source='data/'+tag+'_inner_input.json'
        reused=None
        if not a.body and Path(a.body_cache).exists():
            endpoint=json.loads(Path(source).read_text())
            for candidate in json.loads(Path(a.body_cache).read_text())['bodies']:
                b=json.loads(Path(candidate).read_text())
                if b.get('type') not in ['geometric_local_poly_farkas_v1','rotated_poly_cover_v1'] or not b.get('chart_closed') or b.get('open_leaves')!=0 or b.get('labels')!=endpoint['labels']:continue
                if b.get('orders') or b.get('wall_contacts') or b.get('class_pose_cover') or b.get('class_angle_caps'):continue
                if all(Q(bc)-Q(br)<=Q(c)-Q(r)<=Q(c)+Q(r)<=Q(bc)+Q(br) for c,r,bc,br in zip(endpoint['center'],endpoint['radii'],b['center'],b['radii'])):
                    reused=candidate;break
        if a.body or reused:body=a.body or reused
        else:
            env=dict(os.environ,CHART_SKIP_UNIVERSAL_PAIRS='1',CHART_FORCED_CONTEXT='1',CHART_CPU_BUDGET='50')
            run([py,'tools/poly_chart.py','0','--input',source,'--tag',a.tag+'_seed','--all-pairs','--context-cuts','--union-cuts','--bootstrap','0','--max_nodes','1'],'seed',env)
            seed='data/'+a.tag+'_seed.json';run([node,'tools/verify_poly_chart.js',seed],'seed_js')
            run([py,'tools/poly_refine.py',seed,'--tag',a.tag+'_refine','--budget',str(a.budget),'--max-nodes','40000','--max-depth','32','--contract-targets','8','--angle-contracts','4','--options-first'],'refine',dict(os.environ,CHART_YOUNG='1'))
            body='data/'+a.tag+'_refine.json'
        b=json.loads(Path(body).read_text())
        if b['chart_closed']:
            cmd=[py,'tools/normalform_poly_cover.py','--body',body,'--tag',a.tag+'_cover']
            for p in normalforms:cmd+=['--normalform',p]
            run(cmd,'cover_python');cover='data/'+a.tag+'_cover.json';run([node,'tools/verify_normalform_poly_cover.js',cover],'cover_js');status='VERIFIZIERT-EXAKT_CLOSED_FREE_POCKET'
        else:
            run([py,'tools/verify_poly_chart.py',body],'refine_python');run([node,'tools/verify_poly_chart.js',body],'refine_js')
            cover=None;status='VERIFIZIERT-EXAKT_PARTIAL_FREE_POCKET'
    except AssertionError as e:status='OFFEN_NORMALFORM_HYPOTHESIS_OR_TOOL_FAILURE';cover=None;body=None;error=str(e)
    usage2=resource.getrusage(resource.RUSAGE_CHILDREN);out=dict(status=status,input=a.input,input_sha256=sha(a.input),normalforms=normalforms,body=body,cover=cover,reused_body_candidate=locals().get('reused'),steps=steps,cpu=time.process_time()-start+usage2.ru_utime+usage2.ru_stime-usage.ru_utime-usage.ru_stime,whole_original_node_closed=False)
    if status.startswith('OFFEN'):out['error']=error
    Path('data',a.tag+'_run.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
