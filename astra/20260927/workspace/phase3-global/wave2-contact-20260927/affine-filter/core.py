"""Pose-dependent rigid velocity field, exact physical-cone separation."""
from pathlib import Path
from fractions import Fraction as F
import importlib.util,json,hashlib
P=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('pinned_physical_filter',P.parent/'physical-filter/core.py')
phys=importlib.util.module_from_spec(spec);spec.loader.exec_module(phys)
I,trig,dot=phys.I,phys.trig,phys.dot

def intersect(a,b):
    lo,hi=max(a.lo,b.lo),min(a.hi,b.hi)
    return None if lo>hi else I(lo,hi)

def features(box,model=None):
    if model is None:model=phys.prepare(box)
    poses=[]
    for q in box['sq']:
        c,s=trig(I(*q['t']));u,v=(c,s),(-s,c)
        verts=[tuple((a*u[j]+b*v[j])/2 if False else (a*u[j]+b*v[j])*F(1,2) for j in (0,1)) for a,b in [(1,1),(-1,1),(-1,-1),(1,-1)]]
        poses.append(((I(*q['x']),I(*q['y'])),(u,v,(-c,-s),(s,-c)),verts))
    out=[];removed=[]
    for desc,_ in model['physical']:
        if desc[0]=='wall':
            _,a,k,ax,right=desc;ca,_,va=poses[a];p=tuple(ca[j]+va[k][j] for j in (0,1));sg=1-2*right
            M=(-sg*p[1]) if ax==0 else sg*p[0]
            terms=[(I(sg),{3*a+ax:1}),(M,{3*a+2:1})]
            out.append({'desc':desc,'terms':terms,'constant':-right})
        else:
            _,a,b,edge,k=desc;ca,_,va=poses[a];cb,normals,_=poses[b];n=normals[edge]
            p=tuple(ca[j]+va[k][j] for j in (0,1))
            M=p[0]*n[1]-p[1]*n[0]
            # At a physical point on B's edge, (p-cb) cross n in [-1/2,1/2].
            contactM=cb[0]*n[1]-cb[1]*n[0]+I(-F(1,2),F(1,2))
            M2=intersect(M,contactM)
            if M2 is None:
                removed.append({'desc':desc,'vertex_M':M.arr(),'B_edge_M':contactM.arr()});continue
            terms=[(n[0],{3*a:1,3*b:-1}),(n[1],{3*a+1:1,3*b+1:-1}),(M2,{3*a+2:1,3*b+2:-1})]
            out.append({'desc':desc,'terms':terms,'constant':0})
    return model,out,removed

def lower(row,v):
    z=I(row['constant'])
    for c,expression in row['terms']:
        scalar=sum(F(k)*v[j] for j,k in expression.items())
        z=z+c*scalar
    return z

def verify(box,cert):
    model,rows,removed=features(box)
    if cert['kind']=='OPEN':return True,{'rows':len(rows),'scope':'no claim'}
    if cert['kind']=='EMPTY':return model['base']['kind']=='EMPTY',{'scope':'interval empty'}
    if cert['kind']!='NO_MINIMIZER_AFFINE':return False,{'reason':'bad kind'}
    if cert.get('delta_L')!='-1':return False,{'reason':'wrong L derivative'}
    v=list(map(F,cert['coefficients']))
    if len(v)!=3*len(box['sq']):return False,{'reason':'dimension'}
    bounds=[lower(row,v) for row in rows]
    if any(z.lo<0 for z in bounds):return False,{'reason':'negative interval lower bound'}
    return True,{'rows':len(rows),'minimum_lower':str(min(z.lo for z in bounds)) if bounds else None,'zero_rows':sum(z.lo==0 for z in bounds),'physical_contact_M_removed':len(removed),'scope':'pointwise physical KKT cone contradicted; no direct descent claim'}
