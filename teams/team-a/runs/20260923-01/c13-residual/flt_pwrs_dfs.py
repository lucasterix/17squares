# HEURISTIC float discovery only: phase-wise row-sum relaxation PW-RS (pattern free):
# for every phase b in (d,s): sum_l ceil( sum_i chord_i(b+l s) - gamma )^+ <= 3.
import math, sys
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d; g=V-4
def chord(t,u):
    c=math.cos(t); sn=math.sin(t); u=abs(u); w=c+sn
    if u<=(c-sn)/2: return 1/c
    if u>=w/2: return 0.0
    return (w/2-u)/(sn*c)
NB=int(sys.argv[3]) if len(sys.argv)>3 else 16
phases=[d+h*(j+0.5)/NB for j in range(NB)]
def need(tot):
    e=tot-g
    return 0 if e<=1e-12 else math.ceil(e-1e-12)
def run(tdeg, step):
    ts=[math.radians(x) for x in tdeg]
    profs=[]
    for t in ts:
        w=math.cos(t)+math.sin(t); ys=[]; y=w/2
        while y<=V-w/2+1e-12:
            ys.append((y,[[chord(t,b+l*s-y) for l in range(4)] for b in phases])); y+=step
        profs.append(ys)
    sol=[]
    def ok(acc):
        return all(sum(need(x) for x in row)<=3 for row in acc)
    def dfs(i,acc,ch):
        if i==len(ts): sol.append(list(ch)); return True
        for y,p in profs[i]:
            if i>0 and tdeg[i]==tdeg[i-1] and y<ch[-1]-1e-12: continue
            na=[[a+q for a,q in zip(ra,rp)] for ra,rp in zip(acc,p)]
            if ok(na):
                ch.append(y)
                if dfs(i+1,na,ch): return True
                ch.pop()
        return False
    dfs(0,[[0.0]*4 for _ in phases],[])
    return sol
tdeg=[float(x) for x in sys.argv[1].split(',')]
step=float(sys.argv[2]) if len(sys.argv)>2 else 0.02
sol=run(tdeg,step)
print(tdeg, 'FEASIBLE' if sol else 'none', [round(y,3) for y in sol[0]] if sol else '')
