"""Probe the thinnest leaves: (i) TRUE (unrobustified, eps=0) margin at exact rational angles inside the leaf,
(ii) which branch is critical, (iii) the geometry of the maximisers. Own code (myreplay). Floats for the eye only."""
import json, math
from fractions import Fraction as F
import myreplay as M
def deg(u): return math.degrees(2*math.atan(float(u)))
def true_margin(k,r,u1,u2):
    """eps=0 test at exact angles u1,u2 (degenerate boxes): returns worst margin and branch info"""
    uc1,e1,wmin1,wmax1,fmin1,fmax1=M.angle_data(u1,u1); uc2,e2,wmin2,wmax2,fmin2,fmax2=M.angle_data(u2,u2)
    assert e1==0 and e2==0
    R1=M.Region(k,r,uc1,e1,wmin1,wmax1,fmin1); R2=M.Region(k,r,uc2,e2,wmin2,wmax2,fmin2)
    if fmax1+fmax2<=D: return ('F<=D',None)
    if R1.empty or R2.empty or not R1.candidates() or not R2.candidates(): return ('empty',None)
    c1,s1=R1.c,R1.sn; c2,s2=R2.c,R2.sn
    Wc=abs(c1*c2+s1*s2)+abs(s1*c2-c1*s2); cn=F(1,2)+Wc/2
    res=[]
    for name,n in (('u1',(c1,s1)),('v1',(-s1,c1)),('u2',(c2,s2)),('v2',(-s2,c2))):
        for sg in (1,-1):
            nn=(sg*n[0],sg*n[1]); m1=R1.support(nn); m2=R2.support((-nn[0],-nn[1]))
            res.append((cn-m1-m2,name,sg))
    res.sort()
    return ('OK',res)
D=M.D
leaves=[json.loads(l) for l in open('../family-B/cert_k0r1.jsonl')]
th=sorted([L for L in leaves if L['status']=='OK'],key=lambda L:L['margin'])[:3]
for L in th:
    u1=(F(L['u1'][0]),F(L['u1'][1])); u2=(F(L['u2'][0]),F(L['u2'][1]))
    print("LEAF",L['u1'],L['u2'],"robust margin",L['margin'],f"th1=[{deg(u1[0]):.3f},{deg(u1[1]):.3f}] th2=[{deg(u2[0]):.3f},{deg(u2[1]):.3f}]")
    for a in (u1[0],(u1[0]+u1[1])/2,u1[1]):
        for b in (u2[0],(u2[0]+u2[1])/2,u2[1]):
            st,res=true_margin(0,1,a,b)
            if res: print(f"   true margin at ({deg(a):.4f},{deg(b):.4f}) deg: {float(res[0][0]):.6e} branch {res[0][1:]} ; next {float(res[1][0]):.4e} {res[1][1:]}")
            else: print("   ",st)
    # regime slack at centre
    a=(u1[0]+u1[1])/2; b=(u2[0]+u2[1])/2
    f1=M.fofw(M.wid(a)); f2=M.fofw(M.wid(b)); print(f"   f1+f2-D at centre = {float(f1+f2-D):.5f}  (w1={float(M.wid(a)):.5f}, w2={float(M.wid(b)):.5f})")
