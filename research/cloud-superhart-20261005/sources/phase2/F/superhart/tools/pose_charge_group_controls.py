"""Frühe unabhängige Kontrollen der räumlichen Ladungsgruppen-Komposition."""
import os,sys,json,copy,subprocess,hashlib,time
from pathlib import Path
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
from verify_pose_charge_group import verify
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    start=time.process_time();base=json.load(open('data/charge_grid_0_group_label1_charge_exact.json'));wc=json.load(open(base['weight_certificate']));rows=[]
    for case in ['wrong_cut','wrong_diameter','duplicate_selector','missing_alternative_piece','narrowed_piece','wrong_angle_chain','nonzero_piece_profile','wrong_budget']:
        d=copy.deepcopy(base);c=copy.deepcopy(wc)
        if case=='wrong_cut':d['cut_upper']=17
        elif case=='wrong_diameter':d['slots'][1]['centre_diameter_squared']='0'
        elif case=='duplicate_selector':d['slots'][1]['pose_options'].append(copy.deepcopy(d['slots'][1]['pose_options'][0]))
        elif case=='missing_alternative_piece':d['slots'][1]['piece_class_indices'].pop()
        elif case=='narrowed_piece':c['classes'][1]['box'][0]='8/5'
        elif case=='wrong_angle_chain':c['classes'][1]['chain_end']='1/4'
        elif case=='nonzero_piece_profile':c['profile'][1]=1
        elif case=='wrong_budget':c['budget_units']-=1
        if c!=wc:
            cp=Path('certs',f'pose_charge_bad_{case}.json');cp.write_text(json.dumps(c));d['weight_certificate']=str(cp);d['weight_certificate_sha256']=sha(cp)
        path=Path('data',f'pose_charge_bad_{case}.json');path.write_text(json.dumps(d));reason=''
        try:verify(path);rejected=False
        except Exception as e:rejected=True;reason=str(e)
        js=subprocess.run(['node','tools/verify_pose_charge_group.js',str(path)],capture_output=True,text=True,cwd=S);assert rejected and js.returncode!=0,case
        rows.append(dict(case=case,python_rejected=rejected,js_rejected=True,python_reason=reason,js_error=js.stderr.splitlines()[3:6]));print(json.dumps(rows[-1]),flush=True)
    out=dict(status='PASS_POSE_CHARGE_GROUP_NEGATIVE_CONTROLS',controls=rows,cpu=time.process_time()-start,whole_test_node_closed=False);Path('data/pose_charge_group_controls.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
if __name__=='__main__':main()
