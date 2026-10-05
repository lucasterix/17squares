"""NUMERISCH: alle niedrigen Anordnungszellen, kein K-best-Ersatz."""
import numpy as np
import numba as nb
from sweep import _inc, add_sentinel
from anchor_lp import box_lines

@nb.njit(cache=True)
def low_cells(u0,u1,v0,v1,w,vc,ulo,uhi,la,lb,ha,hb,thr,limit):
    nv=len(vc)-1;n=1
    while n<nv:n*=2
    tree=np.zeros(2*n);lazy=np.zeros(n)
    for i in range(nv,n):tree[n+i]=1e300
    for p in range(n-1,0,-1):tree[p]=min(tree[2*p],tree[2*p+1])
    ev=np.empty(2*len(w));typ=np.empty(len(ev),np.int64);idx=np.empty(len(ev),np.int64)
    for i in range(len(w)):
        ev[2*i]=u0[i];ev[2*i+1]=u1[i];typ[2*i]=0;typ[2*i+1]=1;idx[2*i:2*i+2]=i
    order=np.argsort(ev,kind='mergesort');vl=np.searchsorted(vc,v0);vr=np.searchsorted(vc,v1)
    out=np.empty((limit,5));used=0;k=0
    stackp=np.empty(128,np.int64);stackl=np.empty(128,np.int64);stackr=np.empty(128,np.int64);stacka=np.empty(128)
    while k<len(ev):
        e=ev[order[k]];j=k
        while j<len(ev) and ev[order[j]]==e:
            z=order[j];i=idx[z]
            if vr[i]>vl[i]:_inc(tree,lazy,n,vl[i],vr[i],w[i] if typ[z]==0 else -w[i])
            j+=1
        k=j
        if k>=len(ev):break
        enext=ev[order[k]]
        if enext<=ulo or e>=uhi:continue
        a=max(e,ulo);b=min(enext,uhi)
        pts=np.empty(4);pts[0]=a;pts[1]=b;np_=2
        if len(la)==2:
            for aa,bb in [(la,lb),(ha,hb)]:
                if aa[0]!=aa[1]:
                    z=(bb[1]-bb[0])/(aa[0]-aa[1])
                    if a<z<b:pts[np_]=z;np_+=1
        lo=1e300;hi=-1e300
        for z in pts[:np_]:
            l=-1e300;h=1e300
            for i in range(len(la)):l=max(l,la[i]*z+lb[i]);h=min(h,ha[i]*z+hb[i])
            lo=min(lo,l);hi=max(hi,h)
        if lo>hi:continue
        li=max(0,np.searchsorted(vc,lo,'right')-1);ri=min(nv-1,np.searchsorted(vc,hi,'left')-1)
        if ri<li:continue
        top=1;stackp[0]=1;stackl[0]=0;stackr[0]=n;stacka[0]=0
        runfirst=-1;runlast=-2;runmin=1e300
        while top:
            top-=1;p=stackp[top];l=stackl[top];r=stackr[top];add=stacka[top]
            if l>ri or r<=li or tree[p]+add>thr:continue
            if p>=n:
                val=tree[p]+add
                if l!=runlast+1 and runfirst>=0:
                    if used>=limit:return out[:used],True
                    out[used]=np.array([a,b,max(vc[runfirst],lo),min(vc[runlast+1],hi),runmin]);used+=1;runfirst=-1
                if runfirst<0:runfirst=l;runmin=val
                runlast=l;runmin=min(runmin,val)
            else:
                mid=(l+r)//2;add+=lazy[p]
                stackp[top]=2*p+1;stackl[top]=mid;stackr[top]=r;stacka[top]=add;top+=1
                stackp[top]=2*p;stackl[top]=l;stackr[top]=mid;stacka[top]=add;top+=1
        if runfirst>=0:
            if used>=limit:return out[:used],True
            out[used]=np.array([a,b,max(vc[runfirst],lo),min(vc[runlast+1],hi),runmin]);used+=1
    return out[:used],False

def enumerate_interval(system,W,L,iv,box,threshold,limit=250000):
    ll=box_lines(L,iv['theta'],iv['rf'],box)
    if ll is None:return np.empty((0,5)),False
    la,lb,ha,hb,ulo,uhi=ll
    u0,u1,v0,v1,w=system.fs.boxes(iv['theta'],iv['b'],W)
    u0,u1,v0,v1,w=add_sentinel(u0,u1,v0,v1,w,ulo,uhi)
    vc=np.unique(np.r_[v0,v1,-1e9,1e9])
    return low_cells(u0,u1,v0,v1,w,vc,ulo,uhi,la,lb,ha,hb,threshold,limit)
