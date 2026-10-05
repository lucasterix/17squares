"""Suchschleife für freie Achtertaschen; kein Ersatz des exakten Deckprüfers.

Die Rollenwahl ist ein Suchheurismus. Erst vollständige freie Poseboxen, alle
Normalform-Voraussetzungen und zwei unabhängige Prüfer begründen eine Karte.
"""
import argparse,itertools,json,os,resource,subprocess,time
from pathlib import Path
from fractions import Fraction as Q
from axis_pair_normalform import construct as pair_construct,sha,T
from upper_left_corner_normalform import construct as corner_construct
from right_wall_axis_normalform import construct as wall_construct
from verify_tied_projection_cover import transform

def make_input(boxes,source,rows,g):
    return dict(type='geometric_local_poly_input_v1',labels=list(range(8)),center=[str(sum(v)/2) for b in boxes for v in b],radii=[str((v[1]-v[0])/2) for b in boxes for v in b],source=dict(input=source,input_sha256=sha(source),rows=rows,common_d4=g))

def select(source,general=False):
    d=json.loads(Path(source).read_text());n=len(d['labels'])
    raw=[[[Q(c)-Q(r),Q(c)+Q(r)] for c,r in zip(d['center'][3*i:3*i+3],d['radii'][3*i:3*i+3])] for i in range(n)]
    targets=[(.5,float(T)-.5),(1.43,3.44),(2.34,2.88),(2.98,2.14),(float(T)-.5,2.5),(.5,.5),(1.5,.55),(2.24,1.49)]
    for g in range(8):
        rawg=[transform(b,g) for b in raw];choices=[]
        for role,(tx,ty) in enumerate(targets):
            frame=role in [0,4,5,6];candidates=[]
            for i,b in enumerate(rawg):
                if frame and not (-Q(1,2) if general else -Q(1,100))<=b[2][0]<=b[2][1]<=(Q(1,2) if general else Q(1,100)):continue
                if not frame and not general and not (b[2][1]<=-Q(1,4) or b[2][0]>=Q(1,4)):continue
                x,y=[float(sum(a)/2) for a in b[:2]];dist=(x-tx)**2+(y-ty)**2
                if dist<(.32 if frame else .42)**2:candidates.append((dist,i))
            candidates.sort();choices.append([i for _,i in candidates[:3]])
        if not all(choices):continue
        for rows in itertools.product(*choices):
            if len(set(rows))!=8:continue
            b=[rawg[i] for i in rows];inp=make_input(b,source,list(rows),g)
            try:
                if general:
                    from wall_angle_restriction import construct as angle_restrict
                    from axis_pair_quadrant_normalform import construct as quadrant_pair
                    from upper_left_corner_quadrant_normalform import construct as quadrant_corner
                    p=angle_restrict(inp,[[0,'2/5'],[4,'17/100'],[5,'2/5'],[6,'2/5']]);inner=dict(inp,center=p['inner_center'],radii=p['inner_radii'])
                    p=quadrant_pair(inner,6,5,True,True);inner.update(center=p['inner_center'],radii=p['inner_radii']);p=quadrant_corner(inner,0);inner.update(center=p['inner_center'],radii=p['inner_radii']);wall_construct(inner,4,True,True)
                    return inp
                p=pair_construct(inp,6,5,True,True);inner=dict(inp,center=p['inner_center'],radii=p['inner_radii'])
                p=corner_construct(inner,0,True);inner=dict(inner,center=p['inner_center'],radii=p['inner_radii'])
                wall_construct(inner,4,True)
            except AssertionError:continue
            return inp
    return None

def main():
    ap=argparse.ArgumentParser();ap.add_argument('cover');ap.add_argument('--tag',required=True);ap.add_argument('--max-steps',type=int,default=12);ap.add_argument('--budget',type=float,default=600);ap.add_argument('--general-frames',action='store_true');a=ap.parse_args();start=time.process_time();u0=resource.getrusage(resource.RUSAGE_CHILDREN);current=a.cover;steps=[];status='OFFEN';py=os.environ['PY']
    for k in range(a.max_steps):
        pool=json.loads(Path(current).read_text())
        if pool['status']=='UNVERIFIED_FINITE_UNSAT':status='NUMERISCH_FINITE_UNSAT_NEEDS_INDEPENDENT_REPLAY';break
        if pool['status']!='OPEN':status='OFFEN_SEARCH_UNKNOWN';break
        source=str(Path(current).with_name(Path(current).stem+'_open_input.json'));inp=select(source,a.general_frames)
        if inp is None:status='OFFEN_NO_PROVED_NORMALFORM_MATCH';break
        tag=f'{a.tag}_p{k}';p=Path('data',tag+'_input.json');p.write_text(json.dumps(inp,indent=2)+'\n');log=Path('logs',tag+'_run.log')
        cmd=[py,'tools/normalform_pocket_run.py',str(p),'--tag',tag,'--budget',str(a.budget)]
        if a.general_frames:cmd+=['--general-frames']
        result=subprocess.run(cmd,stdout=log.open('w'),stderr=subprocess.STDOUT)
        run=json.loads(Path('data',tag+'_run.json').read_text());steps.append(dict(input=str(p),input_sha256=sha(p),run=f'data/{tag}_run.json',status=run['status'],rows=inp['source']['rows'],g=inp['source']['common_d4']))
        if result.returncode or run['status']!='VERIFIZIERT-EXAKT_CLOSED_FREE_POCKET':status='OFFEN_POCKET_NOT_CLOSED';break
        nexttag=f'{a.tag}_pool{k}';log=Path('logs',nexttag+'.log');result=subprocess.run([py,'tools/transfer_free_pool.py',current,'--chart',run['cover'],'--tag',nexttag,'--projection-rounds','500'],stdout=log.open('w'),stderr=subprocess.STDOUT)
        if result.returncode:status='OFFEN_POOL_TOOL_FAILURE';break
        current='data/'+nexttag+'.json'
    u1=resource.getrusage(resource.RUSAGE_CHILDREN);out=dict(status=status,evidence='NUMERISCH_FINITE_SEARCH_WITH_EXACT_LOCAL_CARDS',initial_cover=a.cover,latest_cover=current,steps=steps,cpu=time.process_time()-start+u1.ru_utime+u1.ru_stime-u0.ru_utime-u0.ru_stime,whole_original_node_closed=False);Path('data',a.tag+'_loop.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
