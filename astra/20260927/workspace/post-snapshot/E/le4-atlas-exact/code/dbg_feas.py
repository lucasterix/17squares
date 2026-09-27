import sys; sys.path.insert(0,'/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact/code')
from polish import *
A_=load_atlas(); v=A_[int(sys.argv[1])]
info,xm,eqs=polish(v['P'],v['L']); n=17
Xp=[(to_fr(xm[3*i]),to_fr(xm[3*i+1]),to_fr(xm[3*i+2])) for i in range(n)]; Lp=to_fr(xm[-1]); s=Fr(1)+Fr(1,10**30)
Ls=A(s*Lp); Z=[(A(s*a),A(s*b)) for (a,b,t) in Xp]; TH=[A(t) for (a,b,t) in Xp]; CS=[(t.cos(),t.sin()) for t in TH]
for i in range(n):
    c,sn=CS[i]
    for e1,e2 in CORN:
        vx=Z[i][0]+(e1*c-e2*sn)/2; vy=Z[i][1]+(e1*sn+e2*c)/2
        for nm,g in (('x0',vx),('y0',vy),('xL',Ls-vx),('yL',Ls-vy)):
            if not (g>0): print('wall fail',i,nm,g.str(5,radius=True) if hasattr(g,'str') else g)
for i in range(n):
    for j in range(i+1,n):
        dx,dy=Z[j][0]-Z[i][0],Z[j][1]-Z[i][1]
        if dx*dx+dy*dy-2>0: continue
        r=TH[i]-TH[j]; rho=(1+abs(r.cos())+abs(r.sin()))/2
        vals=[abs(ux*dx+uy*dy)-rho for (c,sn) in (CS[i],CS[j]) for (ux,uy) in ((c,sn),(-sn,c))]
        if not any(x>0 for x in vals): print('pair fail',i,j,[x.str(5,radius=True) for x in vals])
print(info)
