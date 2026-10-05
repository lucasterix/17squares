"""Rationale niedriggeladene Lagehüllen; unabhängiger Replay fehlt noch."""
import argparse,json,os,time,hashlib,sys
from pathlib import Path
from fractions import Fraction as F
import numpy as np
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
from charge_grid_exact import ANGLE_BOUNDS,runs
from exact_general import expand
from verify_classprofile_rules import check_orbits
from verify_maxtilt_cert import check_interval,LNAT,BASE_SHA
import exact_box as xb

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hull(rows,meta,cl,A,t,N,M):
    p,q=t.numerator,t.denominator;C=q*q-p*p;SS=2*p*q;R=q*q+p*p;r2=R*R
    scale=meta['scale'];bx=[(A*F(x)-LNAT/2)*scale*r2 for x in cl['box']]
    assert all(v.denominator==1 for v in bx);bx=list(map(int,bx))
    den=9226*r2*scale;offset=4613*r2*scale;step=M//N
    out=np.empty((N,N,4),np.int64);out[:]=[M+1,-1,M+1,-1]
    for k,lo,hi,mass in rows:
        a,b=meta['xe'][k:k+2];v,w=meta['ye'][lo],meta['ye'][hi]
        x0=max(C*a-SS*w,bx[0]);x1=min(C*b-SS*v,bx[1]);y0=max(SS*a+C*v,bx[2]);y1=min(SS*b+C*w,bx[3])
        if x0>x1 or y0>y1:continue
        ix0=max(0,-(-(N*(offset+2000*x0))//den)-1);ix1=min(N-1,N*(offset+2000*x1)//den)
        iy0=max(0,-(-(N*(offset+2000*y0))//den)-1);iy1=min(N-1,N*(offset+2000*y1)//den)
        xl=max(0,M*(offset+2000*x0)//den);xh=min(M,-(-(M*(offset+2000*x1))//den))
        yl=max(0,M*(offset+2000*y0)//den);yh=min(M,-(-(M*(offset+2000*y1))//den))
        for ix in range(ix0,ix1+1):
            for iy in range(iy0,iy1+1):
                a0,a1=max(xl,ix*step),min(xh,(ix+1)*step);b0,b1=max(yl,iy*step),min(yh,(iy+1)*step)
                if a0>a1 or b0>b1:continue
                out[ix,iy,0]=min(out[ix,iy,0],a0);out[ix,iy,1]=max(out[ix,iy,1],a1)
                out[ix,iy,2]=min(out[ix,iy,2],b0);out[ix,iy,3]=max(out[ix,iy,3],b1)
    return out

def merge(dst,src):
    mask=(src[:,:,0]<=src[:,:,1])&(src[:,:,2]<=src[:,:,3])
    for j in range(4):dst[:,:,j][mask]=(np.minimum if j%2==0 else np.maximum)(dst[:,:,j][mask],src[:,:,j][mask])
def rotate(h,M):
    z=np.rot90(h);return np.stack([M-z[:,:,3],M-z[:,:,2],z[:,:,0],z[:,:,1]],axis=2)
def reflect(h,M):
    z=h[::-1,:];return np.stack([M-z[:,:,1],M-z[:,:,0],z[:,:,2],z[:,:,3]],axis=2)

def main():
    p=argparse.ArgumentParser();p.add_argument('--tag',required=True);p.add_argument('--bands',default='0,17');a=p.parse_args();start=time.process_time()
    cp='certs/charge_grid_0_weights.json';ap='certs/charge_grid_0_minima_python.json';cert=json.load(open(cp));audit=json.load(open(ap));assert audit['status']=='PASS_EXACT_CLASS_MINIMA' and audit['certificate_sha256']==sha(cp)
    base=Path(os.environ['KLEDDAMAG_SRC']).parent/'certificate.json';assert sha(base)==BASE_SHA;check_orbits(cert,json.load(open(base)))
    bands=list(map(int,a.bands.split(',')));assert len(set(bands))==len(bands) and bands and all(0<=v<18 for v in bands)
    N=40;M=4000;A=F(cert['A']);data=expand(cert);gamma=[r['gamma'] for r in audit['classes']];gap=cert['budget_units']-sum(n*g for n,g in zip(cert['profile'],gamma));assert gap>=0
    shape=(len(gamma),18,N,N,4);out=np.empty(shape,np.int64);out[:]=[M+1,-1,M+1,-1];history=[]
    for ci,cl in enumerate(cert['classes']):
        cursor=F(cl['chain_start']);assert cursor==0;processed=[];nr=0
        for k,row in enumerate(cl['entries']):
            lo,hi,t,B=map(F,row);assert lo==cursor;cursor=hi
            affected={}
            for sign in [1,-1]:
                x,y=(lo,hi) if sign==1 else (-hi,-lo)
                affected[sign]=[ab for ab in bands if ANGLE_BOUNDS[ab][0]<=y and x<=ANGLE_BOUNDS[ab][1]]
            if not any(affected.values()):continue
            H=check_interval(lo,hi,t,B,A,cert['r_denominator']);geom=xb.geometry_box_fast(*data,t,B,H,[A*F(x) for x in cl['box']],meta=True);assert geom is not None
            arrays,meta=geom;low,overflow=runs(arrays,gamma[ci]+gap,300000);assert not overflow
            h=hull(low,meta,cl,A,t,N,M);nr+=len(low);processed.append(k)
            for sign in [1,-1]:
                im=h if sign==1 else reflect(h,M)
                for _ in range(4):
                    for ab in affected[sign]:merge(out[ci,ab],im)
                    im=rotate(im,M)
            if len(processed)%20==0:print('INTERVAL '+json.dumps(dict(ci=ci,k=k,processed=len(processed),low_runs=nr,cpu=time.process_time()-start)),flush=True)
        assert cursor==F(cl['chain_end']) and cursor>=ANGLE_BOUNDS[17][1]
        history.append(dict(class_index=ci,processed_intervals=processed,low_runs=nr))
    records=[]
    for ci in range(len(gamma)):
        for ab in bands:
            for x in range(N):
                for y in range(N):
                    b=out[ci,ab,x,y]
                    if b[0]<=b[1] and b[2]<=b[3]:records.append(dict(pose=[ci,ab,x,y],fine_bounds=b.tolist()))
    old=json.load(open('data/charge_grid_0_angle_ends_domains.json'));lookup={tuple(r['pose']):r['fine_bounds'] for r in records};changed=[];empty=[]
    from class_pose_cover import T
    for i,pv in enumerate(old['pose_classes']):
        if pv[1] not in bands:continue
        if tuple(pv) not in lookup:empty.append(i);continue
        limits=[F(x)*T/M for x in lookup[tuple(pv)]];parts=[]
        for piece in old['pose_pieces'][i]:
            b=[[F(v) for v in axis] for axis in piece]
            for axis in [0,1]:b[axis]=[max(b[axis][0],limits[2*axis]),min(b[axis][1],limits[2*axis+1])]
            if all(lo<=hi for lo,hi in b):parts.append(b)
        if not parts:empty.append(i);continue
        old['pose_pieces'][i]=[[[str(v) for v in axis] for axis in b] for b in parts]
        box=[[str(min(b[j][0] for b in parts)),str(max(b[j][1] for b in parts))] for j in range(3)]
        if box!=old['pose_outer_bounds'][i]:changed.append(i);old['pose_outer_bounds'][i]=box
    empty=sorted(set(empty)-set(old['empty_indices']))
    old['empty_indices']=sorted(set(old['empty_indices']+empty));old['low_charge_envelope']=dict(source_certificate_sha256=sha(cp),source_domains='data/charge_grid_0_angle_ends_domains.json',source_domains_sha256=sha('data/charge_grid_0_angle_ends_domains.json'),fine_grid=M,complete_angle_bands=bands,changed_indices=changed,additional_empty_indices=empty,evidence='rational construction; independent replay required')
    Path('data',a.tag+'_domains.json').write_text(json.dumps(old))
    context=json.load(open('data/charge_grid_0_exact_full.json'))
    report={k:context[k] for k in ['T','angle_bounds','classes','profile','gamma_units','budget_units','gap_units']}
    report.update(type='rational_low_charge_pose_envelope_pilot_v1',evidence='rational construction; independent replay required',complete_angle_bands=bands,full_angle_chain=set(bands)==set(range(18)),source_certificate_sha256=sha(cp),fine_grid=M,grid=N,records=records,history=history,changed_outer_boxes=len(changed),additional_empty_poses=len(empty),domains='data/'+a.tag+'_domains.json',cpu=time.process_time()-start,whole_test_node_closed=False)
    Path('data',a.tag+'.json').write_text(json.dumps(report,indent=2));print('RESULT '+json.dumps({k:v for k,v in report.items() if k not in ['records','history','classes']}),flush=True)

if __name__=='__main__':main()
