"""Unabhängige beschädigte Kontrollen der exakten Gruppenkomposition."""
import os,json,copy,sys,time,subprocess
from pathlib import Path
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
from verify_pose_group import verify

def main():
    start=time.process_time();base=json.load(open('data/charge_grid_0_baseline_group.json'));tests=[]
    for name in ['cut_upper','diameter','duplicate_selector','outside_tile','empty_slot','wrong_class']:
        d=copy.deepcopy(base)
        if name=='cut_upper':d['cut_upper']=17
        elif name=='diameter':d['slots'][0]['centre_diameter_squared']='0'
        elif name=='duplicate_selector':d['slots'][0]['pose_options'].append(copy.deepcopy(d['slots'][0]['pose_options'][0]))
        elif name=='outside_tile':d['slots'][0]['pose_options'][0][2]=0
        elif name=='empty_slot':d['slots'][0]['pose_options']=[]
        elif name=='wrong_class':d['slots'][0]['class']=(d['slots'][0]['class']+1)%len(d['classes'])
        path=Path('data',f'pose_group_bad_{name}.json');path.write_text(json.dumps(d,indent=2));tests.append((name,path))
    # Die echte, korrekt zusammengesetzte offene Gruppe muss ebenso scheitern.
    path=Path('data/charge_grid_0_group_label1_open_group_control.json')
    subprocess.run([sys.executable,'tools/package_pose_group.py','data/charge_grid_0_group_label1_initial.json','data/charge_grid_0_group_label1_cover.json','data/charge_grid_0_group_label1_guide.json','--tag',path.stem],check=True,cwd=S,capture_output=True,text=True)
    tests.append(('open_geometric_proof',path));records=[]
    for name,path in tests:
        try:verify(path);py=False;reason='ACCEPTED'
        except Exception as e:py=True;reason=str(e)
        js=subprocess.run(['node','tools/verify_pose_group.js',str(path)],cwd=S,capture_output=True,text=True)
        rejected=js.returncode!=0
        records.append(dict(control=name,python_rejected=py,js_rejected=rejected,python_reason=reason,js_error=js.stderr[-500:]))
        assert py and rejected,records[-1]
        print(json.dumps(records[-1]),flush=True)
    out=dict(status='PASS_POSE_GROUP_NEGATIVE_CONTROLS',controls=records,cpu=time.process_time()-start,whole_test_node_closed=False)
    Path('data/pose_group_controls.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
if __name__=='__main__':main()
