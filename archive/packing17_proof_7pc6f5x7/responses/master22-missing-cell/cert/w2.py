from chord import *
C,S=F(3,5),F(4,5); w=C+S
f_gam=w-gam*(w*w-1); f_g=w-g*(w*w-1)
print("w=",w," f_gam=",f_gam,float(f_gam)," f_g=",f_g,float(f_g))
print("one-sided needs f_gam+f_g<=2g:",f_gam+f_g,float(f_gam+f_g),"<=",float(2*g),f_gam+f_g<=2*g)
dmin=(f_gam-g)/2          # min shift for one-sidedness
dmax_c=(g-f_g)/2          # max shift keeping {c>g} inside the gap
dmax_q=g/2-F(5,14)        # (++)-quadrant bound  (3/5+4/5)/... : (7/5)(g/2-d)>1/2
print("delta range: [",dmin,float(dmin),",  min(",float(dmax_c),",",float(dmax_q),") )")
for d in [F(1,125),F(7,1000),F(1,100),F(3,250)]:
    Q1=(s+g/2+d,   s+g/2+d,   C,S)
    Q2=(3*s+g/2-d, 3*s+g/2-d, C,S)
    hits=grid_hits(Q1)+grid_hits(Q2)
    ok,(E,Sk,bad,ob)=Mplus_check(Q1,Q2,verbose=False)
    print("\n delta=",d,float(d)," container:",in_container(Q1),in_container(Q2),
          " disjoint:",sat_disjoint_sq(Q1,Q2)," gridhits:",hits)
    print("   E=",[(float(a),float(b)) for a,b in E])
    for k in range(4): print("    S_%d"%k,[(float(a),float(b)) for a,b in Sk[k]])
    print("   M+ ok:",ok," Phi>=2 on:",[(k,kk,float(hi-lo)) for k,kk,lo,hi in bad]," ordbad:",ob)
