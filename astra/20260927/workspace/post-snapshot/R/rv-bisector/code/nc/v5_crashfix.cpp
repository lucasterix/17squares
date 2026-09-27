// BISECTOR VARIANT (attempt 3; tex Lemma lem:bisector): bb/ff separation rows S<link> along the bisector u_{(phiA+phiB)/2}
// (+pi/2 for axis k=1) with rhs cos(r/2) - 1e-5; no branches; roots = quarter-degree slab pairs of [T_LO, T_LO+NT/4] x
// [G_LO, G_LO+NG/4] (compile-time, in quarter degrees) x 32 orthants of the five FRAME tilts, relative angles in [-w, w].
// Original header follows.
// SECOND CHECKER for g4b-l3-cantrell: open-type L3 POCKET NETWORK (one slab pair of common angles), window 1/10 degree.
// Same arithmetic/linear algebra/node test/tree walk as check_arch.cpp (from phase2/S4/s42-burns/checker/check.cpp);
// word-specific parts from the definitions of tex/g4b_words.tex (Definition 'open L3 pocket type'):
//   * link table L1..L12, block squares {0,1,2,3,4,6} and the pocket square 5 (angles in (0,pi/2)), frame {8,11,13,14,16};
//   * tree coordinates p = (t, g, r0, r1, r4, r3, r2, d8, d11, d13, d14, d16): phi6 = t, phi0 = t + r0, phi1 = t + r1,
//     phi4 = t + r4, phi3 = t + r1 + r3, phi2 = t + r1 + r3 + r2, phi5 = g, phi_q = d_q;
//   * HARD-CODED domain: t in [49.5, 49.75], g in [36, 36.25] degrees, 1024 orthants of the ten deviation parameters,
//     each in [-0.1, 0] or [0, 0.1] degrees; target U_HI + MU_C.
// Usage: check_l3 <l3.jsonl> | --target <T> <l3.jsonl> | --partial <l3.jsonl>
#include <tuple>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <cfenv>
#include <string>
#include <vector>
#include <map>
#include <set>
#include <fstream>
#include <sstream>
#include <iostream>
#include <algorithm>
#include <stdexcept>

// ------------------------------------------------------------------ interval arithmetic
static inline double dn(double x) { return std::nextafter(x, -INFINITY); }
static inline double up(double x) { return std::nextafter(x, INFINITY); }

struct I {
    double lo, hi;
};
static inline I pt(double a) { return I{a, a}; }
static inline I iv(double a, double b) { return I{a, b}; }
static inline I operator+(I a, I b) { return I{dn(a.lo + b.lo), up(a.hi + b.hi)}; }
static inline I operator-(I a, I b) { return I{dn(a.lo - b.hi), up(a.hi - b.lo)}; }
static inline I operator-(I a) { return I{-a.hi, -a.lo}; }
static inline I operator*(I a, I b) {
    double p1 = a.lo * b.lo, p2 = a.lo * b.hi, p3 = a.hi * b.lo, p4 = a.hi * b.hi;
    double mn = std::min(std::min(p1, p2), std::min(p3, p4));
    double mx = std::max(std::max(p1, p2), std::max(p3, p4));
    return I{dn(mn), up(mx)};
}
static inline I divpos(I a, double c) {  // c > 0 exact double
    return I{dn(a.lo / c), up(a.hi / c)};
}
static inline double mag(I a) { return std::max(std::fabs(a.lo), std::fabs(a.hi)); }
static inline double mid(I a) { return 0.5 * (a.lo + a.hi); }
static inline I hullzero(double h) { return I{-h, h}; }
static inline bool certpos(I a) { return a.lo > 0; }

// pi and conversions
static const double PI_LO = 3.141592653589793;             // 0x1.921fb54442d18p+1 < pi
static const double PI_HI = 3.1415926535897936;            // 0x1.921fb54442d19p+1 > pi
static inline I PI() { return I{PI_LO, PI_HI}; }
static inline I deg2rad(I d) { return divpos(d * PI(), 180.0); }

// sin, cos at a point (double), Taylor series in interval arithmetic, |x| <= 1.6
static I sin_pt(double x) {
    if (!(std::fabs(x) <= 1.6)) throw std::runtime_error("sin_pt range");
    I X = pt(x), X2 = X * X, term = X, sum = X;
    for (int k = 1; k <= 14; k++) {
        term = divpos(term * X2, (double)((2 * k) * (2 * k + 1)));
        sum = (k % 2) ? sum - term : sum + term;
    }
    // remainder <= |x|^31/31! <= 1.6^31/31! < 3e-28
    return sum + hullzero(1e-25);
}
static I cos_pt(double x) {
    if (!(std::fabs(x) <= 1.6)) throw std::runtime_error("cos_pt range");
    I X = pt(x), X2 = X * X, term = pt(1.0), sum = pt(1.0);
    for (int k = 1; k <= 14; k++) {
        term = divpos(term * X2, (double)((2 * k - 1) * (2 * k)));
        sum = (k % 2) ? sum - term : sum + term;
    }
    // remainder <= |x|^30/30! < 6e-27
    return sum + hullzero(1e-25);
}
// interval sin/cos for arguments inside [-1.5, 1.5] (sin increasing; cos increasing on [-1.5,0], decreasing on [0,1.5])
static I isin(I a) {
    if (!(a.lo >= -1.5 && a.hi <= 1.5)) throw std::runtime_error("isin domain");
    return I{sin_pt(a.lo).lo, sin_pt(a.hi).hi};
}
static I icos(I a) {
    if (!(a.lo >= -1.5 && a.hi <= 1.5)) throw std::runtime_error("icos domain");
    if (a.lo >= 0) return I{cos_pt(a.hi).lo, cos_pt(a.lo).hi};
    if (a.hi <= 0) return I{cos_pt(a.lo).lo, cos_pt(a.hi).hi};
    return I{std::min(cos_pt(a.lo).lo, cos_pt(a.hi).lo), 1.0};
}

// ------------------------------------------------------------------ dual numbers (value + gradient in the tree parameters)
static const int KM = 12;
struct D {
    I v;
    I g[KM];
};
static D dconst(I c) {
    D r;
    r.v = c;
    for (int k = 0; k < KM; k++) r.g[k] = pt(0.0);
    return r;
}
static D operator+(const D& a, const D& b) {
    D r;
    r.v = a.v + b.v;
    for (int k = 0; k < KM; k++) r.g[k] = a.g[k] + b.g[k];
    return r;
}
static D operator-(const D& a, const D& b) {
    D r;
    r.v = a.v - b.v;
    for (int k = 0; k < KM; k++) r.g[k] = a.g[k] - b.g[k];
    return r;
}
static D operator-(const D& a) {
    D r;
    r.v = -a.v;
    for (int k = 0; k < KM; k++) r.g[k] = -a.g[k];
    return r;
}
static D operator*(const D& a, const D& b) {
    D r;
    r.v = a.v * b.v;
    for (int k = 0; k < KM; k++) r.g[k] = a.g[k] * b.v + a.v * b.g[k];
    return r;
}
static D scal(I c, const D& a) {
    D r;
    r.v = c * a.v;
    for (int k = 0; k < KM; k++) r.g[k] = c * a.g[k];
    return r;
}
static D dcos(const D& a) {
    D r;
    r.v = icos(a.v);
    I s = isin(a.v);
    for (int k = 0; k < KM; k++) r.g[k] = -(s * a.g[k]);
    return r;
}
static D dsin(const D& a) {
    D r;
    r.v = isin(a.v);
    I c = icos(a.v);
    for (int k = 0; k < KM; k++) r.g[k] = c * a.g[k];
    return r;
}

// ------------------------------------------------------------------ geometry (from the definitions, tex Section 2-3)
// axes: (q,0) = u(phi_q) = (cos, sin); (q,1) = u(phi_q + pi/2) = (-sin, cos)
struct Ax {
    int q, k;
};
struct Link {
    std::string name;
    int A, B;
    char kind;              // 'f' block-frame, 'b' block-block, 'r' frame-frame
    std::vector<Ax> N, T;   // candidate normals, transverse axes
};
static const std::vector<Link> LINKTAB = {
    {"L1", 0, 6, 'b', {{0, 0}, {6, 0}}, {{0, 1}, {6, 1}}},
    {"L2", 11, 0, 'f', {{0, 0}}, {{0, 1}, {11, 0}, {11, 1}}},
    {"L3", 1, 3, 'b', {{1, 1}, {3, 1}}, {{1, 0}, {3, 0}}},
    {"L4", 6, 1, 'b', {{6, 1}, {1, 1}}, {{6, 0}, {1, 0}}},
    {"L5", 2, 3, 'b', {{2, 0}, {3, 0}}, {{2, 1}, {3, 1}}},
    {"L6", 16, 2, 'f', {{2, 0}}, {{2, 1}, {16, 0}, {16, 1}}},
    {"L7", 4, 6, 'b', {{4, 1}, {6, 1}}, {{4, 0}, {6, 0}}},
    {"L8", 13, 4, 'f', {{13, 1}}, {{13, 0}, {4, 0}, {4, 1}}},
    {"L9", 11, 5, 'f', {{5, 1}}, {{5, 0}, {11, 0}, {11, 1}}},
    {"L10", 5, 16, 'f', {{5, 1}}, {{5, 0}, {16, 0}, {16, 1}}},
    {"L11", 6, 14, 'f', {{6, 0}}, {{6, 1}, {14, 0}, {14, 1}}},
    {"L12", 14, 8, 'r', {{14, 1}, {8, 1}}, {{14, 0}, {8, 0}}},
};
static bool is_block(int q) { return q == 0 || q == 1 || q == 2 || q == 3 || q == 4 || q == 6 || q == 5; }

struct Sub {
    std::string name;
    std::vector<int> squares;
    std::vector<std::string> links;
    std::vector<std::string> params;
    std::vector<std::string> pp;      // parallel-pair links in branch-bit order
    std::map<int, std::vector<int>> tree;  // square -> integer coefficient per parameter
    double blo, bhi;                   // hard-coded b-range (degrees)
};
static Sub ARCH;   // (name kept for the shared code paths; this is the L3 pocket network)
static void init_subs() {
    ARCH.name = "l3h";
    ARCH.squares = {0, 1, 2, 3, 4, 5, 6, 8, 11, 13, 14, 16};
    ARCH.links = {"L1", "L2", "L3", "L4", "L5", "L6", "L7", "L8", "L9", "L10", "L11", "L12"};
    ARCH.params = {"t", "g", "r0", "r1", "r4", "r3", "r2", "d8", "d11", "d13", "d14", "d16"};
    ARCH.pp = {};   // bisector variant: no parallel-pair branches
    //                t  g r0 r1 r4 r3 r2 d8 d11 d13 d14 d16
    ARCH.tree[6] =  {1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0};
    ARCH.tree[0] =  {1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0};
    ARCH.tree[1] =  {1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0};
    ARCH.tree[4] =  {1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0};
    ARCH.tree[3] =  {1, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0};
    ARCH.tree[2] =  {1, 0, 0, 1, 0, 1, 1, 0, 0, 0, 0, 0};
    ARCH.tree[5] =  {0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0};
    ARCH.tree[8] =  {0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0};
    ARCH.tree[11] = {0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0};
    ARCH.tree[13] = {0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0};
    ARCH.tree[14] = {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0};
    ARCH.tree[16] = {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1};
    ARCH.blo = 0.0;
    ARCH.bhi = 0.0;
}
static const Link& linkby(const std::string& n) {
    for (auto& l : LINKTAB)
        if (l.name == n) return l;
    throw std::runtime_error("unknown link " + n);
}

// hard-coded constants (tex Section 3-4)
static const double W_DEG = 0.1;               // w_rel = w_fr (the double 0.1 is > 1/10: boxes cover the domain)
static const double KAPPA_BB = 0.0017455;      // >= sin(0.1 deg), checked at start
static const double KAPPA_FF = 0.0034908;      // >= sin(0.2 deg), checked at start
static double U_TARGET;                         // set in main: up(U_HI) + MU_C, U_HI >= U
static const double U_HI_DEC = 4.675530093604551;
static const double MU_C = 1e-5;
static double slackbound(char t) {
    switch (t) {
        case 'W': return 3.68;
        case 'S': return 4.25;
        case 'T': return 2.5;
        case 'N': return 6.5;
    }
    throw std::runtime_error("slack type");
}

struct Row {
    std::vector<std::pair<int, D>> coef;  // variable index -> coefficient
    D rhs;
    char type;
};

struct Ctx {
    const Sub* sub;
    int branch;
    std::map<int, D> ang;  // square -> angle (radians, dual)
    std::map<int, D> c, s; // cos, sin of the square angles
};

static int varx(const Sub& S, int q) {
    for (size_t i = 0; i < S.squares.size(); i++)
        if (S.squares[i] == q) return 2 * (int)i;
    throw std::runtime_error("square not in sub-word");
}
static int varL(const Sub& S) { return 2 * (int)S.squares.size(); }

static void axis(Ctx& C, Ax a, D& mx, D& my) {
    if (a.k == 0) {
        mx = C.c.at(a.q);
        my = C.s.at(a.q);
    } else {
        mx = -C.s.at(a.q);
        my = C.c.at(a.q);
    }
}
static bool contains_ax(const std::vector<Ax>& v, int q, int k) {
    for (auto& a : v)
        if (a.q == q && a.k == k) return true;
    return false;
}

// build a row from its name (validates the name against the definitions)
static Row make_row(Ctx& C, const std::string& nm) {
    const Sub& S = *C.sub;
    Row R;
    I half = pt(0.5), one = pt(1.0);
    if (nm.empty()) throw std::runtime_error("empty row name");
    if (nm[0] == 'W') {
        // W<q><x|y><lo|hi>[+|-]
        size_t p = 1;
        int q = 0;
        while (p < nm.size() && isdigit(nm[p])) q = q * 10 + (nm[p++] - '0');
        if (p >= nm.size()) throw std::runtime_error("bad W");
        char coord = nm[p++];
        std::string side = nm.substr(p, 2);
        p += 2;
        std::string sg = nm.substr(p);
        if ((coord != 'x' && coord != 'y') || (side != "lo" && side != "hi")) throw std::runtime_error("bad W " + nm);
        int ix = varx(S, q) + (coord == 'y' ? 1 : 0);
        D om;
        if (is_block(q)) {
            if (!sg.empty()) throw std::runtime_error("bad W sign " + nm);
            om = C.c.at(q) + C.s.at(q);
        } else {
            if (sg == "+") om = C.c.at(q) + C.s.at(q);
            else if (sg == "-") om = C.c.at(q) - C.s.at(q);
            else throw std::runtime_error("bad W sign " + nm);
        }
        if (side == "lo") {
            R.coef.push_back({ix, dconst(pt(-1.0))});
        } else {
            R.coef.push_back({ix, dconst(pt(1.0))});
            R.coef.push_back({varL(S), dconst(pt(-1.0))});
        }
        R.rhs = scal(pt(-0.5), om);
        R.type = 'W';
        return R;
    }
    char t = nm[0];
    if (t != 'S' && t != 'T' && t != 'N') throw std::runtime_error("bad row type " + nm);
    // link name
    size_t p = 1;
    std::string ln = "L";
    if (nm[p] != 'L') throw std::runtime_error("bad link " + nm);
    p++;
    while (p < nm.size() && isdigit(nm[p])) ln += nm[p++];
    bool inlist = false;
    for (auto& x : S.links)
        if (x == ln) inlist = true;
    if (!inlist) throw std::runtime_error("link not in sub-word " + nm);
    const Link& L = linkby(ln);
    int ixA = varx(S, L.A), ixB = varx(S, L.B);
    // rho (exact, sigma form) and rhobar
    D rhoS[2];
    int nsig;
    D rhobar;
    if (L.kind == 'f') {
        int blk = is_block(L.A) ? L.A : L.B, frm = is_block(L.A) ? L.B : L.A;
        D a = C.ang.at(blk) - C.ang.at(frm);
        if (!(a.v.lo > 0.1 && a.v.hi < 1.5)) throw std::runtime_error("bf angle domain");
        rhoS[0] = scal(half, dconst(one) + dcos(a) + dsin(a));
        nsig = 1;
        rhobar = rhoS[0];
    } else {
        D r = C.ang.at(L.B) - C.ang.at(L.A);
        D cr = dcos(r);
        rhoS[0] = dcos(scal(half, r)) - dconst(pt(1e-5));   // bisector row rhs (Lemma lem:bisector); 1e-5 >= 3.1e-6
        nsig = 1;
        rhobar = scal(half, dconst(one) + cr + dconst(pt(L.kind == 'b' ? KAPPA_BB : KAPPA_FF)));
    }
    if (t == 'S') {
        std::string sg = nm.substr(p);
        int si;
        if (nsig == 1) {
            if (!sg.empty()) throw std::runtime_error("bad S sign " + nm);
            si = 0;
        } else {
            if (sg == "+") si = 0;
            else if (sg == "-") si = 1;
            else throw std::runtime_error("bad S sign " + nm);
        }
        // normal chosen by the branch: for a parallel pair, bit 0 -> normal of A (N[0]), 1 -> normal of B (N[1])
        Ax na = L.N[0];
        D nx, ny;
        if (L.N.size() == 2) {   // bb/ff link: bisector of the two candidate normals (same axis index k)
            if (L.N[1].k != na.k) throw std::runtime_error("bisector axis mismatch");
            if (!((L.N[0].q == L.A && L.N[1].q == L.B) || (L.N[0].q == L.B && L.N[1].q == L.A))) throw std::runtime_error("bisector squares");
            D mid = scal(half, C.ang.at(L.A) + C.ang.at(L.B));
            D cm = dcos(mid), sm = dsin(mid);
            if (na.k == 0) { nx = cm; ny = sm; } else { nx = -sm; ny = cm; }
        } else {
            axis(C, na, nx, ny);
        }
        // n.(zB - zA) >= rho  <=>  -n.zB + n.zA <= -rho
        R.coef.push_back({ixB, -nx});
        R.coef.push_back({ixB + 1, -ny});
        R.coef.push_back({ixA, nx});
        R.coef.push_back({ixA + 1, ny});
        R.rhs = -rhoS[si];
        R.type = 'S';
        return R;
    }
    // T<link>_<q><k><+|->  or  N<link>_<q><k>
    if (p >= nm.size() || nm[p] != '_') throw std::runtime_error("bad cell " + nm);
    p++;
    std::string rest = nm.substr(p);
    char sg = 0;
    if (t == 'T') {
        if (rest.empty()) throw std::runtime_error("bad T");
        sg = rest.back();
        rest.pop_back();
        if (sg != '+' && sg != '-') throw std::runtime_error("bad T sign " + nm);
    }
    if (rest.size() < 2) throw std::runtime_error("bad cell axis " + nm);
    int k = rest.back() - '0';
    int q = atoi(rest.substr(0, rest.size() - 1).c_str());
    if (k != 0 && k != 1) throw std::runtime_error("bad axis k " + nm);
    if (t == 'T' && !contains_ax(L.T, q, k)) throw std::runtime_error("axis not transverse " + nm);
    if (t == 'N' && !contains_ax(L.N, q, k)) throw std::runtime_error("axis not candidate " + nm);
    D mx, my;
    axis(C, Ax{q, k}, mx, my);
    if (t == 'T' && sg == '+') {  // m.Delta <= rhobar
        R.coef.push_back({ixB, mx});
        R.coef.push_back({ixB + 1, my});
        R.coef.push_back({ixA, -mx});
        R.coef.push_back({ixA + 1, -my});
    } else {  // -m.Delta <= rhobar
        R.coef.push_back({ixB, -mx});
        R.coef.push_back({ixB + 1, -my});
        R.coef.push_back({ixA, mx});
        R.coef.push_back({ixA + 1, my});
    }
    R.rhs = rhobar;
    R.type = t;
    return R;
}

// angles for a box (lo, hi in degrees per parameter); gradient per radian of each parameter
static void make_ctx(Ctx& C, const Sub& S, int branch, const std::vector<double>& lo, const std::vector<double>& hi) {
    C.sub = &S;
    C.branch = branch;
    int K = (int)S.params.size();
    std::vector<D> p(K);
    for (int k = 0; k < K; k++) {
        p[k] = dconst(deg2rad(iv(lo[k], hi[k])));
        p[k].g[k] = pt(1.0);
    }
    for (auto& kv : S.tree) {
        int q = kv.first;
        D a = dconst(pt(0.0));
        for (int k = 0; k < K; k++) {
            if (kv.second[k] == 1) a = a + p[k];
            else if (kv.second[k] == -1) a = a - p[k];
            else if (kv.second[k] != 0) throw std::runtime_error("tree coef");
        }
        // domain of the smooth formulas: block angles in (0, pi/2), frame angles small
        if (is_block(q)) {
            if (!(a.v.lo > 0.1 && a.v.hi < 1.5)) throw std::runtime_error("block angle domain");
        } else {
            if (!(a.v.lo > -0.1 && a.v.hi < 0.1)) throw std::runtime_error("frame angle domain");
        }
        C.ang[q] = a;
        C.c[q] = dcos(a);
        C.s[q] = dsin(a);
    }
}

// ------------------------------------------------------------------ interval linear algebra
typedef std::vector<std::vector<double>> Md;
typedef std::vector<std::vector<I>> Mi;

static bool approx_inverse(const Md& A, Md& Ci) {
    int n = (int)A.size();
    Md M = A;
    Ci.assign(n, std::vector<double>(n, 0.0));
    for (int i = 0; i < n; i++) Ci[i][i] = 1.0;
    for (int c = 0; c < n; c++) {
        int pr = c;
        for (int r = c + 1; r < n; r++)
            if (std::fabs(M[r][c]) > std::fabs(M[pr][c])) pr = r;
        if (std::fabs(M[pr][c]) < 1e-300) return false;
        std::swap(M[pr], M[c]);
        std::swap(Ci[pr], Ci[c]);
        double d = M[c][c];
        for (int j = 0; j < n; j++) {
            M[c][j] /= d;
            Ci[c][j] /= d;
        }
        for (int r = 0; r < n; r++) {
            if (r == c) continue;
            double f = M[r][c];
            if (f == 0.0) continue;
            for (int j = 0; j < n; j++) {
                M[r][j] -= f * M[c][j];
                Ci[r][j] -= f * Ci[c][j];
            }
        }
    }
    return true;
}

// enclose X with A X = Bm for all A in A (n x n), Bm in Bm (n x m). returns false if not verified.
static bool verified_solve(const Mi& A, const Mi& Bm, Mi& X) {
    int n = (int)A.size(), m = (int)Bm[0].size();
    Md Am(n, std::vector<double>(n));
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) Am[i][j] = mid(A[i][j]);
    Md Ci;
    if (!approx_inverse(Am, Ci)) return false;
    // M = I - C A  (interval)
    Mi M(n, std::vector<I>(n));
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            I acc = pt(i == j ? 1.0 : 0.0);
            for (int k = 0; k < n; k++) acc = acc - pt(Ci[i][k]) * A[k][j];
            M[i][j] = acc;
        }
    double beta = 0.0;
    for (int i = 0; i < n; i++) {
        double s = 0.0;
        for (int j = 0; j < n; j++) s = up(s + mag(M[i][j]));
        beta = std::max(beta, s);
    }
    if (!(beta < 0.5)) return false;
    X.assign(n, std::vector<I>(m));
    for (int col = 0; col < m; col++) {
        // x~ = C mid(b)
        std::vector<double> xt(n, 0.0);
        for (int i = 0; i < n; i++) {
            double s = 0.0;
            for (int k = 0; k < n; k++) s += Ci[i][k] * mid(Bm[k][col]);
            xt[i] = s;
        }
        // z = C (b - A x~)
        std::vector<I> res(n), z(n);
        for (int k = 0; k < n; k++) {
            I acc = Bm[k][col];
            for (int j = 0; j < n; j++) acc = acc - A[k][j] * pt(xt[j]);
            res[k] = acc;
        }
        double zn = 0.0;
        for (int i = 0; i < n; i++) {
            I acc = pt(0.0);
            for (int k = 0; k < n; k++) acc = acc + pt(Ci[i][k]) * res[k];
            z[i] = acc;
            zn = std::max(zn, mag(acc));
        }
        // ||e|| <= ||z|| / (1 - beta)
        double den = dn(1.0 - beta);
        double delta = up(up(zn / den));
        std::vector<I> E(n, hullzero(delta));
        for (int it = 0; it < 4; it++) {
            std::vector<I> En(n);
            for (int i = 0; i < n; i++) {
                I acc = z[i];
                for (int j = 0; j < n; j++) acc = acc + M[i][j] * E[j];
                En[i] = I{std::max(acc.lo, E[i].lo), std::min(acc.hi, E[i].hi)};
                if (En[i].lo > En[i].hi) return false;
            }
            E = En;
        }
        for (int i = 0; i < n; i++) X[i][col] = pt(xt[i]) + E[i];
    }
    return true;
}

// ------------------------------------------------------------------ node test
struct NodeResult {
    bool ok;
    double bound;
    std::string why;
};
static NodeResult node_test(const Sub& S, int branch, const std::vector<std::string>& basis,
                            const std::vector<double>& lo, const std::vector<double>& hi, double target) {
    NodeResult out{false, -1e300, ""};
    int K = (int)S.params.size();
    int n = 2 * (int)S.squares.size() + 1;
    int iL = n - 1;
    if ((int)basis.size() != n) {
        out.why = "basis size";
        return out;
    }
    std::set<std::string> uniq(basis.begin(), basis.end());
    if ((int)uniq.size() != n) {
        out.why = "duplicate basis rows";
        return out;
    }
    // point p0 and half-widths H (radians, rounded up)
    std::vector<double> p0(K);
    std::vector<double> Hr(K);
    for (int k = 0; k < K; k++) {
        if (!(lo[k] <= hi[k])) {
            out.why = "empty box";
            return out;
        }
        p0[k] = 0.5 * (lo[k] + hi[k]);
        if (!(p0[k] >= lo[k] && p0[k] <= hi[k])) p0[k] = lo[k];
        double h = std::max(up(p0[k] - lo[k]), up(hi[k] - p0[k]));
        Hr[k] = deg2rad(pt(h)).hi;
    }
    Ctx C0, CB;
    try {
        make_ctx(C0, S, branch, p0, p0);
        make_ctx(CB, S, branch, lo, hi);
    } catch (std::exception& e) {
        out.why = std::string("ctx: ") + e.what();
        return out;
    }
    std::vector<Row> R0(n), RB(n);
    try {
        for (int i = 0; i < n; i++) {
            R0[i] = make_row(C0, basis[i]);
            RB[i] = make_row(CB, basis[i]);
        }
    } catch (std::exception& e) {
        out.why = std::string("row: ") + e.what();
        return out;
    }
    // point system: B0 x0 = r0, B0^T lam0 = -e_L
    Mi B0(n, std::vector<I>(n, pt(0.0))), r0(n, std::vector<I>(1)), B0T(n, std::vector<I>(n, pt(0.0)));
    Mi eL(n, std::vector<I>(1, pt(0.0)));
    eL[iL][0] = pt(-1.0);
    for (int i = 0; i < n; i++) {
        for (auto& cv : R0[i].coef) {
            B0[i][cv.first] = B0[i][cv.first] + cv.second.v;
        }
        r0[i][0] = R0[i].rhs.v;
    }
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) B0T[j][i] = B0[i][j];
    Mi X0, L0;
    if (!verified_solve(B0, r0, X0)) {
        out.why = "point solve";
        return out;
    }
    if (!verified_solve(B0T, eL, L0)) {
        out.why = "point dual solve";
        return out;
    }
    I g0 = X0[iL][0];
    // box system: B(P)^T and Rk = (d_k B(P))^T lam0
    Mi BT(n, std::vector<I>(n, pt(0.0))), Rk(n, std::vector<I>(K, pt(0.0)));
    for (int i = 0; i < n; i++) {
        for (auto& cv : RB[i].coef) {
            int j = cv.first;
            BT[j][i] = BT[j][i] + cv.second.v;
            for (int k = 0; k < K; k++) Rk[j][k] = Rk[j][k] + cv.second.g[k] * L0[i][0];
        }
    }
    Mi Y;
    if (!verified_solve(BT, Rk, Y)) {
        out.why = "box dual solve";
        return out;
    }
    std::vector<I> Lam(n);
    for (int i = 0; i < n; i++) {
        I acc = L0[i][0];
        for (int k = 0; k < K; k++) acc = acc - Y[i][k] * hullzero(Hr[k]);
        Lam[i] = acc;
    }
    if (getenv("S42_DEBUG") && std::string(getenv("S42_DEBUG")) == "2") {
        for (int i = 0; i < n; i++) fprintf(stderr, "LAM %d %.17g %.17g\n", i, Lam[i].lo, Lam[i].hi);
    }
    // Gamma_k = - sum_i Lam_i D_ik,  D_ik = d_k r_i(P) - sum_j d_k B_ij(P) x0_j
    double loss = 0.0;
    for (int k = 0; k < K; k++) {
        I G = pt(0.0);
        for (int i = 0; i < n; i++) {
            I Dik = RB[i].rhs.g[k];
            for (auto& cv : RB[i].coef) Dik = Dik - cv.second.g[k] * X0[cv.first][0];
            G = G - Lam[i] * Dik;
        }
        loss = up(loss + up(mag(G) * Hr[k]));
    }
    double pen = 0.0;
    for (int i = 0; i < n; i++) {
        if (Lam[i].lo < 0) pen = up(pen + up(-Lam[i].lo * slackbound(RB[i].type)));
    }
    double bound = dn(dn(g0.lo - loss) - pen);
    if (getenv("S42_DEBUG")) fprintf(stderr, "debug: g0=[%.15f,%.15f] loss=%.6e pen=%.6e bound=%.15f\nGLOW %.17g\n", g0.lo, g0.hi, loss, pen, bound, dn(g0.lo - loss));
    out.bound = bound;
    out.ok = bound >= target;
    if (!out.ok) out.why = "bound below target";
    return out;
}

// ------------------------------------------------------------------ minimal JSON
struct J {
    enum T { NUL, NUM, STR, ARR, OBJ, BOOL } t = NUL;
    double num = 0;
    std::string str;
    std::vector<J> arr;
    std::vector<std::pair<std::string, J>> obj;
    const J& at(const std::string& k) const {
        for (auto& kv : obj)
            if (kv.first == k) return kv.second;
        throw std::runtime_error("json key " + k);
    }
};
struct JP {
    const std::string& s;
    size_t p = 0;
    JP(const std::string& s_) : s(s_) {}
    void ws() {
        while (p < s.size() && isspace((unsigned char)s[p])) p++;
    }
    J parse() {
        ws();
        J v;
        if (p >= s.size()) throw std::runtime_error("json eof");
        char c = s[p];
        if (c == '[') {
            v.t = J::ARR;
            p++;
            ws();
            if (s[p] == ']') {
                p++;
                return v;
            }
            while (true) {
                v.arr.push_back(parse());
                ws();
                if (s[p] == ',') {
                    p++;
                    continue;
                }
                if (s[p] == ']') {
                    p++;
                    break;
                }
                throw std::runtime_error("json array");
            }
        } else if (c == '{') {
            v.t = J::OBJ;
            p++;
            ws();
            if (s[p] == '}') {
                p++;
                return v;
            }
            while (true) {
                ws();
                J k = parse();
                if (k.t != J::STR) throw std::runtime_error("json key");
                ws();
                if (s[p] != ':') throw std::runtime_error("json colon");
                p++;
                J val = parse();
                v.obj.push_back({k.str, val});
                ws();
                if (s[p] == ',') {
                    p++;
                    continue;
                }
                if (s[p] == '}') {
                    p++;
                    break;
                }
                throw std::runtime_error("json object");
            }
        } else if (c == '"') {
            v.t = J::STR;
            p++;
            while (s[p] != '"') {
                if (s[p] == '\\') {
                    p++;
                    v.str += s[p++];
                } else
                    v.str += s[p++];
            }
            p++;
        } else if (c == 't' || c == 'f') {
            v.t = J::BOOL;
            v.num = (c == 't');
            p += (c == 't') ? 4 : 5;
        } else if (c == 'n') {
            v.t = J::NUL;
            p += 4;
        } else {
            v.t = J::NUM;
            size_t q = p;
            while (q < s.size() && (isdigit((unsigned char)s[q]) || s[q] == '-' || s[q] == '+' || s[q] == '.' ||
                                    s[q] == 'e' || s[q] == 'E'))
                q++;
            v.num = atof(s.substr(p, q - p).c_str());
            v.str = s.substr(p, q - p);
            p = q;
        }
        return v;
    }
};

// ------------------------------------------------------------------ tree walk
struct Stats {
    long nodes = 0, leaves = 0, certs = 0, fails = 0;
    double min_margin = 1e300;
};
static bool walk(const Sub& S, const J& tree, size_t& pos, std::vector<double> lo, std::vector<double> hi,
                 std::set<int> pending, double target, Stats& st, std::string& err, int depth) {
    if (depth > 60) {
        err = "depth";
        return false;
    }
    if (pos >= tree.arr.size()) {
        err = "tree truncated";
        return false;
    }
    const J& e = tree.arr[pos++];
    if (e.t != J::ARR || e.arr.size() != 2) {
        err = "bad entry";
        return false;
    }
    st.nodes++;
    int split = (int)e.arr[0].num;
    for (auto& c : e.arr[1].arr) {
        int bi = (int)c.arr[0].num;
        if (!pending.count(bi)) {
            err = "branch not pending " + std::to_string(bi);
            return false;
        }
        std::vector<std::string> basis;
        for (auto& b : c.arr[1].arr) basis.push_back(b.str);
        NodeResult r = node_test(S, bi, basis, lo, hi, target);
        st.certs++;
        if (!r.ok) {
            st.fails++;
            err = "node test failed: " + r.why + " bound " + std::to_string(r.bound);
            return false;
        }
        st.min_margin = std::min(st.min_margin, r.bound - target);
        pending.erase(bi);
    }
    int K = (int)S.params.size();
    if (split < 0) {
        if (!pending.empty()) {
            err = "leaf with uncertified branches";
            return false;
        }
        st.leaves++;
        return true;
    }
    if (split >= K) {
        err = "bad split index";
        return false;
    }
    double m = 0.5 * (lo[split] + hi[split]);
    if (!(m > lo[split] && m < hi[split])) {
        err = "degenerate split";
        return false;
    }
    std::vector<double> hi1 = hi, lo2 = lo;
    hi1[split] = m;
    lo2[split] = m;
    if (!walk(S, tree, pos, lo, hi1, pending, target, st, err, depth + 1)) return false;
    if (!walk(S, tree, pos, lo2, hi, pending, target, st, err, depth + 1)) return false;
    return true;
}

// domain (compile time, quarter degrees): t in [T_LO_Q4/4, (T_LO_Q4+NT)/4], g in [G_LO_Q4/4, (G_LO_Q4+NG)/4], quarter slabs,
// 32 orthants of the frame tilts (params 7..11), relative block angles (params 2..6) in [-w, w]
#ifndef T_LO_Q4
#define T_LO_Q4 196
#endif
#ifndef G_LO_Q4
#define G_LO_Q4 142
#endif
#ifndef NT_V
#define NT_V 4
#endif
#ifndef NG_V
#define NG_V 4
#endif
static const int TQ = T_LO_Q4, GQ = G_LO_Q4, NT = NT_V, NG = NG_V;
static void root_box(int it, int ig, int orth, std::vector<double>& lo, std::vector<double>& hi) {
    const Sub& S = ARCH;
    int K = (int)S.params.size();   // 12
    lo.assign(K, 0.0);
    hi.assign(K, 0.0);
    lo[0] = (TQ + it) / 4.0; hi[0] = (TQ + it + 1) / 4.0;
    lo[1] = (GQ + ig) / 4.0; hi[1] = (GQ + ig + 1) / 4.0;
    for (int t = 2; t < 7; t++) { lo[t] = -W_DEG; hi[t] = W_DEG; }
    for (int u = 0; u < 5; u++) {
        int bit = (orth >> (4 - u)) & 1;
        if (bit) { lo[7 + u] = 0.0; hi[7 + u] = W_DEG; }
        else { lo[7 + u] = -W_DEG; hi[7 + u] = 0.0; }
    }
}
static int q4_of(const std::string& s) {   // "a" or "a/b" -> 4*value, must be an integer
    long num, den = 1;
    size_t sl = s.find('/');
    if (sl == std::string::npos) num = atol(s.c_str());
    else { num = atol(s.substr(0, sl).c_str()); den = atol(s.substr(sl + 1).c_str()); }
    if (den <= 0 || (4 * num) % den != 0) throw std::runtime_error("domain field not a quarter degree: " + s);
    return (int)(4 * num / den);
}
static bool PARTIAL = false;
static bool FAILFAST = false;
static int check_file(const char* fn, double target, Stats& st) {
    const Sub& S = ARCH;
    std::ifstream f(fn);
    if (!f) { fprintf(stderr, "cannot open %s\n", fn); return 2; }
    int north = 32;
    int nbr = 1 << (int)S.pp.size();
    std::map<std::tuple<int, int, int>, std::string> lines;
    std::string line;
    long nline = 0;
    while (std::getline(f, line)) {
        if (line.empty()) continue;
        nline++;
        JP jp(line);
        J d;
        try {
            d = jp.parse();
            (void)d.at("sub"); (void)d.at("w"); (void)d.at("target"); (void)d.at("variant"); (void)d.at("slab");
            (void)d.at("t0"); (void)d.at("g0"); (void)d.at("status"); (void)d.at("orth"); (void)d.at("tree");
        } catch (std::exception& e) { fprintf(stderr, "malformed certificate line %ld: %s\n", nline, e.what()); return 3; }
        if (d.at("sub").str != S.name) { fprintf(stderr, "wrong sub in line %ld\n", nline); return 3; }
        if (d.at("w").str != "1/10") { fprintf(stderr, "window differs\n"); return 3; }
        if (d.at("target").str != "4675550093604551/1000000000000000") { fprintf(stderr, "target differs\n"); return 3; }
        if (d.at("variant").str != "bisector") { fprintf(stderr, "not a bisector certificate\n"); return 3; }
        if (d.at("slab").str != "1/4") { fprintf(stderr, "domain fields differ\n"); return 3; }
        int it_ = q4_of(d.at("t0").str) - TQ, ig_ = q4_of(d.at("g0").str) - GQ;
        if (it_ < 0 || it_ >= NT || ig_ < 0 || ig_ >= NG) { fprintf(stderr, "root outside the domain\n"); return 3; }
        if (d.at("status").str != "ok") { fprintf(stderr, "root status %s\n", d.at("status").str.c_str()); return 3; }
        int orth = (int)d.at("orth").num;
        if (orth < 0 || orth >= north) { fprintf(stderr, "bad orthant\n"); return 3; }
        auto key = std::make_tuple(it_, ig_, orth);
        if (lines.count(key)) { fprintf(stderr, "duplicate root %d %d %d\n", it_, ig_, orth); return 3; }
        lines[key] = line;
    }
    long bad = 0;
    for (int it0 = 0; it0 < NT; it0++)
    for (int ig0 = 0; ig0 < NG; ig0++)
    for (int orth = 0; orth < north; orth++) {
        auto it = lines.find(std::make_tuple(it0, ig0, orth));
        if (it == lines.end()) {
            if (PARTIAL) continue;
            fprintf(stderr, "missing root %d %d %d\n", it0, ig0, orth);
            bad++;
            if (FAILFAST) return 1;
            continue;
        }
        JP jp(it->second);
        J d = jp.parse();
        const J& tree = d.at("tree");
        std::vector<double> lo, hi;
        root_box(it0, ig0, orth, lo, hi);
        std::set<int> pend;
        for (int b = 0; b < nbr; b++) pend.insert(b);
        size_t pos = 0;
        std::string err;
        bool ok = walk(S, tree, pos, lo, hi, pend, target, st, err, 0);
        if (ok && pos != tree.arr.size()) { ok = false; err = "trailing tree entries"; }
        if (!ok) {
            bad++;
            if (bad <= 20) fprintf(stderr, "root %d %d %d REJECTED: %s\n", it0, ig0, orth, err.c_str());
            if (FAILFAST) return 1;
        }
    }
    if (!PARTIAL && (long)lines.size() != (long)north * NT * NG) { fprintf(stderr, "%zu roots, expected %d\n", lines.size(), north * NT * NG); bad++; }
    return bad ? 1 : 0;
}

int main(int argc, char** argv) {
    if (fegetround() != FE_TONEAREST) { fprintf(stderr, "rounding mode not nearest\n"); return 9; }
    init_subs();
    U_TARGET = up(up(U_HI_DEC) + MU_C);
    {
        I w = deg2rad(pt(W_DEG)), w2 = deg2rad(pt(2 * W_DEG));
        if (!(isin(w).hi <= KAPPA_BB) || !(isin(w2).hi <= KAPPA_FF)) { fprintf(stderr, "kappa check failed\n"); return 9; }
        I s30 = isin(divpos(PI(), 6.0));
        I c60 = icos(divpos(PI(), 3.0));
        if (!(s30.lo <= 0.5 && s30.hi >= 0.5 && c60.lo <= 0.5 && c60.hi >= 0.5 && s30.hi - s30.lo < 1e-14)) {
            fprintf(stderr, "trig self-test failed\n");
            return 9;
        }
    }
    int a = 1;
    double target = U_TARGET;
    while (argc > a && (std::string(argv[a]) == "--target" || std::string(argv[a]) == "--fail-fast")) {
        if (std::string(argv[a]) == "--target") {
            target = atof(argv[a + 1]);
            a += 2;
            fprintf(stderr, "NEGATIVE-CONTROL MODE: target overridden to %.12f\n", target);
        } else { FAILFAST = true; a += 1; }
    }
    if (argc > a && std::string(argv[a]) == "--partial") { PARTIAL = true; a++; }
    if (argc - a != 1) { fprintf(stderr, "usage: check_l3 [--target T] [--fail-fast] [--partial] l3.jsonl\n"); return 2; }
    Stats st;
    int r = check_file(argv[a], target, st);
    printf("l3h BISECTOR: t in [%g, %g], g in [%g, %g] deg (quarter slabs x 32 frame orthants), window 0.1 deg: ", TQ / 4.0, (TQ + NT) / 4.0, GQ / 4.0, (GQ + NG) / 4.0);
    printf("nodes %ld leaves %ld node-certificates %ld failed %ld "
           "min margin over target %.3e; target %.17g -> %s\n", st.nodes, st.leaves, st.certs, st.fails, st.min_margin, target,
           r == 0 ? (PARTIAL ? "present roots verified (PARTIAL, not a proof)" : "ALL VERIFIED") : "REJECTED");
    return r;
}
