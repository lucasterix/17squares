"""Geometrischen Gruppenabschluss mit endlichen Selektoren paketieren."""
import os,sys,json,argparse,hashlib
from pathlib import Path
from fractions import Fraction as F
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
from class_pose_cover import T
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('chart');p.add_argument('class_cover');p.add_argument('guide');p.add_argument('--tag',required=True);a=p.parse_args()
    grid=json.load(open('data/charge_grid_0_exact_full.json'));cover=json.load(open(a.class_cover));guide=json.load(open(a.guide));chart=json.load(open(a.chart));slots=[]
    for label,pose in enumerate(guide['selected_assignment']):
        options=guide['choices'] if guide.get('changed_label')==label else [pose]
        tile=[[F(x) for x in ax] for ax in cover['slots'][label]['tile_bounds']];diam=(tile[0][1]-tile[0][0])**2+(tile[1][1]-tile[1][0])**2
        slots.append(dict(label=label,class_=pose[0],pose_options=options,centre_diameter_squared=str(diam)));slots[-1]['class']=slots[-1].pop('class_')
    d=dict(type='geometric_pose_group_exclusion_v1',T=str(T),grid=grid['grid'],angle_bounds=grid['angle_bounds'],classes=cover['classes'],slots=slots,slot_count=17,cut_upper=16,bound_mode='embedded_class_cover' if 'class_pose_cover' in chart else 'outer_box_composition',class_cover=a.class_cover,class_cover_sha256=sha(a.class_cover),geometric_chart=a.chart,geometric_chart_sha256=sha(a.chart),whole_test_node_closed=False)
    dest=Path('data',a.tag+'.json');dest.write_text(json.dumps(d,indent=2));print(str(dest))
if __name__=='__main__':main()
