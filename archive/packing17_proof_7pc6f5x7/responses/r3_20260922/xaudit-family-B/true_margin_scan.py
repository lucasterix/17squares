"""Global scan: TRUE (eps=0) SAT margin at the centre angle pair of every certified OK leaf, per cell; reports the global
minimum (how far the whole class is from admitting a disjoint pair, in the SAT metric). Eye only; exact Fractions inside."""
import json, sys, math
from fractions import Fraction as F
from multiprocessing import Pool
import myreplay as M
D=M.D
def tm(args):
    k,r,u1,u2=args
    a=(F(u1[0])+F(u1[1]))/2; b=(F(u2[0])+F(u2[1]))/2
    uc1,e1,wmin1,wmax1,fmin1,fmax1=M.angle_data(a,a); uc2,e2,wmin2,wmax2,fmin2,fmax2=M.angle_data(b,b)
    if fmax1+fmax2<=D: return (k,r,None,'F<=D',a,b)
    R1=M.Region(k,r,uc1,e1,wmin1,wmax1,fmin1); R2=M.Region(k,r,uc2,e2,wmin2,wmax2,fmin2)
    if R1.empty or R2.empty or not R1.candidates() or not R2.candidates(): return (k,r,None,'empty',a,b)
    c1,s1=R1.c,R1.sn; c2,s2=R2.c,R2.sn
    cn=F(1,2)+(abs(c1*c2+s1*s2)+abs(s1*c2-c1*s2))/2
    worst=None
    for n in ((c1,s1),(-s1,c1),(c2,s2),(-s2,c2)):
        for sg in (1,-1):
            nn=(sg*n[0],sg*n[1]); m=cn-R1.support(nn)-R2.support((-nn[0],-nn[1]))
            if worst is None or m<worst: worst=m
    return (k,r,float(worst),'OK',a,b)
if __name__=="__main__":
    tasks=[]
    for k in range(4):
        for r in range(4):
            for l in open(f'../family-B/cert_k{k}r{r}.jsonl'):
                L=json.loads(l)
                if L['status']=='OK': tasks.append((k,r,L['u1'],L['u2']))
    best={}; cnt={}; done=0
    with Pool(8) as pool:
        for (k,r,m,st,a,b) in pool.imap_unordered(tm,tasks,chunksize=16):
            done+=1; cnt[(k,r)]=cnt.get((k,r),0)+1
            if m is not None and ((k,r) not in best or m<best[(k,r)][0]): best[(k,r)]=(m,math.degrees(2*math.atan(float(a))),math.degrees(2*math.atan(float(b))))
    print(f"scanned {done}/{len(tasks)} leaf centres")
    for key in sorted(best): print(f"cell {key}: leaves {cnt[key]} min TRUE margin {best[key][0]:.5f} at angles ({best[key][1]:.3f},{best[key][2]:.3f}) deg")
    print("GLOBAL min true margin over leaf centres:", min(v[0] for v in best.values()))
