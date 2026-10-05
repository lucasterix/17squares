"""Echte Boxeinschränkung und exakte Klassen-Leere als Semantikkontrolle."""
import copy,hashlib,json,subprocess,sys,time
from pathlib import Path
from fractions import Fraction as F
from class_pose_cover import intersections,outer_bounds
from verify_poly_chart import verify
def main():
    start=time.process_time();cover=json.loads(Path('data/charge_pose_grid_0_class_crop_cover.json').read_text());cover['slots'][2]['tile_bounds']=copy.deepcopy(cover['slots'][0]['tile_bounds']);rec=cover['slots'][2];parts,outer=intersections(cover['classes'][rec['class']],[[F(x) for x in a] for a in rec['tile_bounds']]);rec['intersections']=parts;rec['outer_bounds']=[[str(x) for x in a] for a in outer];outer_bounds(cover);c=[];r=[]
    for rec in cover['slots']:
        for lo,hi in rec['tile_bounds']:
            lo,hi=F(lo),F(hi);c.append(str((lo+hi)/2));r.append(str((hi-lo)/2))
    inp=dict(labels=list(range(17)),center=c,radii=r,orders=[],source={'role':'Semantikkontrolle: zwei gleiche Boxen erzwingen geometrische Leere'});p=Path('data/class_restrict_control_input.json');p.write_text(json.dumps(inp,indent=2));base=Path('data/class_restrict_control_base.json')
    if not base.exists():
        run=subprocess.run([sys.executable,'tools/poly_chart.py','0','--input',str(p),'--tag','class_restrict_control_base','--bootstrap','0','--max_nodes','1'],capture_output=True,text=True);assert run.returncode==0,run.stderr
    d=json.loads(base.read_text());assert d['center']==c and d['radii']==r;leaf=d['nodes']['r'];assert leaf['kind']=='empty_pair';d['class_pose_cover']=cover;axis=37;tilehi=F(c[axis])+F(r[axis]);outerhi=F(cover['slots'][12]['outer_bounds'][1][1]);cut=(tilehi+outerhi)/2;assert F(c[axis])-F(r[axis])<outerhi<cut<tilehi
    d['nodes']={'r':dict(kind='pose_box_split',axis=axis,cut=str(cut),children=['lo','hi']),'lo':dict(kind='class_pose_restrict',child='proof'),'hi':dict(kind='class_pose_empty'),'proof':leaf};d.update(closed_leaves=2,open_leaves=0,chart_closed=True);dest=Path('data/class_restrict_semantics_control.json');dest.write_text(json.dumps(d,indent=2));v=verify(dest);js=subprocess.run(['node','tools/verify_poly_chart.js',str(dest)],capture_output=True,text=True);assert js.returncode==0,js.stderr;assert json.loads(js.stdout)['certificate_sha256']==v['certificate_sha256'];negative=[]
    for case in ['missing_cover','false_empty','wrong_root_tile','wrong_outer','missing_child']:
        bad=copy.deepcopy(d)
        if case=='missing_cover':bad.pop('class_pose_cover')
        if case=='false_empty':bad['nodes']['lo']=dict(kind='class_pose_empty');bad['nodes'].pop('proof')
        if case=='wrong_root_tile':bad['center'][0]=str(F(bad['center'][0])+F(1,100))
        if case=='wrong_outer':bad['class_pose_cover']['slots'][12]['outer_bounds'][1][1]='4'
        if case=='missing_child':bad['nodes'].pop('proof')
        q=Path('data/class_restrict_control_'+case+'.json');q.write_text(json.dumps(bad));reject=False
        try:verify(q)
        except (AssertionError,KeyError):reject=True
        js=subprocess.run(['node','tools/verify_poly_chart.js',str(q)],capture_output=True,text=True);assert reject and js.returncode!=0;negative.append(dict(case=case,python_rejected=True,js_rejected=True))
    out=dict(status='PASS_EXACT_CLASS_RESTRICTION_SEMANTICS_CONTROLS',positive=v,negative=negative,cpu=time.process_time()-start,whole_test_node_closed=False);Path('data/class_restrict_semantics_controls.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
if __name__=='__main__':main()
