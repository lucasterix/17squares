/* INDEPENDENT verifier (root agent's own code) for a weighted unavoidable point set.
 *
 * Certificate file:  "K Lint W0 n"  then n lines "x y w".
 *   L = Lint / 2^K,  p_i = (x_i, y_i) / 2^K,  weight w_i > 0.
 *
 * VERIFIES (when it prints VERIFIED):
 *   (A) exact integer checks: points distinct, inside [0,Lint]^2, w_i > 0,
 *       the weighted multiset is invariant under  x -> Lint - x  and  (x,y) -> (y,x),
 *       and  sum w_i  <  17 * W0.
 *   (B) every CLOSED unit square S(c,theta) (any theta) contained in [0,L]^2 satisfies
 *       sum of w_i over { i : p_i in S }  >=  W0.
 *
 * (A)+(B) imply: 17 pairwise disjoint closed unit squares cannot fit in [0,L]^2
 * (each carries weight >= W0, no point lies in two disjoint closed squares, so the
 * total weight would be >= 17*W0 > sum w_i).
 *
 * Method for (B). By (A) the configuration is invariant under the dihedral group of the
 * container, and R_{pi/2}Q = Q, so it suffices to check centres in [0,L/2]^2 and
 * theta in [0,pi/4].  Write theta = 2 arctan(t), t in [0, TMAX], TMAX >= tan(pi/8) = sqrt2 - 1;
 * then cos theta = (1-t^2)/(1+t^2) is decreasing and sin theta = 2t/(1+t^2) increasing on [0,1].
 * The box [x0,x1] x [y0,y1] x [t0,t1] is treated by interval arithmetic with outward rounding:
 *   - containment forces cx, cy in [r, L-r], r = (cos+sin)/2;  clip, and discard an empty box;
 *   - p is SURELY in S for every placement of the box if the enclosures of
 *     a = (p-c).u and b = (p-c).v both lie in [-1/2, 1/2];
 *   - if the total weight of surely-contained points is >= W0 the box is done, else split.
 * Every f64 operation is followed by nextafter outward rounding, so all enclosures are valid.
 *
 * Usage: myverify <certfile> <minwidth> [nsq=17]
 */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>

typedef struct { double lo, hi; } I;

static inline double dn(double x) { return nextafter(x, -INFINITY); }
static inline double up(double x) { return nextafter(x,  INFINITY); }
static inline I mk(double a, double b) { I r = {a, b}; return r; }
static inline I pt(double a) { I r = {a, a}; return r; }
static inline I iadd(I a, I b) { return mk(dn(a.lo + b.lo), up(a.hi + b.hi)); }
static inline I isub(I a, I b) { return mk(dn(a.lo - b.hi), up(a.hi - b.lo)); }
static inline I imul(I a, I b) {
    double p1 = a.lo*b.lo, p2 = a.lo*b.hi, p3 = a.hi*b.lo, p4 = a.hi*b.hi;
    double lo = fmin(fmin(p1,p2), fmin(p3,p4)), hi = fmax(fmax(p1,p2), fmax(p3,p4));
    return mk(dn(lo), up(hi));
}
/* division by an interval that is strictly positive */
static inline I idivp(I a, I b) {
    double p1 = a.lo/b.lo, p2 = a.lo/b.hi, p3 = a.hi/b.lo, p4 = a.hi/b.hi;
    double lo = fmin(fmin(p1,p2), fmin(p3,p4)), hi = fmax(fmax(p1,p2), fmax(p3,p4));
    return mk(dn(lo), up(hi));
}

#define MAXP 4096
static long long PX[MAXP], PY[MAXP], PW[MAXP];
static int NP;
static long long Lint, W0;
static int K;
static double Lval;
static double MINW;
static long long nodes = 0, verified_boxes = 0;
static int failed = 0;
static long long nfail = 0, maxfail = 1;

/* cos,sin enclosures over t in [t0,t1] subset [0,1] */
static void cs_range(double t0, double t1, I *c, I *s) {
    I T0 = pt(t0), T1 = pt(t1);
    I t0sq = imul(T0, T0), t1sq = imul(T1, T1);
    I den0 = iadd(pt(1.0), t0sq), den1 = iadd(pt(1.0), t1sq);
    I c_at_t0 = idivp(isub(pt(1.0), t0sq), den0);   /* decreasing in t */
    I c_at_t1 = idivp(isub(pt(1.0), t1sq), den1);
    I s_at_t0 = idivp(imul(pt(2.0), T0), den0);     /* increasing in t */
    I s_at_t1 = idivp(imul(pt(2.0), T1), den1);
    *c = mk(c_at_t1.lo, c_at_t0.hi);
    *s = mk(s_at_t0.lo, s_at_t1.hi);
}

/* returns 1 if the box is verified, 0 if it must be split, -1 if infeasible (no placement) */
static int process(double x0, double x1, double y0, double y1, double t0, double t1,
                   const int *cand, int ncand, int *out, int *nout, long long *sure)
{
    I c, s;
    cs_range(t0, t1, &c, &s);
    I r = imul(iadd(c, s), pt(0.5));               /* half-width of the bounding box */
    /* containment: cx in [r, L-r], cy in [r, L-r]; use the widest enclosure */
    double rlo = r.lo, rhi = r.hi;
    double nx0 = fmax(x0, rlo), nx1 = fmin(x1, up(Lval - rlo));
    double ny0 = fmax(y0, rlo), ny1 = fmin(y1, up(Lval - rlo));
    (void)rhi;
    if (nx0 > nx1 || ny0 > ny1) return -1;         /* no feasible placement in this box */

    I CX = mk(nx0, nx1), CY = mk(ny0, ny1);
    long long sw = 0; int m = 0;
    for (int q = 0; q < ncand; q++) {
        int i = cand[q];
        double px = (double)PX[i] / (double)(1LL << K);
        double py = (double)PY[i] / (double)(1LL << K);
        I dx = isub(pt(px), CX), dy = isub(pt(py), CY);
        I a = iadd(imul(dx, c), imul(dy, s));          /* (p-c).u */
        I b = isub(imul(dy, c), imul(dx, s));          /* (p-c).v */
        if (a.hi < -0.5 || a.lo > 0.5 || b.hi < -0.5 || b.lo > 0.5) continue;   /* surely out */
        if (a.lo >= -0.5 && a.hi <= 0.5 && b.lo >= -0.5 && b.hi <= 0.5) {
            sw += PW[i];                                /* surely in */
            continue;                                   /* no need to keep as candidate */
        }
        out[m++] = i;                                   /* undecided */
    }
    *sure = sw; *nout = m;
    return (sw >= W0) ? 1 : 0;
}

static void rec(double x0, double x1, double y0, double y1, double t0, double t1,
                const int *cand, int ncand, long long inherited, int depth)
{
    if (failed) return;
    nodes++;
    int buf[MAXP]; int nb; long long sure;
    int st = process(x0, x1, y0, y1, t0, t1, cand, ncand, buf, &nb, &sure);
    if (st == -1) { verified_boxes++; return; }
    long long tot = inherited + sure;
    if (tot >= W0) { verified_boxes++; return; }

    double wx = x1 - x0, wy = y1 - y0, wt = 1.5 * (t1 - t0);
    double wmax = fmax(wx, fmax(wy, wt));
    if (wmax < MINW) {
        fprintf(stderr, "FAIL box x[%.9f,%.9f] y[%.9f,%.9f] t[%.9f,%.9f] weight %lld/%lld\n",
                x0, x1, y0, y1, t0, t1, tot, W0);
        nfail++;
        if (nfail >= maxfail) failed = 1;
        return;
    }
    if (wmax == wx) {
        double m = 0.5 * (x0 + x1);
        rec(x0, m, y0, y1, t0, t1, buf, nb, tot, depth + 1);
        rec(m, x1, y0, y1, t0, t1, buf, nb, tot, depth + 1);
    } else if (wmax == wy) {
        double m = 0.5 * (y0 + y1);
        rec(x0, x1, y0, m, t0, t1, buf, nb, tot, depth + 1);
        rec(x0, x1, m, y1, t0, t1, buf, nb, tot, depth + 1);
    } else {
        double m = 0.5 * (t0 + t1);
        rec(x0, x1, y0, y1, t0, m, buf, nb, tot, depth + 1);
        rec(x0, x1, y0, y1, m, t1, buf, nb, tot, depth + 1);
    }
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: myverify cert minwidth [nsq]\n"); return 2; }
    int NSQ = (argc > 3) ? atoi(argv[3]) : 17;
    maxfail = (argc > 4) ? atoll(argv[4]) : 1;
    MINW = atof(argv[2]);
    FILE *f = fopen(argv[1], "r");
    if (!f) { perror("open"); return 2; }
    if (fscanf(f, "%d %lld %lld %d", &K, &Lint, &W0, &NP) != 4) { fprintf(stderr, "bad header\n"); return 2; }
    if (NP > MAXP) { fprintf(stderr, "too many points\n"); return 2; }
    long long tot = 0;
    for (int i = 0; i < NP; i++) {
        if (fscanf(f, "%lld %lld %lld", &PX[i], &PY[i], &PW[i]) != 3) { fprintf(stderr, "bad point %d\n", i); return 2; }
        if (PW[i] <= 0) { fprintf(stderr, "nonpositive weight\n"); return 2; }
        if (PX[i] < 0 || PX[i] > Lint || PY[i] < 0 || PY[i] > Lint) { fprintf(stderr, "point outside\n"); return 2; }
        tot += PW[i];
    }
    fclose(f);

    /* distinctness */
    for (int i = 0; i < NP; i++) for (int j = i + 1; j < NP; j++)
        if (PX[i] == PX[j] && PY[i] == PY[j]) { fprintf(stderr, "duplicate point\n"); return 2; }

    /* exact D4 invariance: x -> Lint - x   and   (x,y) -> (y,x) */
    for (int g = 0; g < 2; g++)
        for (int i = 0; i < NP; i++) {
            long long qx = g ? PY[i] : Lint - PX[i];
            long long qy = g ? PX[i] : PY[i];
            int found = 0;
            for (int j = 0; j < NP; j++)
                if (PX[j] == qx && PY[j] == qy) { if (PW[j] != PW[i]) { fprintf(stderr, "weight not invariant\n"); return 2; } found = 1; break; }
            if (!found) { fprintf(stderr, "point set not D4-invariant (g=%d, i=%d)\n", g, i); return 2; }
        }

    if (!(tot < (long long)NSQ * W0)) {
        fprintf(stderr, "total weight %lld >= %d*W0 = %lld : certificate useless\n", tot, NSQ, (long long)NSQ * W0);
        return 2;
    }
    Lval = (double)Lint / (double)(1LL << K);
    printf("cert: L = %lld/2^%d = %.10f, n = %d points, W0 = %lld, total = %lld (= %.6f * W0, need < %d)\n",
           Lint, K, Lval, NP, W0, tot, (double)tot / (double)W0, NSQ);

    /* TMAX must be >= tan(pi/8) = sqrt(2)-1 = 0.41421356...  use 0.4143 (> that, and < 1) */
    double TMAX = 0.4143;
    /* certify TMAX > sqrt2 - 1 exactly:  (TMAX+1)^2 > 2  in exact arithmetic via rationals */
    {
        long long num = 4143, den = 10000;                 /* TMAX = num/den */
        /* (num+den)^2 > 2*den^2 ? */
        long long a = (num + den), lhs = a * a, rhs = 2 * den * den;
        if (!(lhs > rhs)) { fprintf(stderr, "TMAX too small\n"); return 2; }
        printf("TMAX = %lld/%lld, (TMAX+1)^2 = %lld > %lld = 2  => TMAX > sqrt2-1 = tan(pi/8)\n", num, den, lhs, rhs);
    }

    int all[MAXP]; for (int i = 0; i < NP; i++) all[i] = i;
    double half = Lval / 2.0;
    /* top-level split into a grid to keep recursion shallow */
    int G = 8;
    for (int ix = 0; ix < G && !failed; ix++)
        for (int iy = 0; iy < G && !failed; iy++) {
            double x0 = half * ix / G, x1 = half * (ix + 1) / G;
            double y0 = half * iy / G, y1 = half * (iy + 1) / G;
            rec(x0, x1, y0, y1, 0.0, TMAX, all, NP, 0, 0);
        }

    if (failed || nfail) { printf("NOT VERIFIED (nodes %lld, failures %lld)\n", nodes, nfail); return 1; }
    printf("nodes %lld, boxes closed %lld\n", nodes, verified_boxes);
    printf("VERIFIED: every closed unit square inside [0,%.10f]^2 carries weight >= W0,\n", Lval);
    printf("          and the total weight is < %d*W0.  Hence s_%d >= %lld/2^%d = %.10f\n",
           NSQ, NSQ, Lint, K, Lval);
    return 0;
}
