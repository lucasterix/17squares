# HEURISTIC float discovery only: 1D row-sum LP (RS-LP) feasibility for four T squares via DFS on a y-grid.
import math, sys
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d; g=V-4
def chord(t,u):
    c=math.cos(t); sn=math.sin(t); u=abs(u); w=c+sn
    if u<=(c-sn)/2: return 1/c
    if u>=w/2: return 0.0
    return (w/2-u)/(sn*c)
NL=12
lines=[]
for l in range(4):
    for j in range(NL+1):
        lines.append((l, l*s+d+h*j/NL))
def run(tdeg, m, step=0.01, slack=0.0):
    ts=[math.radians(x) for x in tdeg]
    caps=[V-4+m[l]+slack for l,c in lines]
    profiles=[]
    for t in ts:
        w=math.cos(t)+math.sin(t)
        ys=[]; y=w/2
        while y<=V-w/2+1e-12:
            prof=[chord(t,c-y) for l,c in lines]
            if all(p<=cap for p,cap in zip(prof,caps)): ys.append((y,prof))
            y+=step
        profiles.append(ys)
    sols=[]
    def dfs(i, acc, chosen):
        if i==len(ts):
            sols.append(list(chosen)); return len(sols)>=3
        for y,prof in profiles[i]:
            if i>0 and tdeg[i]==tdeg[i-1] and y<chosen[-1]-1e-12: continue
            na=[a+p for a,p in zip(acc,prof)]
            if all(a<=cap for a,cap in zip(na,caps)):
                chosen.append(y)
                if dfs(i+1,na,chosen): return True
                chosen.pop()
        return False
    dfs(0,[0.0]*len(lines),[])
    return sols
if __name__=='__main__':
    tdeg=[float(x) for x in sys.argv[1].split(',')]
    step=float(sys.argv[2]) if len(sys.argv)>2 else 0.01
    ms=set()
    import itertools
    for m in itertools.product(range(4),repeat=4):
        if sum(m)==3:
            if tuple(reversed(m)) in ms: continue
            ms.add(m)
    for m in sorted(ms):
        sols=run(tdeg,m,step)
        print(m, 'FEASIBLE' if sols else 'none', [ [round(y,3) for y in so] for so in sols[:1]])
