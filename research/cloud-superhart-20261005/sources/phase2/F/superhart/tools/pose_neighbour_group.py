"""Rationaler Gruppen-Pilot: sechzehn feste Kacheln, eine freie Pose."""
import os,sys,json,argparse,hashlib,time
from pathlib import Path
from fractions import Fraction as F
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
from class_pose_cover import T
def main():
    p=argparse.ArgumentParser();p.add_argument('--label',type=int,required=True);p.add_argument('--angle-bin',type=int);p.add_argument('--tag',required=True);a=p.parse_args();start=time.process_time()
    cover=json.load(open('data/charge_grid_0_exact_full.json'));domain=json.load(open('data/charge_grid_0_fixed_hug_domains.json'));root=json.load(open('data/charge_grid_0_fixed_hug.json'));neighbours=json.load(open('data/charge_grid_0_resource_neighbours.json'));N=cover['grid'];Q=root['group_cuts'][0]
    selected=[domain['pose_classes'][j] for j in Q];raw=[]
    def box(p):
        ci,ab,ix,iy=p;return [[T*ix/N,T*(ix+1)/N],[T*iy/N,T*(iy+1)/N],list(map(F,cover['angle_bounds'][ab]))]
    choices=[selected[a.label]]+[r['selected_assignment'][a.label] for r in neighbours['neighbours'] if r['changed_label']==a.label and (a.angle_bin is None or r['selected_assignment'][a.label][1]==a.angle_bin)]
    variable_ids=[Q[a.label]]+[r['new_variable'] for r in neighbours['neighbours'] if r['changed_label']==a.label and (a.angle_bin is None or r['selected_assignment'][a.label][1]==a.angle_bin)]
    for label,pv in enumerate(selected):
        if label!=a.label:raw.append(box(pv))
        else:
            boxes=[box(v) for v in choices];raw.append([[min(b[k][0] for b in boxes),max(b[k][1] for b in boxes)] for k in range(3)])
    center=[];radii=[]
    for b in raw:
        for lo,hi in b:center.append(str((lo+hi)/2));radii.append(str((hi-lo)/2))
    inp=dict(labels=list(range(17)),center=center,radii=radii,orders=[],source=dict(role='vollständige äußere Überdeckung einer endlichen gemeinsamen Posegruppe; keine Referenzannahme',changed_label=a.label,group_size=len(choices)))
    guide=dict(selected_assignment=selected,group_variables=variable_ids,other_variables=[q for i,q in enumerate(Q) if i!=a.label],source_cover_sha256=domain['source_sha256'],changed_label=a.label,choices=choices,whole_test_node_closed=False)
    for kind,d in [('raw_input',inp),('guide',guide)]:Path('data',a.tag+'_'+kind+'.json').write_text(json.dumps(d,indent=2))
    print(json.dumps(dict(tag=a.tag,changed_label=a.label,covered_assignments=len(choices),bounds=[[str(x) for x in ax] for ax in raw[a.label]],cpu=time.process_time()-start,whole_test_node_closed=False)))
if __name__=='__main__':main()
