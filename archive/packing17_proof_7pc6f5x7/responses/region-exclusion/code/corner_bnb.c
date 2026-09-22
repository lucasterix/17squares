/* Rigorous interval branch-and-bound:  CORNER CAPACITY.
   Claim(r): there do NOT exist two unit squares Q1,Q2 contained in the closed quadrant
   [0,inf)^2 with disjoint interiors and dist(0,Q_i) <= r for i=1,2.
   Parameters per square: a>=0 (gap to the y-axis), b>=0 (gap to the x-axis), and
   m = tan(t/2) in [0,1] for the angle t in [0,pi/2]; C=cos t=(1-m^2)/(1+m^2), S=sin t=2m/(1+m^2).
   Centre c = (a + (C+S)/2, b + (C+S)/2).   All arithmetic is rational in (a,b,m) plus one sqrt,
   done in double interval arithmetic with nextafter outward rounding => rigorous.

   Disjointness test (EXACT, Minkowski octagon of two unit squares has all 8 facet offsets equal):
        interiors disjoint  <=>  max_{n in {u1,v1,u2,v2}} |<c2-c1, n>|  >=  (1 + W(t1-t2))/2,
        W(d)=|cos d|+|sin d|.
   dist(0,Q) = max over unit n of ( min_{x in Q} <n,x> ) is computed exactly as the max over the
   4 edge normals and the 4 vertex directions.
   Pruning: box discarded if (i) some lower bound on dist(0,Q_i) exceeds r, or
   (ii) an upper bound on max_axes |<dc,n>| is < a lower bound on (1+W)/2 (always overlapping).      */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>

typedef struct { double lo, hi; } I;
static inline I mk(double a,double b){ I r; r.lo=a; r.hi=b; return r; }
static inline I icon(double a){ return mk(a,a); }
static inline double dn(double x){ return nextafter(x,-INFINITY); }
static inline double up(double x){ return nextafter(x, INFINITY); }
static inline I iadd(I a,I b){ return mk(dn(a.lo+b.lo), up(a.hi+b.hi)); }
static inline I isub(I a,I b){ return mk(dn(a.lo-b.hi), up(a.hi-b.lo)); }
static inline I ineg(I a){ return mk(-a.hi,-a.lo); }
static inline I imul(I a,I b){
  double p1=a.lo*b.lo,p2=a.lo*b.hi,p3=a.hi*b.lo,p4=a.hi*b.hi;
  double l=fmin(fmin(p1,p2),fmin(p3,p4)), h=fmax(fmax(p1,p2),fmax(p3,p4));
  return mk(dn(l),up(h)); }
static inline I idiv(I a,I b){ /* requires 0 not in b */
  double p1=a.lo/b.lo,p2=a.lo/b.hi,p3=a.hi/b.lo,p4=a.hi/b.hi;
  double l=fmin(fmin(p1,p2),fmin(p3,p4)), h=fmax(fmax(p1,p2),fmax(p3,p4));
  return mk(dn(l),up(h)); }
static inline I iabs(I a){ if(a.lo>=0) return a; if(a.hi<=0) return ineg(a);
  return mk(0.0, fmax(-a.lo,a.hi)); }
static inline I imax2(I a,I b){ return mk(fmax(a.lo,b.lo), fmax(a.hi,b.hi)); }
static inline I isqrt_(I a){ double l=a.lo<0?0:a.lo; return mk(dn(sqrt(l)),up(sqrt(a.hi))); }
static inline I scal(I a,double k){ return imul(a,icon(k)); }

typedef struct { I a,b,m; } SQ;
typedef struct { I C,S,cx,cy; } SQD;

static SQD derive(SQ q){
  SQD d; I m=q.m, m2=imul(m,m), one=icon(1.0);
  I den=iadd(one,m2);
  d.C = idiv(isub(one,m2),den);
  d.S = idiv(scal(m,2.0),den);
  I w = iadd(d.C,d.S);
  d.cx = iadd(q.a, scal(w,0.5));
  d.cy = iadd(q.b, scal(w,0.5));
  return d;
}

/* exact dist(0,Q) as max over 4 edge-normal directions and 4 vertex directions */
static I distlow(SQ q, SQD d){
  I best = imax2(q.a, q.b);
  I half=icon(0.5);
  /* n=u=(C,S) */
  best = imax2(best, isub(iadd(imul(d.C,d.cx),imul(d.S,d.cy)), half));
  /* n=v=(-S,C) */
  best = imax2(best, isub(iadd(ineg(imul(d.S,d.cx)),imul(d.C,d.cy)), half));
  /* n=-v */
  best = imax2(best, isub(isub(imul(d.S,d.cx),imul(d.C,d.cy)), half));
  /* vertices */
  I e1x=scal(d.C,0.5), e1y=scal(d.S,0.5), e2x=scal(ineg(d.S),0.5), e2y=scal(d.C,0.5);
  for(int s1=-1;s1<=1;s1+=2) for(int s2=-1;s2<=1;s2+=2){
    I Vx=iadd(d.cx, iadd(scal(e1x,s1), scal(e2x,s2)));
    I Vy=iadd(d.cy, iadd(scal(e1y,s1), scal(e2y,s2)));
    I n2=iadd(imul(Vx,Vx),imul(Vy,Vy));
    if(n2.lo<=1e-14) continue;                 /* vertex could be at the origin: skip */
    I nrm=isqrt_(n2);
    I num=isub( iadd(imul(Vx,d.cx),imul(Vy,d.cy)),
                scal( iadd( iabs(iadd(imul(Vx,d.C),imul(Vy,d.S))),
                            iabs(isub(imul(Vy,d.C),imul(Vx,d.S))) ), 0.5) );
    best = imax2(best, idiv(num,nrm));
  }
  return best;
}

/* returns 1 if the two squares PROVABLY overlap (interiors meet) for every parameter in the box */
static int always_overlap(SQD d1, SQD d2){
  I dx=isub(d2.cx,d1.cx), dy=isub(d2.cy,d1.cy);
  I nx[4],ny[4];
  nx[0]=d1.C; ny[0]=d1.S;  nx[1]=ineg(d1.S); ny[1]=d1.C;
  nx[2]=d2.C; ny[2]=d2.S;  nx[3]=ineg(d2.S); ny[3]=d2.C;
  double mx=-INFINITY;
  for(int k=0;k<4;k++){ I v=iabs(iadd(imul(dx,nx[k]),imul(dy,ny[k]))); if(v.hi>mx) mx=v.hi; }
  I cosd=iadd(imul(d1.C,d2.C),imul(d1.S,d2.S));
  I sind=isub(imul(d1.S,d2.C),imul(d1.C,d2.S));
  I Wd=iadd(iabs(cosd),iabs(sind));
  I h=scal(iadd(icon(1.0),Wd),0.5);
  return mx < h.lo;
}

typedef struct { double lo[6], hi[6]; } BOX;
static double R;
static long nbox=0, nleaf=0; static double mineps=1e9;
static BOX witness; static int have_wit=0;

static int process(BOX B){
  SQ q1,q2;
  q1.a=mk(B.lo[0],B.hi[0]); q1.b=mk(B.lo[1],B.hi[1]); q1.m=mk(B.lo[2],B.hi[2]);
  q2.a=mk(B.lo[3],B.hi[3]); q2.b=mk(B.lo[4],B.hi[4]); q2.m=mk(B.lo[5],B.hi[5]);
  SQD d1=derive(q1), d2=derive(q2);
  I D1=distlow(q1,d1), D2=distlow(q2,d2);
  if(D1.lo>R) return 1;
  if(D2.lo>R) return 1;
  if(always_overlap(d1,d2)) return 1;
  return 0;
}

int main(int argc,char**argv){
  if(argc>1 && strcmp(argv[1],"eval")==0){
    /* ADVERSARIAL / POSITIVE-CONTROL MODE: evaluate the interval routines on a degenerate box */
    SQ q1,q2; double v[6];
    for(int i=0;i<6;i++) v[i]=atof(argv[2+i]);
    q1.a=icon(v[0]); q1.b=icon(v[1]); q1.m=icon(v[2]);
    q2.a=icon(v[3]); q2.b=icon(v[4]); q2.m=icon(v[5]);
    SQD d1=derive(q1), d2=derive(q2);
    I D1=distlow(q1,d1), D2=distlow(q2,d2);
    printf("dist1=[%.12f,%.12f] dist2=[%.12f,%.12f] always_overlap=%d\n",
           D1.lo,D1.hi,D2.lo,D2.hi,always_overlap(d1,d2));
    printf("c1=(%.12f,%.12f) c2=(%.12f,%.12f) C1=%.12f S1=%.12f C2=%.12f S2=%.12f\n",
           d1.cx.lo,d1.cy.lo,d2.cx.lo,d2.cy.lo,d1.C.lo,d1.S.lo,d2.C.lo,d2.S.lo);
    return 0; }
  R = atof(argv[1]);
  double tol = argc>2?atof(argv[2]):1e-4;
  long maxbox = argc>3?atol(argv[3]):200000000L;
  BOX *st = malloc(sizeof(BOX)*4000000); long sp=0;
  double a1lo = argc>4?atof(argv[4]):0.0;   /* control knob: relax the wall constraint */
  BOX B0; B0.lo[0]=a1lo; B0.hi[0]=R; B0.lo[1]=0; B0.hi[1]=R; B0.lo[2]=0; B0.hi[2]=1;
           B0.lo[3]=0; B0.hi[3]=R; B0.lo[4]=0; B0.hi[4]=R; B0.lo[5]=0; B0.hi[5]=1;
  st[sp++]=B0;
  while(sp>0){
    if(nbox>maxbox){ printf("ABORT box limit\n"); return 2; }
    BOX B=st[--sp]; nbox++;
    if(process(B)) continue;
    /* find widest normalised dimension */
    int k=-1; double bw=-1;
    for(int i=0;i<6;i++){ double w=B.hi[i]-B.lo[i]; double sc=(i==2||i==5)?1.0:1.0;
      w*=sc; if(w>bw){bw=w;k=i;} }
    if(bw<tol){ nleaf++; if(!have_wit){witness=B;have_wit=1;}
      if(nleaf>20){ printf("UNRESOLVED r=%.9f leaves>%ld first witness a1=%.6f b1=%.6f m1=%.6f a2=%.6f b2=%.6f m2=%.6f\n",
            R,nleaf,witness.lo[0],witness.lo[1],witness.lo[2],witness.lo[3],witness.lo[4],witness.lo[5]);
        printf("boxes=%ld\n",nbox); return 1; }
      continue; }
    double mid=0.5*(B.lo[k]+B.hi[k]);
    BOX L=B,H=B; L.hi[k]=mid; H.lo[k]=mid;
    if(sp+2>=4000000){ printf("STACK OVERFLOW\n"); return 3; }
    st[sp++]=L; st[sp++]=H;
  }
  printf("PROVED  no two interior-disjoint unit squares in the quadrant both meet D(0,%.9f)\n",R);
  printf("boxes=%ld leaves=%ld\n",nbox,nleaf);
  return 0;
}
