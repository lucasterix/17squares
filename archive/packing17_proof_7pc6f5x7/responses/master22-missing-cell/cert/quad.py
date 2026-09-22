import sympy as sp
V=sp.Rational(11689,2500); s=sp.Rational(3937,4000)
g=V-4*s; gam=V-4; w=sp.symbols('w',positive=True)
r2=sp.sqrt(2)
print("g=",g," gam=",gam," gam+g=",sp.nsimplify(gam+g))
# (B) sqrt2-gam > g ?
print("sqrt2-gam-g =",sp.simplify(r2-gam-g), sp.N(r2-gam-g,20))
# (A) g>1/sqrt2
print("g-1/sqrt2 =",sp.N(g-1/r2,20))
# f_gam, f_g as functions of w  (sin2t=w^2-1)
f_gam=w-gam*(w**2-1); f_g=w-g*(w**2-1)
# ONE-SIDED condition f_gam+f_g<=2g
P=sp.expand(sp.simplify((2*g-(f_gam+f_g))*(-5000)))   # =7071w^2-10000w+315
print("one-sided poly (>=0 iff one-sided possible):",sp.expand(7071*w**2-10000*w+315),
      " matches:",sp.simplify(P-(7071*w**2-10000*w+315))==0)
rts=sp.solve(sp.Eq(7071*w**2-10000*w+315,0),w)
w1=[r for r in rts if sp.N(r)>1][0]
print("w1 =",sp.nsimplify(w1)," =",sp.N(w1,20))
print("  1/g =",sp.N(1/g,20),"   sqrt2 =",sp.N(r2,20))
print("  1/g < w1 < sqrt2 :",sp.N(1/g)<sp.N(w1)<sp.N(r2))
tilt1=sp.N(sp.acos(w1/r2)*180/sp.pi,10)
print("  corresponding tilt window: [45 - %s, 45] deg"%tilt1)
# gap index i in {0,4} exclusion:  need g w^2-2w+g>=0 on [1,sqrt2]
q=g*w**2-2*w+g
print("q(1)=",sp.N(q.subs(w,1),15),"  q(sqrt2)=",sp.N(q.subs(w,r2),15),
      "  max on [1,sqrt2] =",sp.N(sp.Max(q.subs(w,1),q.subs(w,r2)),15))
print("  q<0 on all of [1,sqrt2] (convex, neg at both ends):",
      sp.N(q.subs(w,1))<0 and sp.N(q.subs(w,r2))<0)
# grid-avoidance necessary condition w>=1/g  (f_g<=g)
print("f_g(w)<=g  iff  w>=1/g :", sp.factor(sp.simplify(g-f_g)))
