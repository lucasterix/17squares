"""Independent geometry: rotated-square polygons, convex clipping, overlap area.
   Deliberately shares NO code with core.py's [SEP] implementation."""
import numpy as np
def sq_poly(a, th):
    c,s = np.cos(th), np.sin(th)
    R = np.array([[c,-s],[s,c]])
    V = np.array([[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]])
    return (V @ R.T) + np.asarray(a)
def cross2(a,b): return a[0]*b[1]-a[1]*b[0]
def clip(subject, clipper):
    out=[np.asarray(p,float) for p in subject]; n=len(clipper)
    for k in range(n):
        A=np.asarray(clipper[k],float); B=np.asarray(clipper[(k+1)%n],float); e=B-A
        inp=out; out=[]
        if not inp: return []
        S=inp[-1]
        for E in inp:
            cS,cE = cross2(e,S-A), cross2(e,E-A)
            if cE>=0.0:
                if cS<0.0: out.append(S+(cS/(cS-cE))*(E-S))
                out.append(E)
            elif cS>=0.0: out.append(S+(cS/(cS-cE))*(E-S))
            S=E
    return out
def poly_area(P):
    if len(P)<3: return 0.0
    P=np.array(P); x,y=P[:,0],P[:,1]
    return 0.5*abs(np.dot(x,np.roll(y,-1))-np.dot(y,np.roll(x,-1)))
def overlap_area(a1,t1,a2,t2): return poly_area(clip(sq_poly(a1,t1), sq_poly(a2,t2)))
