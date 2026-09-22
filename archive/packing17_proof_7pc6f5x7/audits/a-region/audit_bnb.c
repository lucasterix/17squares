/* INDEPENDENT AUDIT PROVER for T1''.
   Written from scratch.  Shares only the mathematical problem with the target's corner_bnb.c;
   every computational ingredient is deliberately DIFFERENT:

     target                                   this auditor
     ------                                   ------------
     dist(0,Q) = max over 8 support dirs      dist(0,Q)^2 = min over the 4 EDGES of the squared
                                              distance from 0 to the segment  (|edge|=1 so the
                                              projection parameter needs no division)
     disjointness via the Minkowski-octagon   disjointness via plain SAT on the 4 edge normals,
     offset formula (1+W(d))/2                computed from the interval hulls of the 8 vertices
     domain a,b in [0,r] (box)                domain a^2+b^2 <= r^2 (disc; still complete, and
                                              strictly smaller)
     leaves <= 20 silently tolerated          ANY unresolved leaf => FAIL, exit code 1

   Claim(r):  there are NO two unit squares in the closed quadrant [0,inf)^2 with disjoint
   interiors and dist(0,Q_1) <= r and dist(0,Q_2) <= r.

   Parametrisation:  square = (a,b,m),  a,b >= 0 wall gaps, m = tan(t/2) in [0,1] <-> t in [0,pi/2].
   C = (1-m^2)/(1+m^2), S = 2m/(1+m^2), w = C+S, centre = (a+w/2, b+w/2).
   Everything is RATIONAL in (a,b,m); double interval arithmetic with nextafter outward rounding.

   Completeness of the domain:  Q subset {x>=a} cap {y>=b}, so the nearest point x* of Q obeys
   x*_1>=a, x*_2>=b, hence a^2+b^2 <= |x*|^2 = dist(0,Q)^2 <= r^2.   No case is omitted.

   usage:  ./audit_bnb r tol maxbox [a1lo]        (a1lo<0 = deliberately FALSE control)
*/
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>

typedef struct { double lo, hi; } I;
static inline double dn(double x){ return nextafter(x,-INFINITY); }
static inline double up(double x){ return nextafter(x, INFINITY); }
static inline I mk(double a,double b){ I r; r.lo=a; r.hi=b; return r; }
static inline I icon(double a){ return mk(a,a); }
static inline I ADD(I a,I b){ return mk(dn(a.lo+b.lo), up(a.hi+b.hi)); }
static inline I SUB(I a,I b){ return mk(dn(a.lo-b.hi), up(a.hi-b.lo)); }
static inline I NEG(I a){ return mk(-a.hi,-a.lo); }
static inline I MUL(I a,I b){
  double p1=a.lo*b.lo,p2=a.lo*b.hi,p3=a.hi*b.lo,p4=a.hi*b.hi;
  return mk(dn(fmin(fmin(p1,p2),fmin(p3,p4))), up(fmax(fmax(p1,p2),fmax(p3,p4)))); }
static inline I DIV(I a,I b){ /* 0 not in b */
  double p1=a.lo/b.lo,p2=a.lo/b.hi,p3=a.hi/b.lo,p4=a.hi/b.hi;
  return mk(dn(fmin(fmin(p1,p2),fmin(p3,p4))), up(fmax(fmax(p1,p2),fmax(p3,p4)))); }
static inline I SCL(I a,double k){ return MUL(a,icon(k)); }
static inline I MINI(I a,I b){ return mk(fmin(a.lo,b.lo), fmin(a.hi,b.hi)); }
static inline I MAXI(I a,I b){ return mk(fmax(a.lo,b.lo), fmax(a.hi,b.hi)); }
static inline I CLAMP01(I a){ return mk(fmin(fmax(a.lo,0.0),1.0), fmin(fmax(a.hi,0.0),1.0)); }

/* one square: interval hull of its 4 vertices, the two unit edge normals, and the centre */
typedef struct { I V[4][2]; I nx[2], ny[2]; I cx, cy; } SQV;

static SQV build(I a, I b, I m){
  SQV q;
  I one=icon(1.0), m2=MUL(m,m), den=ADD(one,m2);
  I C=DIV(SUB(one,m2),den);            /* cos t */
  I S=DIV(SCL(m,2.0),den);             /* sin t */
  I w=ADD(C,S);
  I cx=ADD(a,SCL(w,0.5)), cy=ADD(b,SCL(w,0.5));
  I e1x=SCL(C,0.5), e1y=SCL(S,0.5);    /* half edge vector 1 */
  I e2x=SCL(NEG(S),0.5), e2y=SCL(C,0.5);
  int k=0;
  for(int s1=-1;s1<=1;s1+=2) for(int s2=-1;s2<=1;s2+=2){
    q.V[k][0]=ADD(cx, ADD(SCL(e1x,s1), SCL(e2x,s2)));
    q.V[k][1]=ADD(cy, ADD(SCL(e1y,s1), SCL(e2y,s2)));
    k++;
  }
  q.nx[0]=C;      q.ny[0]=S;
  q.nx[1]=NEG(S); q.ny[1]=C;
  q.cx=cx; q.cy=cy;
  return q;
}

/* rigorous ENCLOSURE of dist(0,Q)^2 = min over the 4 edges of |P + clamp(-(P.d),0,1) d|^2 .
   The origin is never in the interior of Q when a,b>=0, so this equals dist^2 exactly. */
static I dist2(SQV q){
  /* vertex order from the (s1,s2) loop: (--),(-+),(+-),(++) with s1 on e1, s2 on e2.
     the cyclic order of the square is  (--),(-+),(++),(+-)  */
  int cyc[4]={0,1,3,2};
  I best=mk(INFINITY,INFINITY);
  for(int k=0;k<4;k++){
    int i=cyc[k], j=cyc[(k+1)&3];
    I Px=q.V[i][0], Py=q.V[i][1];
    I dx=SUB(q.V[j][0],Px), dy=SUB(q.V[j][1],Py);      /* |d| = 1 exactly (unit square edge) */
    I s=CLAMP01(NEG(ADD(MUL(Px,dx),MUL(Py,dy))));
    I px=ADD(Px,MUL(s,dx)), py=ADD(Py,MUL(s,dy));
    I d2=ADD(MUL(px,px),MUL(py,py));
    best=MINI(best,d2);
  }
  return best;
}

/* 1 iff the two squares' interiors PROVABLY intersect for EVERY parameter point in the box.
   Support-function form: on axis n the two slabs are <c_i,n> +- h_i(n),
   h_i(n) = (|<u_i,n>| + |<v_i,n>|)/2  computed FROM THE ACTUAL NORMALS -- the target's
   "all eight Minkowski facet offsets are equal to (1+W(d))/2" identity is NOT assumed here. */
static inline I IABS(I a){ if(a.lo>=0) return a; if(a.hi<=0) return NEG(a);
  return mk(0.0, fmax(-a.lo,a.hi)); }
static int always_overlap_sup(SQV q1, SQV q2){
  I dcx=SUB(q2.cx,q1.cx), dcy=SUB(q2.cy,q1.cy);
  I nxs[4], nys[4];
  nxs[0]=q1.nx[0]; nys[0]=q1.ny[0];
  nxs[1]=q1.nx[1]; nys[1]=q1.ny[1];
  nxs[2]=q2.nx[0]; nys[2]=q2.ny[0];
  nxs[3]=q2.nx[1]; nys[3]=q2.ny[1];
  for(int k=0;k<4;k++){
    I nx=nxs[k], ny=nys[k];
    I proj=IABS(ADD(MUL(dcx,nx),MUL(dcy,ny)));
    I h1=SCL(ADD(IABS(ADD(MUL(q1.nx[0],nx),MUL(q1.ny[0],ny))),
                 IABS(ADD(MUL(q1.nx[1],nx),MUL(q1.ny[1],ny)))),0.5);
    I h2=SCL(ADD(IABS(ADD(MUL(q2.nx[0],nx),MUL(q2.ny[0],ny))),
                 IABS(ADD(MUL(q2.nx[1],nx),MUL(q2.ny[1],ny)))),0.5);
    I hh=ADD(h1,h2);
    /* separated on axis k  <=>  proj >= h1+h2.  Overlap for all params needs proj < h1+h2. */
    if(!(proj.hi < hh.lo)) return 0;
  }
  return 1;
}

/* 1 iff the two squares' interiors PROVABLY intersect for EVERY parameter point in the box */
static int always_overlap(SQV q1, SQV q2){
  I nxs[4], nys[4];
  nxs[0]=q1.nx[0]; nys[0]=q1.ny[0];
  nxs[1]=q1.nx[1]; nys[1]=q1.ny[1];
  nxs[2]=q2.nx[0]; nys[2]=q2.ny[0];
  nxs[3]=q2.nx[1]; nys[3]=q2.ny[1];
  for(int k=0;k<4;k++){
    I lo1=mk(INFINITY,INFINITY), hi1=mk(-INFINITY,-INFINITY);
    I lo2=mk(INFINITY,INFINITY), hi2=mk(-INFINITY,-INFINITY);
    for(int v=0;v<4;v++){
      I p1=ADD(MUL(q1.V[v][0],nxs[k]),MUL(q1.V[v][1],nys[k]));
      I p2=ADD(MUL(q2.V[v][0],nxs[k]),MUL(q2.V[v][1],nys[k]));
      lo1=MINI(lo1,p1); hi1=MAXI(hi1,p1);
      lo2=MINI(lo2,p2); hi2=MAXI(hi2,p2);
    }
    /* separated on this axis  <=>  hi1 <= lo2  or  hi2 <= lo1.
       to PROVE overlap on this axis for all params:  lo2 - hi1 < 0  and  lo1 - hi2 < 0
       using the worst case: ub(lo2) - lb(hi1) < 0  and  ub(lo1) - lb(hi2) < 0            */
    if(!(lo2.hi < hi1.lo)) return 0;
    if(!(lo1.hi < hi2.lo)) return 0;
  }
  return 1;
}

typedef struct { double lo[6], hi[6]; } BOX;
static double R, R2;
static long nbox=0, nleaf=0;
static int use_sym=1;        /* WLOG a1<=a2 by relabelling the two squares (valid only when the
                                two squares have the SAME domain, i.e. the control knob is off) */
static BOX witness; static int have_wit=0;

static int prune(BOX B){
  if(use_sym && B.lo[0] > B.hi[3]) return 1;   /* a1 > a2 everywhere in the box: relabelled copy */
  I a1=mk(B.lo[0],B.hi[0]), b1=mk(B.lo[1],B.hi[1]), m1=mk(B.lo[2],B.hi[2]);
  I a2=mk(B.lo[3],B.hi[3]), b2=mk(B.lo[4],B.hi[4]), m2=mk(B.lo[5],B.hi[5]);
  /* domain cut a^2+b^2 <= r^2 (rigorous: a^2+b^2 <= dist^2 <= r^2) */
  I s1=ADD(MUL(a1,a1),MUL(b1,b1)); if(s1.lo>R2) return 1;
  I s2=ADD(MUL(a2,a2),MUL(b2,b2)); if(s2.lo>R2) return 1;
  SQV q1=build(a1,b1,m1), q2=build(a2,b2,m2);
  I D1=dist2(q1); if(D1.lo>R2) return 1;
  I D2=dist2(q2); if(D2.lo>R2) return 1;
  if(always_overlap_sup(q1,q2)) return 1;
  if(always_overlap(q1,q2)) return 1;
  return 0;
}

int main(int argc,char**argv){
  if(argc>1 && strcmp(argv[1],"eval")==0){
    double v[6]; for(int i=0;i<6;i++) v[i]=atof(argv[2+i]);
    SQV q1=build(icon(v[0]),icon(v[1]),icon(v[2]));
    SQV q2=build(icon(v[3]),icon(v[4]),icon(v[5]));
    I D1=dist2(q1), D2=dist2(q2);
    printf("dist1=%.15f dist2=%.15f always_overlap=%d\n",
           sqrt(fmax(D1.lo,0)), sqrt(fmax(D2.lo,0)), always_overlap(q1,q2));
    for(int k=0;k<4;k++) printf("  V1[%d]=(%.12f,%.12f)  V2[%d]=(%.12f,%.12f)\n",
        k,q1.V[k][0].lo,q1.V[k][1].lo,k,q2.V[k][0].lo,q2.V[k][1].lo);
    return 0;
  }
  if(argc<2){ fprintf(stderr,"usage: audit_bnb r tol maxbox [a1lo]\n"); return 4; }
  R=atof(argv[1]); R2=R*R;
  double tol = argc>2?atof(argv[2]):1e-4;
  long maxbox = argc>3?atol(argv[3]):400000000L;
  double a1lo = argc>4?atof(argv[4]):0.0;
  if(a1lo!=0.0) use_sym=0;                     /* asymmetric domain: the relabelling is not valid */
  long cap=8000000;
  BOX *st=malloc(sizeof(BOX)*cap); long sp=0;
  BOX B0;
  B0.lo[0]=a1lo; B0.hi[0]=R; B0.lo[1]=0; B0.hi[1]=R; B0.lo[2]=0; B0.hi[2]=1;
  B0.lo[3]=0;    B0.hi[3]=R; B0.lo[4]=0; B0.hi[4]=R; B0.lo[5]=0; B0.hi[5]=1;
  st[sp++]=B0;
  while(sp>0){
    if(nbox>maxbox){ printf("FAIL_BOXLIMIT boxes=%ld leaves=%ld\n",nbox,nleaf); return 2; }
    BOX B=st[--sp]; nbox++;
    if(prune(B)) continue;
    int k=-1; double bw=-1;
    for(int i=0;i<6;i++){ double w=B.hi[i]-B.lo[i]; if(w>bw){bw=w;k=i;} }
    if(bw<tol){
      nleaf++;
      if(!have_wit){ witness=B; have_wit=1; }
      continue;                       /* recorded, NOT swept under the rug: see the exit below */
    }
    double mid=0.5*(B.lo[k]+B.hi[k]);
    BOX Lb=B,Hb=B; Lb.hi[k]=mid; Hb.lo[k]=mid;
    if(sp+2>=cap){ printf("FAIL_STACK boxes=%ld leaves=%ld\n",nbox,nleaf); return 3; }
    st[sp++]=Lb; st[sp++]=Hb;
  }
  if(nleaf>0){
    printf("FAIL_UNRESOLVED r=%.9f boxes=%ld leaves=%ld  first witness "
           "a1=%.9f b1=%.9f m1=%.9f a2=%.9f b2=%.9f m2=%.9f\n",
           R,nbox,nleaf,witness.lo[0],witness.lo[1],witness.lo[2],
           witness.lo[3],witness.lo[4],witness.lo[5]);
    return 1;
  }
  printf("PROVED r=%.9f boxes=%ld leaves=%ld (coverage %ld/%ld resolved, 0 unresolved)\n",
         R,nbox,nleaf,nbox,nbox);
  return 0;
}
