"""Unabhängige frühe Negativkontrollen freier Restklassen eines Teilmusters."""
import os,sys,json,copy,subprocess,hashlib,time
from pathlib import Path
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
from verify_pose_charge_group import verify
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    start=time.process_time();base=json.load(open('data/charge_grid_0_skeleton10_exact.json'));weights=json.load(open(base['weight_certificate']));out=[]
    for case in ['wrong_fixed_count','wrong_upper','duplicate_free_label','free_selector','local_free_box','wrong_shared_piece','orphan_piece','wrong_rest_count']:
        d=copy.deepcopy(base);w=copy.deepcopy(weights)
        if case=='wrong_fixed_count':d['fixed_slot_count']=11
        elif case=='wrong_upper':d['cut_upper']=10
        elif case=='duplicate_free_label':d['free_labels'].append(d['free_labels'][0])
        elif case=='free_selector':d['slots'][1]['pose_options']=[[4,17,14,18]]
        elif case=='local_free_box':w['classes'][d['slots'][1]['piece_class_indices'][0]]['box'][0]='8/5'
        elif case=='wrong_shared_piece':d['slots'][7]['piece_class_indices']=d['slots'][1]['piece_class_indices']
        elif case=='orphan_piece':w['classes'].append(copy.deepcopy(w['classes'][0]));w['profile'].append(0)
        elif case=='wrong_rest_count':d['classes'][0]['n']+=1
        if w!=weights:
            q=Path('certs',f'pose_pattern_bad_{case}.json');q.write_text(json.dumps(w));d['weight_certificate']=str(q);d['weight_certificate_sha256']=sha(q)
        p=Path('data',f'pose_pattern_bad_{case}.json');p.write_text(json.dumps(d));reason=''
        try:verify(p);reject=False
        except Exception as e:reject=True;reason=str(e)
        js=subprocess.run(['node','tools/verify_pose_charge_group.js',str(p)],cwd=S,capture_output=True,text=True);assert reject and js.returncode!=0,case;out.append(dict(case=case,python_rejected=True,js_rejected=True,python_reason=reason));print(json.dumps(out[-1]),flush=True)
    rep=dict(status='PASS_EXACT_POSE_PATTERN_NEGATIVE_CONTROLS',controls=out,cpu=time.process_time()-start,whole_test_node_closed=False);Path('data/pose_pattern_controls.json').write_text(json.dumps(rep,indent=2));print(json.dumps(rep))
if __name__=='__main__':main()
