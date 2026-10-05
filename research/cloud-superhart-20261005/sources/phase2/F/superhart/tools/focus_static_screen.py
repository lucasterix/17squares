"""NUMERISCHE Auswahl leichter ganzer Klassenknoten, keine Abschlussbehauptung.

Alle 17 Quadrate, sämtliche D4-Bilder, bewiesene Kopien-/Ankersymmetrien.
Float-Paarkonflikte dienen nur der Sichtung; Treffer brauchen exakte Erzeugung
und den getrennten Python-/JS-Replay des gesamten Knotens.
"""
import argparse,copy,json,math,time
from pathlib import Path
from fractions import Fraction as Q
import numpy as np
from tied_projection_cover import build,T,THI
from wall_height_pairs import witness
from local_cadical import LocalSolver

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--budget',type=float,default=90);ap.add_argument('--min-local',type=int,default=8);ap.add_argument('--tag',default='focus_static_screen');ap.add_argument('--corner-contact-normal-form',action='store_true');a=ap.parse_args();start=time.process_time();census=json.loads(Path('data/focus_open_nodes_census.json').read_text());results=[]
    for index,node in enumerate(census):
        if time.process_time()-start>a.budget:break
        if node.get('localised_squares',0)<a.min_local:continue
        classes=copy.deepcopy(node['classes']);empty=False
        if a.corner_contact_normal_form:
            for c in classes:
                b=list(map(Q,c['box']))
                if c['k0']==0 and c['k1']>1020 and b[0]<=Q(1,2)<=b[1]<=Q(4,5) and b[2]<=Q(1,2)<=b[3]<=Q(4,5):c['k1']=1020
        for c in classes:
            b=list(map(Q,c['box']));t0=Q(c['k0'],6000);t1=min(Q(c['k1'],6000),THI);h=lambda t:(1-t*t+2*t)/(2*(1+t*t));m=min(h(t0),h(t1));c['box']=list(map(str,[max(b[0],m),min(b[1],T-m),max(b[2],m),min(b[3],T-m)]));empty|=Q(c['box'][0])>Q(c['box'][1]) or Q(c['box'][2])>Q(c['box'][3])
        if empty:results.append(dict(index=index,family=node['family'],node_id=node['id'],status='EMPTY_WALL_CLIP_NUMERICAL_CANDIDATE'));continue
        if a.corner_contact_normal_form:
            for original,c in zip(node['classes'],classes):
                b=list(map(Q,original['box']))
                if c['k0']==0 and c['k1']<=1020 and b[0]==b[2] and b[1]==b[3] and 0<=b[0]<=Q(1,2)<=b[1]<=Q(4,5):
                    hi=Q(c['k1'],6000);h=(1-hi*hi+2*hi)/(2*(1+hi*hi));c['box'][3]=str(min(Q(c['box'][3]),h))
        raw,slots,origin=build(classes,list(range(len(classes))));v=np.asarray(raw,float);edges=[];disk=0
        for i in range(len(raw)):
            for j in range(i):
                if i//8==j//8:continue
                dx=max(abs(v[i,0,0]-v[j,0,1]),abs(v[i,0,1]-v[j,0,0]));dy=max(abs(v[i,1,0]-v[j,1,1]),abs(v[i,1,1]-v[j,1,0]))
                if dx*dx+dy*dy<1-1e-10:edges.append((j,i));disk+=1
                elif witness(v[j],v[i])[0]:edges.append((j,i))
        clauses=[]
        for ids in slots:
            clauses.append(' '.join(str(i+1) for i in ids)+' 0');clauses.extend(f'-{i+1} -{j+1} 0' for i in ids for j in ids if i<j)
        clauses.append('1 0')
        for s in range(1,len(slots)):
            if origin[slots[s-1][0]][0]==origin[slots[s][0]][0]:clauses.extend(f'-{p+1} -{q+1} 0' for p in slots[s-1] for q in slots[s] if origin[p][2]>origin[q][2])
        clauses.extend(f'-{i+1} -{j+1} 0' for i,j in edges);cnf=Path('state',a.tag+'_current.cnf');cnf.write_text(f'p cnf {len(raw)} {len(clauses)}\n'+'\n'.join(clauses)+'\n');solver=LocalSolver(cnf);code=solver.solve(1);solver.close()
        rec=dict(index=index,family=node['family'],node_id=node['id'],edges=len(edges),disk_edges=disk,status='UNSAT_NUMERICAL_CANDIDATE' if code==20 else 'SAT_NUMERICAL_RELAXATION' if code==10 else 'UNKNOWN',cpu=time.process_time()-start);results.append(rec);print(json.dumps(rec),flush=True)
        if code==20:Path('data',a.tag+'_candidates.json').write_text(json.dumps([r for r in results if 'CANDIDATE' in r['status']],indent=2))
    out=dict(evidence='NUMERISCH',results=results,cpu=time.process_time()-start,whole_nodes_verified_exact=0);Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps(dict(tested=len(results),candidates=sum('CANDIDATE' in r['status'] for r in results),cpu=out['cpu'])))

if __name__=='__main__':main()
