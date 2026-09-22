from core import *
import itertools
# (i) non-tight branch margins within contact pairs
worst=None
for i,j in itertools.combinations(range(N),2):
    vals=[]; tight=False
    for (o,q) in ((i,j),(j,i)):
        for m in range(4):
            G=branchG(o,m,q); vals.append((G,(o,m,q)))
    best=max(v[0] for v in vals)
    if best<EPS:   # contact pair
        nt=[v for v in vals if abs(v[0])>=EPS]
        mx=max(v[0] for v in nt)
        if worst is None or mx>worst[0]: worst=(mx,(i,j),[v[1] for v in nt if v[0]==mx])
print("largest NON-TIGHT branch value inside a contact pair: ",mp.nstr(worst[0],10)," at pair",worst[1],worst[2])
# (ii) smallest positive gap among non-contact pairs
g=[]
for i,j in itertools.combinations(range(N),2):
    best=max(branchG(o,m,q) for (o,q) in ((i,j),(j,i)) for m in range(4))
    if best>EPS: g.append((best,(i,j)))
g.sort(); print("smallest non-contact pair gap:",mp.nstr(g[0][0],10),"at",g[0][1])
# (iii) smallest positive wall margin
wm=[]
for q in range(N):
    for w in WALLS:
        v=min(wallg(q,w,k) for k in range(4))
        if v>EPS: wm.append((v,q,w))
wm.sort(); print("smallest positive wall margin:",mp.nstr(wm[0][0],10),"sq",wm[0][1],wm[0][2])
# (iv) gradient / Hessian / 3rd-derivative bounds on a ball of radius rho<=0.1
print()
print("Lipschitz data. For a vertex constraint g = n(phi).(a_q-a_o) + (1/sqrt2)cos(theta_q+chi-phi) - 1/2:")
print("  |dg/da| <= 1 each of the 4 position coords ; |dg/dtheta_q| <= 1/sqrt2 = 0.70711")
print("  |dg/dtheta_o| <= |a_q-a_o| + 1/sqrt2 .  max |a_q-a_o| over CONTACT pairs at z* :")
mx=0
for i,j in itertools.combinations(range(N),2):
    best=max(branchG(o,m,q) for (o,q) in ((i,j),(j,i)) for m in range(4))
    if best<EPS:
        d=((S[i]['x']-S[j]['x'])**2+(S[i]['y']-S[j]['y'])**2)**0.5
        mx=max(mx,d)
print("     ",mp.nstr(mx,10),"  so |dg/dtheta_o| <= ",mp.nstr(mx+2*mp.mpf('0.1')+1/mp.sqrt(2),8)," on the 0.1-ball")
Lg=1+1+mx+2*mp.mpf('0.1')+2/mp.sqrt(2)
print("  gradient 1-norm bound Lg <=",mp.nstr(Lg,8))
print("  (walls: |dg/da|<=1, |dg/dtheta|<=1/sqrt2, |dg/dL|<=1  -> 1-norm <= 2.7072)")
