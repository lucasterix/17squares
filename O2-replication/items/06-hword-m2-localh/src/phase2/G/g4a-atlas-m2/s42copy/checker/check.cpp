// SECOND CHECKER for S4.2 (p2-s42-burns): open-type Burns word, window w_rel = w_fr = 1/10 degree.
//
// Independent re-implementation, written from the definitions in tex/burns_s42.tex (not from the Python code):
//   * own interval arithmetic on IEEE doubles (every operation computed round-to-nearest and widened
//     outward by one ulp with nextafter, which is rigorous: the exact result lies between the two
//     neighbours of its round-to-nearest value);
//   * own sin/cos enclosures (Taylor series in interval arithmetic + explicit remainder bound, monotonicity
//     on [-1.5, 1.5]); pi enclosed by its two neighbouring doubles;
//   * own interval linear algebra (approximate inverse of the midpoint matrix by Gauss-Jordan, residual
//     form x = x~ + e, e in z + M e, ||M||_inf < 1, then Krawczyk refinement);
//   * own forward differentiation (dual numbers over intervals);
//   * rows of the relaxed sub-word LPs rebuilt from their names by the definitions (Definition 3.1);
//   * the domain (b-ranges, slabs, window, orthants), the target U and the slack bounds are HARD-CODED;
//     the domain fields of the certificate are only compared, never used.
// Verifies every node certificate of every root: bound = g0 - sum_k |Gam_k| H_k - sum_i max(0,-Lam_i) S_i
// >= U_HI + MU_C, and the coverage (tree walk from the hard-coded root boxes by exact bisection, every
// branch certified on every leaf path).  Exit code 0 iff everything verifies.
//
// Usage: check <pocket.jsonl> <chain.jsonl>            (production; both files required)
//        check --target <T> <pocket.jsonl> <chain.jsonl>  (negative control only: other target)
//        check --single <sub> <branch> <lo..hi pairs (deg)> -- <basis names...>   (negative control: one box)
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
static const int KM = 8;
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
    {"L1", 3, 14, 'f', {{14, 0}}, {{14, 1}, {3, 0}, {3, 1}}},
    {"L2", 14, 1, 'b', {{14, 0}, {1, 0}}, {{14, 1}, {1, 1}}},
    {"L3", 1, 4, 'b', {{1, 0}, {4, 0}}, {{1, 1}, {4, 1}}},
    {"L4", 4, 6, 'f', {{4, 0}}, {{4, 1}, {6, 0}, {6, 1}}},
    {"L5", 6, 8, 'r', {{6, 1}, {8, 1}}, {{6, 0}, {8, 0}}},
    {"L6", 14, 11, 'b', {{14, 0}, {11, 0}}, {{14, 1}, {11, 1}}},
    {"L7", 11, 10, 'b', {{11, 0}, {10, 0}}, {{11, 1}, {10, 1}}},
    {"L8", 4, 10, 'b', {{4, 1}, {10, 1}}, {{4, 0}, {10, 0}}},
    {"L9", 9, 4, 'f', {{4, 1}}, {{4, 0}, {9, 0}, {9, 1}}},
    {"L10", 13, 9, 'r', {{13, 1}, {9, 1}}, {{13, 0}, {9, 0}}},
    {"L11", 10, 16, 'f', {{16, 1}}, {{16, 0}, {10, 0}, {10, 1}}},
};
static bool is_block(int q) { return q == 14 || q == 1 || q == 4 || q == 11 || q == 10; }

struct Sub {
    std::string name;
    std::vector<int> squares;
    std::vector<std::string> links;
    std::vector<std::string> params;
    std::vector<std::string> pp;      // parallel-pair links in branch-bit order
    std::map<int, std::vector<int>> tree;  // square -> integer coefficient per parameter
    double blo, bhi;                   // hard-coded b-range (degrees)
};
static Sub POCKET, CHAIN;
static void init_subs() {
    POCKET.name = "pocket";
    POCKET.squares = {3, 14, 11, 10, 4, 9, 13, 16};
    POCKET.links = {"L1", "L6", "L7", "L8", "L9", "L10", "L11"};
    POCKET.params = {"b", "r6", "r7", "r8", "d3", "d9", "d13", "d16"};
    POCKET.pp = {"L6", "L7", "L8", "L10"};
    // r8 = phi10 - phi4, r7 = phi10 - phi11, r6 = phi11 - phi14, frame angles = tilts
    POCKET.tree[4] = {1, 0, 0, 0, 0, 0, 0, 0};
    POCKET.tree[10] = {1, 0, 0, 1, 0, 0, 0, 0};
    POCKET.tree[11] = {1, 0, -1, 1, 0, 0, 0, 0};
    POCKET.tree[14] = {1, -1, -1, 1, 0, 0, 0, 0};
    POCKET.tree[3] = {0, 0, 0, 0, 1, 0, 0, 0};
    POCKET.tree[9] = {0, 0, 0, 0, 0, 1, 0, 0};
    POCKET.tree[13] = {0, 0, 0, 0, 0, 0, 1, 0};
    POCKET.tree[16] = {0, 0, 0, 0, 0, 0, 0, 1};
    POCKET.blo = 45.0;
    POCKET.bhi = 50.5;
    CHAIN.name = "chain";
    CHAIN.squares = {3, 14, 1, 4, 6, 8};
    CHAIN.links = {"L1", "L2", "L3", "L4", "L5"};
    CHAIN.params = {"b", "r2", "r3", "d3", "d6", "d8"};
    CHAIN.pp = {"L2", "L3", "L5"};
    // r3 = phi4 - phi1, r2 = phi1 - phi14
    CHAIN.tree[4] = {1, 0, 0, 0, 0, 0};
    CHAIN.tree[1] = {1, 0, -1, 0, 0, 0};
    CHAIN.tree[14] = {1, -1, -1, 0, 0, 0};
    CHAIN.tree[3] = {0, 0, 0, 1, 0, 0};
    CHAIN.tree[6] = {0, 0, 0, 0, 1, 0};
    CHAIN.tree[8] = {0, 0, 0, 0, 0, 1};
    CHAIN.blo = 50.5;
    CHAIN.bhi = 58.0;
}
static const Link& linkby(const std::string& n) {
    for (auto& l : LINKTAB)
        if (l.name == n) return l;
    throw std::runtime_error("unknown link " + n);
}

// hard-coded constants (tex Section 3-4)
static const double W_DEG = 0.1;               // w_rel = w_fr (the double 0.1 is > 1/10: boxes cover the domain)
static const double KAPPA_BB = 0.0017454;      // >= sin(0.1 deg), checked at start
static const double KAPPA_FF = 0.0034907;      // >= sin(0.2 deg), checked at start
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
        D cr = dcos(r), sr = dsin(r);
        rhoS[0] = scal(half, dconst(one) + cr + sr);
        rhoS[1] = scal(half, dconst(one) + cr - sr);
        nsig = 2;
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
        if (L.N.size() == 2) {
            int pos = -1;
            for (size_t u = 0; u < S.pp.size(); u++)
                if (S.pp[u] == ln) pos = (int)u;
            if (pos < 0) throw std::runtime_error("pp link missing");
            int bit = (C.branch >> ((int)S.pp.size() - 1 - pos)) & 1;
            na = L.N[bit];
        }
        D nx, ny;
        axis(C, na, nx, ny);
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

// hard-coded domains: main (orthant roots, 1/4-degree slabs) and far extension (full-window roots, 1-degree slabs)
struct Dom {
    std::string name;
    const Sub* S;
    double blo, bhi, slab;
    bool orthants;
};
static Dom DOM_POCKET, DOM_CHAIN, DOM_POCKETFAR, DOM_CHAINFAR, DOM_POCKETFAR2, DOM_POCKETFAR3, DOM_POCKETFAR4, DOM_POCKETFAR5, DOM_REGC1, DOM_REGC2;  // g4a: POCKETFAR2/3/4/5 added
static void init_doms() {
    DOM_POCKET = Dom{"pocket", &POCKET, 45.0, 50.5, 0.25, true};
    DOM_CHAIN = Dom{"chain", &CHAIN, 50.5, 58.0, 0.25, true};
    DOM_POCKETFAR = Dom{"pocketfar", &POCKET, 10.0, 45.0, 1.0, false};
    DOM_CHAINFAR = Dom{"chainfar", &CHAIN, 58.0, 80.0, 1.0, false};
    DOM_POCKETFAR2 = Dom{"pocketfar2", &POCKET, 57.0, 80.0, 1.0, false};  // g4a: M2 hub [10,33] deg via reflection
    DOM_POCKETFAR3 = Dom{"pocketfar3", &POCKET, 50.5, 51.5, 1.0, false};  // g4a: M2 hub [38.5,39.5]
    DOM_POCKETFAR4 = Dom{"pocketfar4", &POCKET, 56.0, 57.0, 1.0, false};  // g4a: M2 hub [33,34]
    DOM_POCKETFAR5 = Dom{"pocketfar5", &POCKET, 55.0, 56.0, 1.0, false};  // g4a: M2 hub [34,35]
    DOM_REGC1 = Dom{"regC1", &POCKET, 57.0, 60.0, 0.25, true};   // g4a restart: M2 hub [30,33] deg, MAIN mode (orthant roots)
    DOM_REGC2 = Dom{"regC2", &POCKET, 60.0, 80.0, 0.5, true};    // g4a restart: M2 hub [10,30] deg, MAIN mode, 1/2-degree slabs
}
static const Dom& dom_by_name(const std::string& n) {
    if (n == "pocket") return DOM_POCKET;
    if (n == "chain") return DOM_CHAIN;
    if (n == "pocketfar") return DOM_POCKETFAR;
    if (n == "chainfar") return DOM_CHAINFAR;
    if (n == "pocketfar2") return DOM_POCKETFAR2;
    if (n == "pocketfar3") return DOM_POCKETFAR3;
    if (n == "pocketfar4") return DOM_POCKETFAR4;
    if (n == "pocketfar5") return DOM_POCKETFAR5;
    if (n == "regC1") return DOM_REGC1;
    if (n == "regC2") return DOM_REGC2;
    throw std::runtime_error("unknown domain " + n);
}
static void root_box(const Dom& Dm, int slab, int orth, std::vector<double>& lo, std::vector<double>& hi) {
    const Sub& S = *Dm.S;
    int K = (int)S.params.size();
    lo.assign(K, 0.0);
    hi.assign(K, 0.0);
    lo[0] = Dm.blo + slab * Dm.slab;   // exact: small multiples of 1/4 resp. 1
    hi[0] = Dm.blo + (slab + 1) * Dm.slab;
    for (int t = 0; t < K - 1; t++) {
        if (!Dm.orthants) {
            lo[t + 1] = -W_DEG;
            hi[t + 1] = W_DEG;
            continue;
        }
        int bit = (orth >> (K - 2 - t)) & 1;
        if (bit) {
            lo[t + 1] = 0.0;
            hi[t + 1] = W_DEG;
        } else {
            lo[t + 1] = -W_DEG;
            hi[t + 1] = 0.0;
        }
    }
}

static bool PARTIAL = false;
static bool FAILFAST = false;
static int check_file(const Dom& Dm, const char* fn, double target, Stats& st) {
    const Sub& S = *Dm.S;
    std::ifstream f(fn);
    if (!f) {
        fprintf(stderr, "cannot open %s\n", fn);
        return 2;
    }
    int K = (int)S.params.size();
    int nslab = (int)std::lround((Dm.bhi - Dm.blo) / Dm.slab);
    int north = Dm.orthants ? (1 << (K - 1)) : 1;
    int nbr = 1 << (int)S.pp.size();
    // expected roots in order: slab-major, orthant-minor; each exactly once
    std::map<std::pair<int, int>, std::string> lines;
    std::string line;
    long nline = 0;
    while (std::getline(f, line)) {
        if (line.empty()) continue;
        nline++;
        JP jp(line);
        J d = jp.parse();
        if (d.at("sub").str != S.name) {
            fprintf(stderr, "wrong sub in line %ld\n", nline);
            return 3;
        }
        bool hasdom = false;
        for (auto& kv : d.obj)
            if (kv.first == "dom") hasdom = true;
        if (Dm.orthants ? hasdom : (!hasdom || d.at("dom").str != Dm.name)) {
            fprintf(stderr, "wrong domain field in line %ld\n", nline);
            return 3;
        }
        if (d.at("w").str != "1/10") {
            fprintf(stderr, "certificate window %s differs from the hard-coded 1/10\n", d.at("w").str.c_str());
            return 3;
        }
        if (d.at("target").str != "4675550093604551/1000000000000000") {
            fprintf(stderr, "certificate target %s differs from the primary target U_HI + 2e-5\n", d.at("target").str.c_str());
            return 3;
        }
        if (d.at("status").str != "ok") {
            fprintf(stderr, "root status %s\n", d.at("status").str.c_str());
            return 3;
        }
        int slab = (int)d.at("slab").num, orth = (int)d.at("orth").num;
        if (!Dm.orthants && orth != -1) {
            fprintf(stderr, "far root with orthant index\n");
            return 3;
        }
        if (lines.count({slab, orth})) {
            fprintf(stderr, "duplicate root %d %d\n", slab, orth);
            return 3;
        }
        lines[{slab, orth}] = line;
    }
    long bad = 0;
    for (int slab = 0; slab < nslab; slab++)
        for (int oi = 0; oi < north; oi++) {
            int orth = Dm.orthants ? oi : -1;
            auto it = lines.find({slab, orth});
            if (it == lines.end()) {
                if (PARTIAL) continue;
                fprintf(stderr, "%s: missing root slab %d orth %d\n", Dm.name.c_str(), slab, orth);
                bad++;
                if (FAILFAST) return 1;
                continue;
            }
            JP jp(it->second);
            J d = jp.parse();
            const J& tree = d.at("tree");
            std::vector<double> lo, hi;
            root_box(Dm, slab, orth, lo, hi);
            std::set<int> pend;
            for (int b = 0; b < nbr; b++) pend.insert(b);
            size_t pos = 0;
            std::string err;
            bool ok = walk(S, tree, pos, lo, hi, pend, target, st, err, 0);
            if (ok && pos != tree.arr.size()) {
                ok = false;
                err = "trailing tree entries";
            }
            if (!ok) {
                bad++;
                if (bad <= 20) fprintf(stderr, "%s: root slab %d orth %d REJECTED: %s\n", Dm.name.c_str(), slab, orth, err.c_str());
                if (FAILFAST) return 1;
            }
        }
    if (!PARTIAL && (long)lines.size() != (long)nslab * north) {
        fprintf(stderr, "%s: %zu roots in file, expected %d\n", Dm.name.c_str(), lines.size(), nslab * north);
        bad++;
    }
    return bad ? 1 : 0;
}

int main(int argc, char** argv) {
    if (fegetround() != FE_TONEAREST) {
        fprintf(stderr, "rounding mode not nearest\n");
        return 9;
    }
    init_subs();
    init_doms();
    // hard-coded constants checks
    U_TARGET = up(up(U_HI_DEC) + MU_C);        // >= U + MU_C, since U_HI_DEC's neighbour above exceeds 4675530093604551/10^15 > U
    {
        I w = deg2rad(pt(W_DEG)), w2 = deg2rad(pt(2 * W_DEG));
        if (!(isin(w).hi <= KAPPA_BB) || !(isin(w2).hi <= KAPPA_FF)) {
            fprintf(stderr, "kappa check failed\n");
            return 9;
        }
        // self-test of the trigonometric enclosures against known values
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
        } else {
            FAILFAST = true;
            a += 1;
        }
    }
    if (argc > a && std::string(argv[a]) == "--single") {
        // --single <sub> <branch> <lo_1> <hi_1> ... <lo_K> <hi_K> -- <basis...> [--target T]
        std::string sn = argv[a + 1];
        const Sub& S = (sn == "pocket") ? POCKET : CHAIN;
        int K = (int)S.params.size();
        int br = atoi(argv[a + 2]);
        std::vector<double> lo(K), hi(K);
        int p = a + 3;
        for (int k = 0; k < K; k++) {
            lo[k] = atof(argv[p++]);
            hi[k] = atof(argv[p++]);
        }
        if (std::string(argv[p]) != "--") {
            fprintf(stderr, "usage\n");
            return 2;
        }
        p++;
        std::vector<std::string> basis;
        while (p < argc && std::string(argv[p]) != "--target") basis.push_back(argv[p++]);
        if (p < argc) target = atof(argv[p + 1]);
        NodeResult r = node_test(S, br, basis, lo, hi, target);
        printf("single: ok=%d bound=%.12f target=%.12f why=%s\n", (int)r.ok, r.bound, target, r.why.c_str());
        return r.ok ? 0 : 1;
    }
    if (argc > a && std::string(argv[a]) == "--domain") {
        // g4a: FULL coverage check of one hard-coded domain (every root present exactly once, every node certificate verified)
        std::string sn = argv[a + 1];
        const Dom& Dm = dom_by_name(sn);
        Stats st;
        int r = check_file(Dm, argv[a + 2], target, st);
        printf("DOMAIN %s: b in [%g, %g] deg, nodes %ld leaves %ld node-certificates %ld failed %ld min margin over target %.3e -> %s\n",
               sn.c_str(), Dm.blo, Dm.bhi, st.nodes, st.leaves, st.certs, st.fails, st.min_margin, r == 0 ? "VERIFIED" : "REJECTED");
        return r;
    }
    if (argc > a && std::string(argv[a]) == "--partial") {
        // TESTING ONLY: verify the roots present in one file; never a proof of coverage
        PARTIAL = true;
        std::string sn = argv[a + 1];
        const Dom& Dm = dom_by_name(sn);
        Stats st;
        int r = check_file(Dm, argv[a + 2], target, st);
        printf("PARTIAL %s: nodes %ld leaves %ld node-certificates %ld failed %ld min margin %.3e -> %s\n", sn.c_str(),
               st.nodes, st.leaves, st.certs, st.fails, st.min_margin, r == 0 ? "present roots verified" : "REJECTED");
        return r;
    }
    int nf = argc - a;
    if (nf != 2 && nf != 4) {
        fprintf(stderr, "usage: check [--target T] [--fail-fast] pocket.jsonl chain.jsonl [pocketfar.jsonl chainfar.jsonl]\n");
        return 2;
    }
    const Dom* doms[4] = {&DOM_POCKET, &DOM_CHAIN, &DOM_POCKETFAR, &DOM_CHAINFAR};
    bool all = true;
    long tn = 0, tl = 0, tc = 0;
    for (int i = 0; i < nf; i++) {
        Stats st;
        int r = check_file(*doms[i], argv[a + i], target, st);
        printf("%-9s: b in [%g, %g] deg, nodes %ld leaves %ld node-certificates %ld failed %ld min margin over target %.3e -> %s\n",
               doms[i]->name.c_str(), doms[i]->blo, doms[i]->bhi, st.nodes, st.leaves, st.certs, st.fails, st.min_margin,
               r == 0 ? "VERIFIED" : "REJECTED");
        fflush(stdout);
        tn += st.nodes;
        tl += st.leaves;
        tc += st.certs;
        if (r != 0) {
            all = false;
            if (FAILFAST) break;
        }
    }
    printf("total: nodes %ld leaves %ld node-certificates %ld; target %.17g (U_HI + MU_C rounded up); window 0.1 deg\n", tn, tl,
           tc, target);
    if (all) printf("ALL VERIFIED: theorem for b in [%s] deg\n", nf == 2 ? "45, 58" : "10, 80");
    else printf("NOT VERIFIED\n");
    return all ? 0 : 1;
}
