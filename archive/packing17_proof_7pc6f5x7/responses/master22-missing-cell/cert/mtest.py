from chord import *
C,S=F(3,5),F(4,5)
Q1=(s+g/2,s+g/2,C,S); Q2=(2*s+g/2,2*s+g/2,C,S)
print("== M+ on the certified witness ==")
ok,(E,Sk,bad,ob)=Mplus_check(Q1,Q2)
print("  M+ satisfied:",ok)
print("  Phi>=2 on:",[(k,kk,float(lo),float(hi),"len",float(hi-lo)) for k,kk,lo,hi in bad])
print("  ordering violations:",[(k,kk,float(u),float(v)) for k,kk,u,v in ob])
# f_gamma, f_g for this tilt
w=C+S; 
f_gam=w-gam*(w*w-1); f_g=w-g*(w*w-1)
print("  w=",w,"f_gamma=",f_gam,float(f_gam),"  f_g=",f_g,float(f_g),"  g=",float(g))
print("  f_gamma > g :", f_gam>g)
