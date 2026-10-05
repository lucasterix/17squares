"""Positive/negative unabhängige Klassen-Pose-Überdeckungsreplays."""
import json,copy,subprocess,time
from pathlib import Path
from class_pose_cover import verify
def main():
    start=time.process_time();p=Path('data/charge_pose_grid_0_class_crop_cover.json');d=json.loads(p.read_text());v=verify(p);js=subprocess.run(['node','tools/verify_class_pose_cover.js',str(p)],capture_output=True,text=True);assert js.returncode==0,js.stderr;assert json.loads(js.stdout)['sha256']==v['sha256'];negative=[]
    for case in ['missing_image','wrong_outer_bound','wrong_count','wrong_class','wrong_angle_sign']:
        b=copy.deepcopy(d)
        if case=='missing_image':b['slots'][0]['intersections'].pop()
        if case=='wrong_outer_bound':b['slots'][12]['outer_bounds'][1][1]='4'
        if case=='wrong_count':b['classes'][0]['n']+=1
        if case=='wrong_class':b['slots'][12]['class']=0
        if case=='wrong_angle_sign':b['classes'][1]['signs']=[-1]
        q=Path('data/class_pose_control_'+case+'.json');q.write_text(json.dumps(b));reject=False
        try:verify(q)
        except AssertionError:reject=True
        js=subprocess.run(['node','tools/verify_class_pose_cover.js',str(q)],capture_output=True,text=True);assert reject and js.returncode!=0;negative.append(dict(case=case,python_rejected=True,js_rejected=True))
    out=dict(status='PASS_EXACT_CLASS_POSE_CONTROLS',positive=v,negative=negative,cpu=time.process_time()-start,whole_test_node_closed=False);Path('data/class_pose_controls.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
if __name__=='__main__':main()
