# HEURISTIC: pairwise EDGE condition.  T_a anchored at corner (d,d), T_b at (s,d) (bottom edge of I^2).
# For phases with d < a < s and b within mu of the bottom edge, the far squares have count >= 1,
# so P3 forces count_a + count_b <= 1 there.  Scan offsets/signs for feasibility at given tilts.
import math, sys
s=3937/4000; V=11689/2500; d=V-4*s; h=s-d
def cnt(cx,cy,t,sg,a,b):
    n1=(math.cos(t),sg*math.sin(t)); n2=(-sg*math.sin(t),math.cos(t)); n=0
    for i in range(-1,3):
        for j in range(-1,3):
            px=a+i*s-cx; py=b+j*s-cy
            if abs(px*n1[0]+py*n1[1])<0.5 and abs(px*n2[0]+py*n2[1])<0.5: n+=1
    return n
def cands(t,kx,ky,ng):
    w=math.cos(t)+math.sin(t); r=(s*w-1)/2; out=[]
    if r<0: return out
    g=[-r+2*r*i/(ng-1) for i in range(ng)]
    for sg in (-1,1):
        n1=(math.cos(t),sg*math.sin(t)); n2=(-sg*math.sin(t),math.cos(t))
        for u in g:
            for v in g:
                out.append((sg,u,v,kx+s/2+u*n1[0]+v*n2[0],ky+s/2+u*n1[1]+v*n2[1]))
    return out
if __name__=='__main__':
    ta=math.radians(float(sys.argv[1])); tb=math.radians(float(sys.argv[2])); ng=int(sys.argv[3]); mu=float(sys.argv[4])
    NX=60; xs=[d+h*(i+0.5)/NX for i in range(NX)]; ys=[d+mu*(j+0.5)/3 for j in range(3)]
    A=cands(ta,d,d,ng); B=cands(tb,s,d,ng)
    pa=[[cnt(c[3],c[4],ta,c[0],x,y) for x in xs for y in ys] for c in A]
    pb=[[cnt(c[3],c[4],tb,c[0],x,y) for x in xs for y in ys] for c in B]
    feas=0; ex=None
    for i,ca in enumerate(A):
        for j,cb in enumerate(B):
            if all(p+q<=1 for p,q in zip(pa[i],pb[j])):
                feas+=1
                if ex is None: ex=(ca[:3],cb[:3])
    print('tilts',sys.argv[1],sys.argv[2],'pairs',len(A)*len(B),'feasible',feas,'example',ex)
