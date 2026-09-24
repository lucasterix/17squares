"""Exact traditional line capacity for the same fixed inner obstacles.

This comparison asks whether a single direction's integrated count would
already rule out eleven cores; it does not audit all RTI refinements.
"""
from fractions import Fraction as F
from pathlib import Path
import json
HERE=Path(__file__).resolve().parent

def describe(q):
    x,y,c,t=(F(q[k]) for k in ('x','y','cos','sin'));a=F(q.get('side','1'))
    vertices=[(x+a*(i*c-j*t)/2,y+a*(i*t+j*c)/2) for i in (-1,1) for j in (-1,1)]
    low=[];high=[]
    for nx,ny in [(c,t),(-c,-t),(-t,c),(t,-c)]:
        if ny:
            row=(-nx/ny,(a/2+nx*x+ny*y)/ny)
            (high if ny>0 else low).append(row)
    return vertices,low,high

def integrate_floor(line,left,right,b):
    a,c=line;cuts={left,right}
    if a:
        for k in range(8):
            x=(k*b-c)/a
            if left<x<right:cuts.add(x)
    cuts=sorted(cuts);total=F(0)
    for l,r in zip(cuts,cuts[1:]):
        val=(a*(l+r)/2+c)/b
        if val<0:raise ValueError('overlapping obstacles or wrong ordering')
        total+=(val.numerator//val.denominator)*(r-l)
    return total

def ti(obs,L,b):
    geoms=[describe(q) for q in obs]
    cuts=sorted(set([F(0),L]+[p[0] for v,_,_ in geoms for p in v]))
    total=F(0)
    for l,r in zip(cuts,cuts[1:]):
        m=(l+r)/2;parts=[]
        for v,lo,hi in geoms:
            if min(x for x,y in v)<m<max(x for x,y in v):
                low=max(lo,key=lambda z:z[0]*m+z[1]);high=min(hi,key=lambda z:z[0]*m+z[1])
                parts.append((low,high))
        parts.sort(key=lambda z:z[0][0]*m+z[0][1])
        last=(F(0),F(0))
        for low,high in parts+[ ((F(0),L),(F(0),L)) ]:
            total+=integrate_floor((low[0]-last[0],low[1]-last[1]),l,r,b)
            last=high
    return total/b

def main():
    src=json.loads((HERE/'inputs/e1v.json').read_text());cases=json.loads((HERE/'robust_erosion_result.json').read_text())['cases'];L=F(src['L']);out=[]
    for case in cases:
        obs=[dict(src['squares'][i],side=case['inner_side']) for i in case['obstacle_indices']];b=F(case['near_axis_core_side'])
        tx=ti(obs,L,b)
        tr=[dict(q,x=q['y'],y=q['x'],cos=q['sin'],sin=q['cos']) for q in obs]
        ty=ti(tr,L,b)
        row={'omitted_index':case['omitted_index'],'vertical_capacity':str(tx),'horizontal_capacity':str(ty),'both_capacities_at_least_eleven':tx>=11 and ty>=11,'erosion_strip_capacity':case['capacity']}
        out.append(row);print(row['omitted_index'],float(tx),float(ty),'erosion',case['capacity'],flush=True)
    (HERE/'line_comparison.json').write_text(json.dumps({'status':'EXACT_COMPARISON','scope':'Two whole-container single-direction TI counts for the same inner obstacles and b-cores, not every RTI refinement.','cases':out},indent=2)+'\n')

if __name__=='__main__':main()
