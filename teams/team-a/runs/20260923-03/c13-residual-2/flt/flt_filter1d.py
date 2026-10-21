# HEURISTIC: pass rate of the 1-D column filter (depends on x and tilt only; heights irrelevant for lengths).
# need_k(a) >= 1 if some T chord on x=a+ks is longer than d (then it meets J); >= RS need; PW sum <= 3.
import math, random, sys
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d; g=V-4
def chlen(t,u):
    c=math.cos(t); sn=math.sin(t); w=c+sn
    if abs(u)>=w/2: return 0.0
    return min(1/c,(w/2-abs(u))/(sn*c))
def passes(X,Tt,N=24):
    for i in range(N):
        a=d+h*(i+0.5)/N; tot=0
        for k in range(4):
            c=a+k*s; chs=[chlen(t,c-x) for x,t in zip(X,Tt)]
            sm=sum(chs); need=0
            if any(ch>d for ch in chs): need=1
            if sm>g: need=max(need,math.ceil(sm-g))
            tot+=need
        if tot>3: return False
    return True
rnd=random.Random(1); cnt=0; M=int(sys.argv[1])
tl=[11.18,8.7,6.2,0.9]
for it in range(M):
    Tt=[math.radians(rnd.uniform(tl[j],12)) for j in range(4)]
    X=[rnd.uniform((math.cos(t)+math.sin(t))/2,V-(math.cos(t)+math.sin(t))/2) for t in Tt]
    if passes(X,Tt): cnt+=1
print('pass fraction',cnt/M)
