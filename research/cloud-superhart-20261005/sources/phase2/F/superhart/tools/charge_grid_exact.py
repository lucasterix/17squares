"""Vollständige rationale Niedrigladungs-Kachelüberdeckung.

Erzeuger und Python-Replay. Keine Floatgeometrie. Ein positiver Replay
beweist eine Überdeckung, keinen Ausschluss eines ganzen Knotens.
"""
import os, sys, json, argparse, hashlib, time, math
from pathlib import Path
from fractions import Fraction as F
S = Path(os.environ['S'])
sys.path[:0] = [str(S/'tools'), str(S/'code')]
import numpy as np
import numba as nb
import exact_box as xb
from exact_general import expand
from verify_classprofile_rules import check_orbits
from verify_maxtilt_cert import check_interval, LNAT, BASE_SHA
from integer_sweep import add

T = F('4675530093604551/1000000000000000')
# Konstanten sind rationale Partitionen. Die Gradangaben werden nicht benötigt.
# Benachbarte geschlossene Winkelboxen überlappen um höchstens 1/10^9.
EDGE_LO = [-414213563,-363970235,-315298789,-267949193,-221694663,
           -176326981,-131652498,-87488664,-43660943,0,43660942,
           87488663,131652497,176326980,221694662,267949192,
           315298788,363970234,414213562]
EDGE_HI = [x+1 if x else 0 for x in EDGE_LO]
ANGLE_BOUNDS = [[F(EDGE_LO[i],10**9),F(EDGE_HI[i+1],10**9)] for i in range(18)]
# Die äußeren Schranken müssen beide Vorzeichen von sqrt(2)-1 abdecken.
ANGLE_BOUNDS[0][0] = -F(414213563,10**9)
ANGLE_BOUNDS[-1][1] = F(414213563,10**9)

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

@nb.njit(cache=False)
def runs(arrays, threshold, limit=300000, retain_levels=False, bucket_width=1):
    """Exakte int64-Massen; Ausgabe: x-Streifen, y-Zelllauf, Mindestmasse."""
    nv, evindex, atomindex, sign, yl, yh, weights, first, last = arrays
    n = 1
    while n < nv: n *= 2
    mn = np.zeros(2*n,np.int64); lazy = np.zeros(2*n,np.int64)
    out = np.empty((limit,4),np.int64); used=0; ev=0
    sp=np.empty(128,np.int64); sl=sp.copy(); sr=sp.copy(); sa=sp.copy()
    for k in range(len(first)):
        while ev<len(evindex) and evindex[ev]==k:
            j=atomindex[ev]; add(mn,lazy,1,0,n,yl[j],yh[j],sign[ev]*weights[j]); ev+=1
        if first[k]<0: continue
        top=1;sp[0]=1;sl[0]=0;sr[0]=n;sa[0]=0
        rf=-1;rl=-2;rm=np.int64(2**60)
        while top:
            top-=1;p=sp[top];a=sl[top];b=sr[top];v=sa[top]
            if a>=last[k] or b<=first[k] or mn[p]+v>threshold:continue
            if p>=n:
                mass=mn[p]+v
                if (a!=rl+1 or (retain_levels and mass//bucket_width!=rm//bucket_width)) and rf>=0:
                    if used>=limit:return out[:used],True
                    out[used,0]=k;out[used,1]=rf;out[used,2]=rl+1;out[used,3]=rm;used+=1;rf=-1
                if rf<0:rf=a;rm=mass
                rl=a;rm=min(rm,mass)
            else:
                mid=(a+b)//2;v+=lazy[p]
                sp[top]=2*p+1;sl[top]=mid;sr[top]=b;sa[top]=v;top+=1
                sp[top]=2*p;sl[top]=a;sr[top]=mid;sa[top]=v;top+=1
        if rf>=0:
            if used>=limit:return out[:used],True
            out[used,0]=k;out[used,1]=rf;out[used,2]=rl+1;out[used,3]=rm;used+=1
    return out[:used],False

def raster(rows, meta, cl, A, t, N):
    """Projektionshüllen und geschlossene Kachelindizes durch große Integer."""
    p,q=t.numerator,t.denominator; C=q*q-p*p; SS=2*p*q; R=q*q+p*p
    scale=meta['scale']; r2=R*R
    bx=[(A*F(x)-LNAT/2)*scale for x in cl['box']]
    assert all(x.denominator==1 for x in bx)
    bx=[int(x)*r2 for x in bx]
    denom=9226*r2*scale; offset=4613*r2*scale
    xe,ye=meta['xe'],meta['ye']; out=np.full((N,N),2**60,np.int64)
    for k,lo,hi,mass in rows:
        a,b=xe[k],xe[k+1];v,w=ye[lo],ye[hi]
        x0=max(C*a-SS*w,bx[0]);x1=min(C*b-SS*v,bx[1])
        y0=max(SS*a+C*v,bx[2]);y1=min(SS*b+C*w,bx[3])
        if x0>x1 or y0>y1:continue
        ix0=max(0,-(-(N*(offset+2000*x0))//denom)-1)
        ix1=min(N-1,N*(offset+2000*x1)//denom)
        iy0=max(0,-(-(N*(offset+2000*y0))//denom)-1)
        iy1=min(N-1,N*(offset+2000*y1)//denom)
        # No conversion of coordinates to float, including exact grid boundaries.
        if ix0<=ix1 and iy0<=iy1:
            view=out[ix0:ix1+1,iy0:iy1+1]; np.minimum(view,int(mass),out=view)
    return out

def validate_angles(bounds):
    assert len(bounds)==18 and all(a<b for a,b in bounds)
    assert all(bounds[i+1][0]<=bounds[i][1] for i in range(17))
    a=-bounds[0][0]; b=bounds[-1][1]
    assert a>0 and b>0 and a*a+2*a>1 and b*b+2*b>1
    assert bounds[0][0]>-1 and bounds[-1][1]<1

def build(cert_path, audit_path, N=40, sample=None, progress=True, retain_levels=False, bucket_width=1):
    start=time.process_time(); cp=Path(cert_path); ap=Path(audit_path)
    cert=json.loads(cp.read_text()); aud=json.loads(ap.read_text())
    assert aud['status']=='PASS_EXACT_CLASS_MINIMA' and aud['certificate_sha256']==sha(cp)
    assert F(cert['target'])==T and F(cert['A'])==LNAT/T
    base_raw=Path(os.environ['KLEDDAMAG_SRC'],'../certificate.json').read_bytes()
    assert hashlib.sha256(base_raw).hexdigest()==BASE_SHA
    check_orbits(cert,json.loads(base_raw)); data=expand(cert)
    gamma=[x['gamma'] for x in aud['classes']]; counts=cert['profile']; M=cert['budget_units']
    assert len(gamma)==len(counts) and all(type(v) is int for v in gamma)
    total=sum(n*g for n,g in zip(counts,gamma)); assert total==aud['sum_n_gamma']
    gap=M-total; assert gap>=0
    assert type(N) is int and 2<=N<=1000
    assert type(bucket_width) is int and 1<=bucket_width<2**50
    bounds=ANGLE_BOUNDS;validate_angles(bounds); A=F(cert['A'])
    grid=np.full((len(counts),18,N,N),2**60,np.int64); stats=[]
    for ci,cl in enumerate(cert['classes']):
        cursor=F(cl['chain_start']); assert cursor==0 and F(cl['chain_end'])**2+2*F(cl['chain_end'])>1
        nrun=0; processed=0;minimum=None
        for k,row in enumerate(cl['entries']):
            a,b,t,B=map(F,row); assert a==cursor;cursor=b
            H=check_interval(a,b,t,B,A,cert['r_denominator'])
            if sample is not None and k not in sample:continue
            geometry=xb.geometry_box_fast(*data,t,B,H,[A*F(x) for x in cl['box']],meta=True)
            # An empty or degenerate legal centre polygon needs a separate cover proof.
            assert geometry is not None,'degenerate centre polygon unsupported'
            arrays,meta=geometry; low,overflow=runs(arrays,gamma[ci]+gap,3000000 if retain_levels else 300000,retain_levels,bucket_width)
            assert not overflow,'run export overflow'
            nrun+=len(low); processed+=1
            if len(low):minimum=int(low[:,3].min()) if minimum is None else min(minimum,int(low[:,3].min()))
            r=raster(low,meta,cl,A,t,N)
            for sign in [1,-1]:
                lo,hi=(a,b) if sign==1 else (-b,-a)
                image=r if sign==1 else r[::-1,:]
                for ab,(l,h) in enumerate(bounds):
                    if l<=hi and lo<=h:
                        rotated=image
                        for _ in range(4):
                            np.minimum(grid[ci,ab],rotated,out=grid[ci,ab]); rotated=np.rot90(rotated)
            if progress and k%100==0:
                print(json.dumps(dict(class_index=ci,interval=k,low_runs=nrun,cpu=time.process_time()-start)),flush=True)
        assert cursor==F(cl['chain_end'])
        # For a full construction, this also recomputes each minimum on the relevant sublevel set.
        if sample is None: assert minimum==gamma[ci],('minima mismatch',ci,minimum,gamma[ci])
        stats.append(dict(name=cl['name'],intervals=processed,low_runs=nrun,minimum_units=minimum,
                          physical_pose_tiles=int((grid[ci]<2**60).sum())))
    report=dict(type='rational_charge_pose_grid_cover_v1',T=str(T),grid=N,
                angle_bounds=[[str(a),str(b)] for a,b in bounds],classes=cert['classes'],profile=counts,
                gamma_units=gamma,budget_units=M,gap_units=gap,source_certificate=str(cp.resolve()),
                source_certificate_sha256=sha(cp),source_minima_audit=str(ap.resolve()),
                source_minima_audit_sha256=sha(ap),full_angle_chain=sample is None,
                sampled_intervals=sample,stats=stats,cpu=time.process_time()-start,
                whole_test_node_closed=False,independent_js_replay=False)
    report['tiles']=[[int(v) for v in row]+[str(int(grid[tuple(row)]))] for row in np.array(np.nonzero(grid<2**60)).T]
    if retain_levels:
        report['mass_run_mode']='constant_integer_charge' if bucket_width==1 else 'bucketed_integer_charge'
        if bucket_width!=1:report['mass_bucket_units']=bucket_width
    return report,grid

def main():
    p=argparse.ArgumentParser();p.add_argument('certificate');p.add_argument('audit');p.add_argument('--tag',required=True)
    p.add_argument('--grid',type=int,default=40);p.add_argument('--sample',help='comma-separated interval indices')
    p.add_argument('--replay',help='compare reconstructed tile list and metadata to this JSON')
    p.add_argument('--retain-levels',action='store_true',help='merge only cells with exactly equal integer charge')
    p.add_argument('--mass-bucket-units',type=int,default=1,help='exact integer bucket width for retained levels')
    args=p.parse_args(); sample=None if not args.sample else [int(x) for x in args.sample.split(',')]
    assert args.mass_bucket_units==1 or args.retain_levels
    d,grid=build(args.certificate,args.audit,args.grid,sample,retain_levels=args.retain_levels,bucket_width=args.mass_bucket_units)
    if args.replay:
        path=Path(args.replay); old=json.loads(path.read_text())
        for key in d:
            if key not in ['cpu','independent_js_replay']:assert d[key]==old[key],key
        print(json.dumps(dict(status='PASS_EXACT_CHARGE_POSE_COVER' if d['full_angle_chain'] else 'PASS_EXACT_SAMPLED_CHARGE_POSE_COVER',sha256=sha(path),tiles=len(d['tiles']),cpu=d['cpu'],whole_test_node_closed=False)),flush=True)
    else:
        dest=S/'data'/(args.tag+'.json');dest.write_text(json.dumps(d,indent=2))
        np.savez_compressed(S/'state'/(args.tag+'.npz'),charge_lower_units=grid,counts=d['profile'],
                            gamma_units=d['gamma_units'],gap_units=d['gap_units'],L=float(T))
        print(json.dumps(dict(status='GENERATED_EXACT_CHARGE_POSE_COVER_REPLAY_REQUIRED',path=str(dest),sha256=sha(dest),tiles=len(d['tiles']),stats=d['stats'],cpu=d['cpu'],whole_test_node_closed=False)),flush=True)

if __name__=='__main__':main()
