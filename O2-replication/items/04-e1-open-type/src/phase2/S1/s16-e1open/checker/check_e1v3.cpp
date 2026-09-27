// SECOND CHECKER for p2-s16-e1open: E1 open-type word theorem.  VERSION 3 (27 Sep 2026, attempt 3): adds the far-field
// domain 'wide' (wide_block.inc: cells with windows up to 3 deg, no tiling, window profile per theta-slab) and widens the
// formula-domain guards for frame angles and bb/ff relative angles from 0.05 to 0.12 rad (tex Prop. LP domain facts:
// frame angles <= 3 deg, bb/ff relative angles <= 6 deg); later in attempt 3 the relative-angle guard was raised to 0.5 rad
// (interval dependency inflates r = phi_B - phi_A on wide boxes) and the checker-side subdivision depth from 10 to 14.  VERSION 2 (27 Sep 2026): adds the near-field
// domain 'near' (cells with their own window, read from the certificate lines, tiling of [48,52]x[30.5,42.75] checked
// here), the new tree format [branch, 'M'|'H', payload, squares, value], the row LU (L <= ULOC_C) and handover
// certificates 'H' (26 core coordinates x 2 signs within TOLC of E1, SEMI-E1 angular region checked here).
//
// Written from the definitions of tex/e1_open.tex (Sections 2-4), NOT from the Python primary (code/word.py,
// code/rig.py, code/bb.py):
//   * interval core (outward-rounded double intervals: every operation rounded to nearest and widened by one ulp
//     with nextafter; Taylor sin/cos with explicit remainder; verified linear solve by approximate inverse +
//     residual + Krawczyk-type refinement) and the minimal JSON reader are taken verbatim from the S4.2 checker
//     (phase2/S4/s42-burns/checker/check.cpp, sha256 prefix a44372283621486e), a code base independent of this
//     task's primary (python-flint arb);
//   * E1 geometry, link table, tree coordinates, the rows W, S, M, T, N with their V parts, models and sub-models,
//     the node test with the V part, the hard-coded domains and the coverage walk are new code.
// A node certificate (branch, basis row names, optional sub-model square list) is re-verified on the checker's
// own box (exact bisection of the hard-coded root boxes in double arithmetic):
//   bound = lo(gs0) - sum_k |Gam_k| H_k + lo(sum_i (-vc_i Lam_i) |sin va_i|(P)) - sum_i max(0, -lo Lam_i) S_t(i)
//   must be >= target (U_HI rounded up + MU_C).
// Coverage: every hard-coded root present exactly once, tree walk by bisection, every branch of the model
// certified on every root-to-leaf path.  Exit code 0 iff everything verifies.
//
// Usage: check_e1 [--target T] [--fail-fast] [--partial] <domain> <file.jsonl> [<domain> <file.jsonl> ...]
//        check_e1 --single <model> <branch> <sq-list|all> <lo_1> <hi_1> ... <lo_K> <hi_K> -- <basis...>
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

#include "core_interval.inc"

// |sin| enclosure over an interval inside [-1.5, 1.5]
static I iabs_sin(I a) {
    if (!(a.lo >= -1.5 && a.hi <= 1.5)) throw std::runtime_error("abs_sin domain");
    double m = std::max(std::fabs(a.lo), std::fabs(a.hi));
    double hi = sin_pt(m).hi;
    double lo;
    if (a.lo > 0) lo = sin_pt(a.lo).lo;
    else if (a.hi < 0) lo = sin_pt(-a.hi).lo;
    else lo = 0.0;
    if (lo < 0) lo = 0.0;
    return I{lo, hi};
}
static I idiv(I a, I b) {  // b > 0
    if (!(b.lo > 0)) throw std::runtime_error("div by non-positive");
    double c[4] = {a.lo / b.lo, a.lo / b.hi, a.hi / b.lo, a.hi / b.hi};
    return I{dn(*std::min_element(c, c + 4)), up(*std::max_element(c, c + 4))};
}

// ------------------------------------------------------------------ dual numbers
static const int KM = 16;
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
static D ddiv(const D& a, const D& b) {  // b.v > 0
    D r;
    r.v = idiv(a.v, b.v);
    I b2 = b.v * b.v;
    for (int k = 0; k < KM; k++) r.g[k] = idiv(a.g[k] * b.v - a.v * b.g[k], b2);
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

// ------------------------------------------------------------------ E1 geometry (tex Definition 2.1, Table 1)
// E1 normal form: 2-stack 2/6 bottom-left on the left wall, chain corner square 14 top-right.
// Square q at angle phi_q: axes (q,0) = u_q = (cos phi_q, sin phi_q), (q,1) = v_q = (-sin phi_q, cos phi_q).
static bool is_block(int q) { return q == 0 || q == 3 || q == 4 || q == 5 || q == 8 || q == 13; }
static bool is_frame(int q) {
    return q == 1 || q == 2 || q == 6 || q == 10 || q == 11 || q == 12 || q == 14 || q == 15 || q == 16;
}
struct SAx {
    int q, k, s;
};
struct Ax {
    int q, k;
};
struct Link {
    std::string name;
    int A, B;
    char kind;  // 'b' block-block, 'f' frame-frame (parallel pairs); 'x' block-frame; 'p' 7-frame; 'q' 8-7
    std::vector<SAx> N;
    std::vector<Ax> T;
};
// Table 1 of the tex (link, A -> B, kind, candidate separating normals, transverse axes)
static const std::vector<Link> LINKTAB = {
    {"b38", 3, 8, 'b', {{3, 0, 1}, {8, 0, 1}}, {{3, 1}, {8, 1}}},
    {"b80", 8, 0, 'b', {{8, 0, 1}, {0, 0, 1}}, {{8, 1}, {0, 1}}},
    {"b313", 3, 13, 'b', {{3, 1, -1}, {13, 1, -1}}, {{3, 0}, {13, 0}}},
    {"b48", 4, 8, 'b', {{4, 1, 1}, {8, 1, 1}}, {{4, 0}, {8, 0}}},
    {"b05", 0, 5, 'b', {{0, 1, -1}, {5, 1, -1}}, {{0, 0}, {5, 0}}},
    {"f26", 2, 6, 'f', {{2, 1, 1}, {6, 1, 1}}, {{2, 0}, {6, 0}}},
    {"f1112", 11, 12, 'f', {{11, 0, -1}, {12, 0, -1}}, {{11, 1}, {12, 1}}},
    {"f1116", 11, 16, 'f', {{11, 1, 1}, {16, 1, 1}}, {{11, 0}, {16, 0}}},
    {"x36", 3, 6, 'x', {{3, 0, -1}}, {{3, 1}, {6, 0}, {6, 1}}},
    {"x014", 0, 14, 'x', {{0, 0, 1}}, {{0, 1}, {14, 0}, {14, 1}}},
    {"x315", 3, 15, 'x', {{3, 1, 1}}, {{3, 0}, {15, 0}, {15, 1}}},
    {"x010", 0, 10, 'x', {{0, 1, 1}}, {{0, 0}, {10, 0}, {10, 1}}},
    {"x1312", 13, 12, 'x', {{13, 1, -1}}, {{13, 0}, {12, 0}, {12, 1}}},
    {"x416", 4, 16, 'x', {{4, 1, -1}}, {{4, 0}, {16, 0}, {16, 1}}},
    {"x165", 16, 5, 'x', {{16, 1, 1}}, {{16, 0}, {5, 0}, {5, 1}}},
    {"p71", 7, 1, 'p', {{7, 1, 1}}, {{7, 0}, {1, 0}, {1, 1}}},
    {"p710", 7, 10, 'p', {{7, 0, 1}}, {{7, 1}, {10, 0}, {10, 1}}},
    {"p715", 7, 15, 'p', {{7, 0, -1}}, {{7, 1}, {15, 0}, {15, 1}}},
    {"p87", 8, 7, 'q', {{8, 1, 1}}, {{8, 0}, {7, 0}, {7, 1}}},
};
static const Link& linkby(const std::string& n) {
    for (auto& L : LINKTAB)
        if (L.name == n) return L;
    throw std::runtime_error("unknown link " + n);
}

// models (tex Definition 3.1): squares, links, merged pairs, parameters, branched pairs (link order)
struct Model {
    std::string name;
    std::vector<int> squares;
    std::vector<std::string> links;
    std::set<std::string> merge;
    std::vector<std::string> params;
    std::vector<std::string> pp;  // branched parallel pairs, bit order: pp[0] = highest bit
};
static Model FULL, CHAIN;
static bool is_pp(const std::string& n) {
    char c = linkby(n).kind;
    return c == 'b' || c == 'f';
}
static void init_models() {
    FULL.name = "full";
    FULL.squares = {0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16};
    for (auto& L : LINKTAB) FULL.links.push_back(L.name);
    FULL.merge = {"b38", "b80", "b05", "f26", "f1112", "f1116"};
    FULL.params = {"th", "r38", "r80", "r313", "r48", "r05", "d1", "d2", "d6", "d10", "d11", "d12", "d14", "d15", "d16", "p7"};
    CHAIN.name = "chain";
    CHAIN.squares = {2, 6, 3, 8, 0, 14};
    CHAIN.links = {"f26", "x36", "b38", "b80", "x014"};
    CHAIN.params = {"th", "r38", "r80", "d2", "d6", "d14"};
    for (Model* M : {&FULL, &CHAIN}) {
        M->pp.clear();
        for (auto& n : M->links)
            if (is_pp(n) && !M->merge.count(n)) M->pp.push_back(n);
    }
}
// sub-model with the given squares (must be a subset of the model's squares); links with both ends kept
static Model submodel(const Model& M, const std::vector<int>& sq) {
    Model S = M;
    std::set<int> keep(sq.begin(), sq.end());
    for (int q : sq)
        if (std::find(M.squares.begin(), M.squares.end(), q) == M.squares.end())
            throw std::runtime_error("sub-model square not in model");
    S.squares.clear();
    for (int q : M.squares)
        if (keep.count(q)) S.squares.push_back(q);
    if (S.squares.size() != keep.size()) throw std::runtime_error("duplicate sub-model squares");
    S.links.clear();
    for (auto& n : M.links) {
        const Link& L = linkby(n);
        if (keep.count(L.A) && keep.count(L.B)) S.links.push_back(n);
    }
    // pp (branch bit positions) stay those of the parent model
    return S;
}

// tree coordinates (tex Definition 2.3): angle of each square as a +-1 combination of parameters
static D angle_of(int q, const std::map<std::string, D>& P) {
    auto g = [&](const char* n) -> D {
        auto it = P.find(n);
        if (it == P.end()) return dconst(pt(0.0));
        return it->second;
    };
    switch (q) {
        case 8: return g("th");
        case 3: return g("th") - g("r38");
        case 0: return g("th") + g("r80");
        case 4: return g("th") - g("r48");
        case 13: return g("th") - g("r38") + g("r313");
        case 5: return g("th") + g("r80") + g("r05");
        case 7: return g("p7");
        case 1: return g("d1");
        case 2: return g("d2");
        case 6: return g("d6");
        case 10: return g("d10");
        case 11: return g("d11");
        case 12: return g("d12");
        case 14: return g("d14");
        case 15: return g("d15");
        case 16: return g("d16");
    }
    throw std::runtime_error("angle_of: bad square");
}

struct Ctx {
    const Model* M;
    int branch;
    std::map<int, D> ang, c, s;
};
static int varx(const Model& M, int q) {
    for (size_t i = 0; i < M.squares.size(); i++)
        if (M.squares[i] == q) return 2 * (int)i;
    throw std::runtime_error("square not in model");
}
static int varL(const Model& M) { return 2 * (int)M.squares.size(); }

static void make_ctx(Ctx& C, const Model& M, int branch, const std::vector<double>& lo, const std::vector<double>& hi) {
    C.M = &M;
    C.branch = branch;
    int K = (int)M.params.size();
    if (K > KM) throw std::runtime_error("too many params");
    std::map<std::string, D> P;
    for (int k = 0; k < K; k++) {
        if (!(lo[k] <= hi[k])) throw std::runtime_error("empty box");
        D p = dconst(deg2rad(iv(lo[k], hi[k])));
        p.g[k] = pt(1.0);
        P[M.params[k]] = p;
    }
    for (int q : M.squares) {
        D a = angle_of(q, P);
        // domain of the formulas (tex Lemma 3.2): block angles and phi7 in (0, pi/2); frame angles small
        if (is_frame(q)) {
            if (!(a.v.lo > -0.12 && a.v.hi < 0.12)) throw std::runtime_error("frame angle domain");
        } else {
            if (!(a.v.lo > 0.05 && a.v.hi < 1.5)) throw std::runtime_error("block/pocket angle domain");
        }
        C.ang[q] = a;
        C.c[q] = dcos(a);
        C.s[q] = dsin(a);
    }
}
static void axisv(Ctx& C, int q, int k, int s, D& mx, D& my) {
    if (k == 0) {
        mx = C.c.at(q);
        my = C.s.at(q);
    } else {
        mx = -C.s.at(q);
        my = C.c.at(q);
    }
    if (s == -1) {
        mx = -mx;
        my = -my;
    }
}

struct Row {
    std::vector<std::pair<int, D>> coef;
    D rs;        // smooth part of the right side
    double vc;   // V part coefficient (0, +0.5, -0.5): r = rs + vc |sin va|
    D va;
    char type;
};

// rho of a link as (smooth part, V coefficient, V angle) -- tex Definition 3.1
static void link_rho(Ctx& C, const Link& L, D& rs, double& vc, D& va) {
    I half = pt(0.5), one = pt(1.0);
    if (L.kind == 'b' || L.kind == 'f') {
        D r = C.ang.at(L.B) - C.ang.at(L.A);
        if (!(r.v.lo > -0.5 && r.v.hi < 0.5)) throw std::runtime_error("relative angle domain");  // v3: 0.5 rad < pi/4 (formula domain |r| < pi/2); interval dependency inflates r on wide boxes
        rs = scal(half, dconst(one) + dcos(r));
        vc = 0.5;
        va = r;
    } else if (L.kind == 'x' || L.kind == 'p') {
        int big = (L.kind == 'x') ? (is_block(L.A) ? L.A : L.B) : 7;
        int frm = (L.kind == 'x') ? (is_block(L.A) ? L.B : L.A) : (L.A == 7 ? L.B : L.A);
        if (!is_frame(frm)) throw std::runtime_error("link class");
        D a = C.ang.at(big) - C.ang.at(frm);
        if (!(a.v.lo > 0.05 && a.v.hi < 1.5)) throw std::runtime_error("bf/pf angle domain");
        rs = scal(half, dconst(one) + dcos(a) + dsin(a));
        vc = 0.0;
        va = dconst(pt(0.0));
    } else if (L.kind == 'q') {
        D a = C.ang.at(8) - C.ang.at(7);
        if (!(a.v.lo > -1.5 && a.v.hi < 1.5)) throw std::runtime_error("pb angle domain");
        rs = scal(half, dconst(one) + dcos(a));
        vc = 0.5;
        va = a;
    } else
        throw std::runtime_error("link kind");
}

static int parse_int(const std::string& s, size_t& p) {
    if (p >= s.size() || !isdigit((unsigned char)s[p])) throw std::runtime_error("expected digit in " + s);
    int v = 0;
    while (p < s.size() && isdigit((unsigned char)s[p])) v = v * 10 + (s[p++] - '0');
    return v;
}

// build a row from its name, validating it against the (sub-)model
static double ULOC_C = 0.0;  // set in main: up(U_HI_DEC + 1/1600) >= primary U_LOC
static Row make_row(Ctx& C, const std::string& nm) {
    const Model& M = *C.M;
    Row R;
    R.vc = 0.0;
    R.va = dconst(pt(0.0));
    if (nm.empty()) throw std::runtime_error("empty row name");
    if (nm == "LU") {  // L <= ULOC_C (valid for the packings the handover claim is about)
        if (!(ULOC_C > 4.6)) throw std::runtime_error("LU without ULOC");
        R.coef.push_back({varL(M), dconst(pt(1.0))});
        R.rs = dconst(pt(ULOC_C));
        R.type = 'U';
        return R;
    }
    char t = nm[0];
    if (t == 'W') {  // W<q><x|y><lo|hi>
        size_t p = 1;
        int q = parse_int(nm, p);
        if (p + 3 != nm.size()) throw std::runtime_error("bad W " + nm);
        char coord = nm[p];
        std::string side = nm.substr(p + 1, 2);
        if ((coord != 'x' && coord != 'y') || (side != "lo" && side != "hi")) throw std::runtime_error("bad W " + nm);
        int ix = varx(M, q) + (coord == 'y' ? 1 : 0);
        if (side == "lo") {
            R.coef.push_back({ix, dconst(pt(-1.0))});
        } else {
            R.coef.push_back({ix, dconst(pt(1.0))});
            R.coef.push_back({varL(M), dconst(pt(-1.0))});
        }
        // r = -om/2; block and 7: om = cos + sin; frame: om = cos d + |sin d|
        if (is_frame(q)) {
            R.rs = scal(pt(-0.5), C.c.at(q));
            R.vc = -0.5;
            R.va = C.ang.at(q);
        } else {
            R.rs = scal(pt(-0.5), C.c.at(q) + C.s.at(q));
        }
        R.type = 'W';
        return R;
    }
    if (t != 'S' && t != 'M' && t != 'T' && t != 'N') throw std::runtime_error("bad row type " + nm);
    size_t p = 1;
    std::string ln;
    while (p < nm.size() && nm[p] != '_') ln += nm[p++];
    if (std::find(M.links.begin(), M.links.end(), ln) == M.links.end()) throw std::runtime_error("link not in model " + nm);
    const Link& L = linkby(ln);
    int ixA = varx(M, L.A), ixB = varx(M, L.B);
    D rs;
    double vc;
    D va;
    link_rho(C, L, rs, vc, va);
    auto put_neg = [&](const D& mx, const D& my) {  // -m.Delta
        R.coef.push_back({ixB, -mx});
        R.coef.push_back({ixB + 1, -my});
        R.coef.push_back({ixA, mx});
        R.coef.push_back({ixA + 1, my});
    };
    auto put_pos = [&](const D& mx, const D& my) {  // +m.Delta
        R.coef.push_back({ixB, mx});
        R.coef.push_back({ixB + 1, my});
        R.coef.push_back({ixA, -mx});
        R.coef.push_back({ixA + 1, -my});
    };
    bool merged = M.merge.count(ln) > 0;
    if (t == 'S') {  // separation along the branch normal: -n.Delta <= -rho
        if (p != nm.size()) throw std::runtime_error("bad S " + nm);
        if (merged) throw std::runtime_error("S row of a merged pair " + nm);
        SAx n = L.N[0];
        if (L.N.size() == 2) {
            int pos = -1;
            for (size_t u = 0; u < M.pp.size(); u++)
                if (M.pp[u] == ln) pos = (int)u;
            if (pos < 0) throw std::runtime_error("branched pair missing " + nm);
            int bit = (C.branch >> ((int)M.pp.size() - 1 - pos)) & 1;
            n = L.N[bit];
        }
        D mx, my;
        axisv(C, n.q, n.k, n.s, mx, my);
        put_neg(mx, my);
        R.rs = -rs;
        R.vc = -vc;
        R.va = va;
        R.type = 'S';
        return R;
    }
    if (t == 'M') {  // merged: -n_m.Delta <= -cos r / cos(r/2), n_m = signed axis N[0] rotated by r/2
        if (p != nm.size()) throw std::runtime_error("bad M " + nm);
        if (!merged) throw std::runtime_error("M row of a non-merged pair " + nm);
        D r = C.ang.at(L.B) - C.ang.at(L.A);
        D am = C.ang.at(L.N[0].q) + scal(pt(0.5), r);  // mean angle (phi_A + phi_B)/2 (N[0] is an axis of A)
        if (L.N[0].q != L.A) throw std::runtime_error("merged normal owner");
        D ca = dcos(am), sa = dsin(am);
        D mx, my;
        if (L.N[0].k == 0) {
            mx = ca;
            my = sa;
        } else {
            mx = -sa;
            my = ca;
        }
        if (L.N[0].s == -1) {
            mx = -mx;
            my = -my;
        }
        put_neg(mx, my);
        R.rs = -ddiv(dcos(r), dcos(scal(pt(0.5), r)));
        R.vc = 0.0;
        R.type = 'M';
        return R;
    }
    // T<link>_<q><k><+|->   or   N<link>_<q><k><+|->
    if (p >= nm.size() || nm[p] != '_') throw std::runtime_error("bad cell " + nm);
    p++;
    std::string rest = nm.substr(p);
    if (rest.size() < 3) throw std::runtime_error("bad cell " + nm);
    char sg = rest.back();
    rest.pop_back();
    if (sg != '+' && sg != '-') throw std::runtime_error("bad cell sign " + nm);
    int k = rest.back() - '0';
    rest.pop_back();
    if (k != 0 && k != 1) throw std::runtime_error("bad cell axis " + nm);
    size_t pq = 0;
    int q = parse_int(rest, pq);
    if (pq != rest.size()) throw std::runtime_error("bad cell square " + nm);
    D mx, my;
    if (t == 'T') {
        bool found = false;
        for (auto& a : L.T)
            if (a.q == q && a.k == k) found = true;
        if (!found) throw std::runtime_error("axis not transverse " + nm);
        axisv(C, q, k, 1, mx, my);
        if (sg == '+') put_pos(mx, my);  // m.Delta <= rho
        else put_neg(mx, my);            // -m.Delta <= rho
    } else {
        int s = (sg == '+') ? 1 : -1;
        bool found = false;
        for (auto& a : L.N)
            if (a.q == q && a.k == k && a.s == s) found = true;
        if (!found) throw std::runtime_error("axis not candidate " + nm);
        axisv(C, q, k, s, mx, my);
        put_neg(mx, my);  // -n.Delta <= rho
    }
    R.rs = rs;
    R.vc = vc;
    R.va = va;
    R.type = t;
    return R;
}

static double slackbound(char t) {  // tex Lemma 3.4 (packings of the type with L <= 4.677)
    switch (t) {
        case 'W': return 3.68;
        case 'S': return 4.25;
        case 'M': return 4.25;
        case 'T': return 2.5;
        case 'N': return 6.5;
        case 'U': return 0.7;  // ULOC_C - L <= ULOC_C - 4 < 0.7 (16 unit squares: L^2 >= 16)
    }
    throw std::runtime_error("slack type");
}

#include "core_linalg.inc"

// ------------------------------------------------------------------ node test (tex Theorem 4.3)
struct NodeResult {
    bool ok;
    double bound;
    std::string why;
};
static NodeResult node_test(const Model& M, int branch, const std::vector<std::string>& basis,
                            const std::vector<double>& lo, const std::vector<double>& hi, double target,
                            int objvar = -1, int objsgn = 1) {
    NodeResult out{false, -1e300, ""};
    int K = (int)M.params.size();
    int n = 2 * (int)M.squares.size() + 1;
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
    std::vector<double> p0(K), Hr(K);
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
    std::vector<Row> R0(n), RB(n);
    try {
        make_ctx(C0, M, branch, p0, p0);
        make_ctx(CB, M, branch, lo, hi);
        for (int i = 0; i < n; i++) {
            R0[i] = make_row(C0, basis[i]);
            RB[i] = make_row(CB, basis[i]);
        }
    } catch (std::exception& e) {
        out.why = std::string("rows: ") + e.what();
        return out;
    }
    // fold (tex Remark 4.4): a V part whose argument has a fixed sign on the whole box is smooth there,
    // |sin a| = sigma sin a; it is moved into the smooth right side of the point row and of the box row.
    if (!getenv("CHECK_NOFOLD")) {
        for (int i = 0; i < n; i++) {
            if (RB[i].vc == 0.0) continue;
            double sg = 0.0;
            if (RB[i].va.v.lo > 0) sg = 1.0;
            else if (RB[i].va.v.hi < 0) sg = -1.0;
            if (sg == 0.0) continue;
            RB[i].rs = RB[i].rs + scal(pt(RB[i].vc * sg), dsin(RB[i].va));
            R0[i].rs = R0[i].rs + scal(pt(R0[i].vc * sg), dsin(R0[i].va));
            RB[i].vc = 0.0;
            R0[i].vc = 0.0;
        }
    }
    Mi B0(n, std::vector<I>(n, pt(0.0))), r0(n, std::vector<I>(1)), B0T(n, std::vector<I>(n, pt(0.0)));
    Mi eL(n, std::vector<I>(1, pt(0.0)));
    int oj = objvar < 0 ? iL : objvar;
    if (oj >= n || (objsgn != 1 && objsgn != -1)) {
        out.why = "objective";
        return out;
    }
    eL[oj][0] = pt(objsgn == 1 ? -1.0 : 1.0);  // lambda0 = -B0^{-T} (objsgn e_oj)
    for (int i = 0; i < n; i++) {
        for (auto& cv : R0[i].coef) B0[i][cv.first] = B0[i][cv.first] + cv.second.v;
        r0[i][0] = R0[i].rs.v;  // smooth part only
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
    I gs0 = objsgn == 1 ? X0[oj][0] : pt(0.0) - X0[oj][0];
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
    double loss = 0.0;
    for (int k = 0; k < K; k++) {
        I G = pt(0.0);
        for (int i = 0; i < n; i++) {
            I Dik = RB[i].rs.g[k];
            for (auto& cv : RB[i].coef) Dik = Dik - cv.second.g[k] * X0[cv.first][0];
            G = G - Lam[i] * Dik;
        }
        loss = up(loss + up(mag(G) * Hr[k]));
    }
    I vsum = pt(0.0);
    try {
        for (int i = 0; i < n; i++) {
            if (RB[i].vc == 0.0) continue;
            I sr = iabs_sin(RB[i].va.v);
            vsum = vsum + (pt(-RB[i].vc) * Lam[i]) * sr;
        }
    } catch (std::exception& e) {
        out.why = std::string("vpart: ") + e.what();
        return out;
    }
    double pen = 0.0;
    for (int i = 0; i < n; i++)
        if (Lam[i].lo < 0) pen = up(pen + up(-Lam[i].lo * slackbound(RB[i].type)));
    double bound = dn(dn(dn(gs0.lo - loss) + vsum.lo) - pen);
    if (getenv("CHECK_PARTS"))
        fprintf(stderr, "PARTS gs0 [%.12f,%.12f] loss %.3e vsum.lo %.3e pen %.3e bound %.12f\n", gs0.lo, gs0.hi, loss, vsum.lo, pen, bound);
    out.bound = bound;
    out.ok = bound >= target;
    if (!out.ok) out.why = "bound below target";
    return out;
}

// checker-side subdivision: a certificate (branch, basis) valid on every sub-box of a partition is valid on the box
static NodeResult node_test_sub(const Model& M, int branch, const std::vector<std::string>& basis,
                                const std::vector<double>& lo, const std::vector<double>& hi, double target, int depth,
                                long& nsub, int objvar = -1, int objsgn = 1) {
    NodeResult r = node_test(M, branch, basis, lo, hi, target, objvar, objsgn);
    if (r.ok || depth >= 14 || r.why.rfind("rows:", 0) == 0 || r.why == "basis size" || r.why == "duplicate basis rows")
        return r;
    // split the parameter with the largest weighted width (hub angle and phi7 weighted 4: they carry the
    // variation of the basis matrix; any choice is valid)
    int K = (int)M.params.size(), k = 0;
    auto wt = [&](int t) { return (hi[t] - lo[t]) * ((M.params[t] == "th" || M.params[t] == "p7") ? 4.0 : 1.0); };
    for (int t = 1; t < K; t++)
        if (wt(t) > wt(k)) k = t;
    double m = 0.5 * (lo[k] + hi[k]);
    if (!(m > lo[k] && m < hi[k])) return r;
    std::vector<double> hi1 = hi, lo2 = lo;
    hi1[k] = m;
    lo2[k] = m;
    nsub++;
    NodeResult a = node_test_sub(M, branch, basis, lo, hi1, target, depth + 1, nsub, objvar, objsgn);
    if (!a.ok) return a;
    NodeResult b = node_test_sub(M, branch, basis, lo2, hi, target, depth + 1, nsub, objvar, objsgn);
    if (!b.ok) return b;
    return NodeResult{true, std::min(a.bound, b.bound), ""};
}

#include "core_json.inc"

// ------------------------------------------------------------------ domains (tex Section 5, hard-coded)
static const double W_DEG = 0.1;  // the double 0.1 exceeds 1/10: boxes cover the domain
struct Root {
    const Model* M;
    std::vector<double> lo, hi;
};
struct Dom {
    std::string name;
    std::vector<Root> roots;
};
static std::map<std::string, Dom> DOMS;
static Root mkroot(const Model& M, double tlo, double thi, double plo, double phi) {
    Root r;
    r.M = &M;
    for (auto& nm : M.params) {
        if (nm == "th") {
            r.lo.push_back(tlo);
            r.hi.push_back(thi);
        } else if (nm == "p7") {
            r.lo.push_back(plo);
            r.hi.push_back(phi);
        } else {
            r.lo.push_back(-W_DEG);
            r.hi.push_back(W_DEG);
        }
    }
    return r;
}
// rectangles [t0,t1] x [p0,p1] tiled th-major by steps dt, dp (all dyadic: exact in double)
static void add_rects(Dom& D, const Model& M, double t0, double t1, double dt, double p0, double p1, double dp) {
    for (double t = t0; t < t1; t += dt) {
        double t2 = std::min(t + dt, t1);
        for (double p = p0; p < p1; p += dp) {
            double p2 = std::min(p + dp, p1);
            D.roots.push_back(mkroot(M, t, t2, p, p2));
        }
    }
}
static const double TA_A = 3123.0 / 64, TA_B = 1595.0 / 32, TC_B = 3235.0 / 64;  // dyadic: exact
static const double PA_A = 1121.0 / 32, PA_B = 2309.0 / 64, PB_B = 2379.0 / 64, PB_A = 1223.0 / 32;
static const double J7LO = 30.5, J7HI = 42.75;
static void init_doms() {
    {
        Dom D;
        D.name = "near_pocket";
        add_rects(D, FULL, 48.0, TA_A, 0.25, J7LO, J7HI, 0.25);
        DOMS[D.name] = D;
    }
    {
        Dom D;
        D.name = "near_lo";
        add_rects(D, FULL, TA_A, TC_B, 0.25, J7LO, PA_A, 0.25);
        DOMS[D.name] = D;
    }
    {
        Dom D;
        D.name = "near_hi";
        add_rects(D, FULL, TA_A, TC_B, 0.25, PB_A, J7HI, 0.25);
        DOMS[D.name] = D;
    }
    {
        Dom D;
        D.name = "near_chain";
        for (double t = TC_B; t < 52.0; t += 0.0625) D.roots.push_back(mkroot(CHAIN, t, std::min(t + 0.0625, 52.0), 0, 0));
        DOMS[D.name] = D;
    }
    {
        Dom D;
        D.name = "inner_left";
        add_rects(D, FULL, TA_A, TA_B, 0.125, PA_A, PB_A, 0.125);
        DOMS[D.name] = D;
    }
    {
        Dom D;
        D.name = "inner_lo";
        add_rects(D, FULL, TA_B, TC_B, 0.0625, PA_A, PA_B, 0.0625);
        DOMS[D.name] = D;
    }
    {
        Dom D;
        D.name = "inner_hi";
        add_rects(D, FULL, TA_B, TC_B, 0.0625, PB_B, PB_A, 0.0625);
        DOMS[D.name] = D;
    }
    {
        Dom D;
        D.name = "far_chain";
        for (int t = 52; t < 80; t++) D.roots.push_back(mkroot(CHAIN, t, t + 1, 0, 0));
        DOMS[D.name] = D;
    }
    {
        Dom D;
        D.name = "far_low";  // attempt 3: th-cells [t,t+1], t = 10..49, phi7 in [5, min(30.5, t - 4)]; slab [50, 3215/64] x [5, 30.5]
        for (int t = 10; t < 50; t++) {
            double top = std::min(30.5, (double)(t - 4));
            if (top <= 5.0) continue;
            add_rects(D, FULL, t, t + 1.0, 1.0, 5.0, top, 1.0);
        }
        add_rects(D, FULL, 50.0, 3215.0 / 64, 1.0, 5.0, 30.5, 1.0);
        DOMS[D.name] = D;
    }
    {
        Dom D;
        D.name = "far_pocket";  // th-cells [t, t+1], t = 35..47, phi7 in [30.5, min(42.75, t - 4)] (type: phi8 - phi7 >= 5)
        for (int t = 35; t < 48; t++) {
            double top = std::min(42.75, (double)(t - 4));
            if (top <= 30.5) continue;
            add_rects(D, FULL, t, t + 1.0, 1.0, 30.5, top, 1.0);
        }
        DOMS[D.name] = D;
    }
}

// ------------------------------------------------------------------ tree walk
struct Stats {
    long nodes = 0, leaves = 0, certs = 0, fails = 0, subcerts = 0, subdiv = 0;
    double min_margin = 1e300;
};
static bool walk(const Model& M, const J& tree, size_t& pos, std::vector<double> lo, std::vector<double> hi,
                 std::set<int> pending, double target, Stats& st, std::string& err, int depth) {
    if (depth > 80) {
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
        if (c.t != J::ARR || c.arr.size() != 4) {
            err = "bad certificate";
            return false;
        }
        int bi = (int)c.arr[0].num;
        if (!pending.count(bi)) {
            err = "branch not pending " + std::to_string(bi);
            return false;
        }
        std::vector<std::string> basis;
        for (auto& b : c.arr[1].arr) basis.push_back(b.str);
        NodeResult r;
        if (c.arr[3].t == J::NUL) {
            r = node_test_sub(M, bi, basis, lo, hi, target, 0, st.subdiv);
        } else {
            std::vector<int> sq;
            for (auto& x : c.arr[3].arr) sq.push_back((int)x.num);
            Model S;
            try {
                S = submodel(M, sq);
            } catch (std::exception& ex) {
                err = std::string("sub-model: ") + ex.what();
                return false;
            }
            r = node_test_sub(S, bi, basis, lo, hi, target, 0, st.subdiv);
            st.subcerts++;
        }
        st.certs++;
        if (!r.ok && getenv("CHECK_DEBUG")) {
            fprintf(stderr, "FAILNODE branch %d sq %s why %s\n  lo:", bi, c.arr[3].t == J::NUL ? "all" : "sub", r.why.c_str());
            for (size_t k = 0; k < lo.size(); k++) fprintf(stderr, " %.17g", lo[k]);
            fprintf(stderr, "\n  hi:");
            for (size_t k = 0; k < hi.size(); k++) fprintf(stderr, " %.17g", hi[k]);
            fprintf(stderr, "\n  basis:");
            for (auto& b : basis) fprintf(stderr, " %s", b.c_str());
            fprintf(stderr, "\n  squares:");
            if (c.arr[3].t != J::NUL)
                for (auto& x : c.arr[3].arr) fprintf(stderr, " %d", (int)x.num);
            fprintf(stderr, "\n");
        }
        if (!r.ok) {
            st.fails++;
            err = "node test failed: " + r.why + " bound " + std::to_string(r.bound);
            return false;
        }
        st.min_margin = std::min(st.min_margin, r.bound - target);
        pending.erase(bi);
    }
    int K = (int)M.params.size();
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
    if (!walk(M, tree, pos, lo, hi1, pending, target, st, err, depth + 1)) return false;
    if (!walk(M, tree, pos, lo2, hi, pending, target, st, err, depth + 1)) return false;
    return true;
}

static bool PARTIAL = false, FAILFAST = false;
static double TARGET_EXPECT_PRIMARY = 0;  // informational
static int check_file(const Dom& Dm, const char* fn, double target, Stats& st) {
    std::ifstream f(fn);
    if (!f) {
        fprintf(stderr, "cannot open %s\n", fn);
        return 2;
    }
    std::map<int, std::string> lines;
    std::string line;
    long nline = 0;
    while (std::getline(f, line)) {
        if (line.empty()) continue;
        nline++;
        JP jp(line);
        J d = jp.parse();
        if (d.at("domain").str != Dm.name) {
            fprintf(stderr, "wrong domain in line %ld\n", nline);
            return 3;
        }
        if (d.at("w").str != "1/10") {
            fprintf(stderr, "certificate window %s differs from the hard-coded 1/10\n", d.at("w").str.c_str());
            return 3;
        }
        if (d.at("status").str != "ok") {
            fprintf(stderr, "root %d status %s\n", (int)d.at("root").num, d.at("status").str.c_str());
            if (!PARTIAL) return 3;
            continue;
        }
        int ri = (int)d.at("root").num;
        if (lines.count(ri)) {
            fprintf(stderr, "duplicate root %d\n", ri);
            return 3;
        }
        lines[ri] = line;
    }
    long bad = 0;
    for (int ri = 0; ri < (int)Dm.roots.size(); ri++) {
        auto it = lines.find(ri);
        if (it == lines.end()) {
            if (PARTIAL) continue;
            fprintf(stderr, "%s: missing root %d\n", Dm.name.c_str(), ri);
            bad++;
            if (FAILFAST) return 1;
            continue;
        }
        JP jp(it->second);
        J d = jp.parse();
        const Root& R = Dm.roots[ri];
        if (d.at("model").str != R.M->name) {
            fprintf(stderr, "root %d: model mismatch\n", ri);
            bad++;
            continue;
        }
        const J& tree = d.at("tree");
        int nbr = 1 << (int)R.M->pp.size();
        std::set<int> pend;
        for (int b = 0; b < nbr; b++) pend.insert(b);
        size_t pos = 0;
        std::string err;
        bool ok = walk(*R.M, tree, pos, R.lo, R.hi, pend, target, st, err, 0);
        if (ok && pos != tree.arr.size()) {
            ok = false;
            err = "trailing tree entries";
        }
        if (!ok) {
            bad++;
            if (bad <= 20) fprintf(stderr, "%s: root %d REJECTED: %s\n", Dm.name.c_str(), ri, err.c_str());
            if (FAILFAST) return 1;
        }
    }
    if (!PARTIAL && lines.size() != Dm.roots.size()) {
        fprintf(stderr, "%s: %zu roots in file, expected %zu\n", Dm.name.c_str(), lines.size(), Dm.roots.size());
        bad++;
    }
    return bad ? 1 : 0;
}

#include "near_block.inc"
#include "wide_block.inc"

static const double U_HI_DEC = 4.675530093604551;  // > U = 4.67553009360455095163...
static const double MU_C = 5e-6;                    // primary target: U_HI + 1e-5

int main(int argc, char** argv) {
    if (fegetround() != FE_TONEAREST) {
        fprintf(stderr, "rounding mode not nearest\n");
        return 9;
    }
    init_models();
    init_doms();
    {
        I s30 = isin(divpos(PI(), 6.0));
        I c60 = icos(divpos(PI(), 3.0));
        if (!(s30.lo <= 0.5 && s30.hi >= 0.5 && c60.lo <= 0.5 && c60.hi >= 0.5 && s30.hi - s30.lo < 1e-14)) {
            fprintf(stderr, "trig self-test failed\n");
            return 9;
        }
        // U_HI = 4675530093604551/10^15 > U (exact isolating interval, tex Section 2); its double neighbour above is used
    }
    double target = up(up(U_HI_DEC) + MU_C);
    ULOC_C = up(up(U_HI_DEC) + up(1.0 / 1600.0));   // >= U_HI + 1/1600 (primary U_LOC)
    RADC = divpos(pt(0.03) * pt(180.0), 1.0).lo;   // placeholder, replaced below
    {
        I r = divpos(pt(0.03) * pt(180.0) * pt(1.0), 1.0);
        I pi = PI();
        // deg = 0.03 * 180 / pi, rounded down; 0.03 (double) < 3/100
        RADC = dn(dn(0.03 * 180.0) / pi.hi);
        if (!(RADC > 1.7188 && RADC < 1.71888)) {
            fprintf(stderr, "RADC self-test failed %.17g\n", RADC);
            return 9;
        }
        (void)r;
    }
    int a = 1;
    while (argc > a && argv[a][0] == '-' && argv[a][1] == '-') {
        std::string o = argv[a];
        if (o == "--target") {
            target = atof(argv[a + 1]);
            a += 2;
            fprintf(stderr, "NEGATIVE-CONTROL MODE: target overridden to %.12f\n", target);
        } else if (o == "--tolc") {
            TOLC = atof(argv[a + 1]);
            a += 2;
            fprintf(stderr, "NEGATIVE-CONTROL MODE: handover tolerance overridden to %.6f\n", TOLC);
        } else if (o == "--fail-fast") {
            FAILFAST = true;
            a++;
        } else if (o == "--partial") {
            PARTIAL = true;
            a++;
            fprintf(stderr, "PARTIAL MODE (testing only; never a proof of coverage)\n");
        } else if (o == "--single") {
            // --single <model> <branch> <sq-list|all> <lo_1> <hi_1> ... -- <basis...>
            std::string mn = argv[a + 1];
            const Model& M0 = (mn == "full") ? FULL : CHAIN;
            int br = atoi(argv[a + 2]);
            std::string sqs = argv[a + 3];
            Model M = M0;
            if (sqs != "all") {
                std::vector<int> sq;
                std::stringstream ss(sqs);
                std::string tok;
                while (std::getline(ss, tok, ',')) sq.push_back(atoi(tok.c_str()));
                M = submodel(M0, sq);
            }
            int K = (int)M.params.size();
            std::vector<double> lo(K), hi(K);
            int p = a + 4;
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
            while (p < argc) basis.push_back(argv[p++]);
            NodeResult r = node_test(M, br, basis, lo, hi, target);
            printf("single: ok=%d bound=%.12f target=%.12f why=%s\n", (int)r.ok, r.bound, target, r.why.c_str());
            return r.ok ? 0 : 1;
        } else {
            fprintf(stderr, "unknown option %s\n", o.c_str());
            return 2;
        }
    }
    if ((argc - a) % 2 != 0 || argc - a == 0) {
        fprintf(stderr, "usage: check_e1 [--target T] [--fail-fast] [--partial] <domain> <file> ...\n");
        return 2;
    }
    bool all = true, hard = false;
    long tn = 0, tl = 0, tc = 0;
    std::vector<std::string> done;
    for (int i = a; i < argc; i += 2) {
        std::string dn_ = argv[i];
        if (dn_ == "near") {
            Stats st;
            std::vector<Cell> cells;
            int r = check_near(argv[i + 1], target, st, PARTIAL, cells);
            {   // v3: the verified CHAIN cells alone must cover theta in [3215/64, 52] (the chain model has no phi7
                // coordinate, so these certificates hold for every phi7; used for the low-phi7 extension, tex Thm main)
                std::vector<std::pair<double, double>> iv;
                for (auto& c : cells)
                    if (c.model == "chain") iv.push_back({c.t0, c.t1});
                std::sort(iv.begin(), iv.end());
                double reach = 3215.0 / 64;
                for (auto& x : iv)
                    if (x.first <= reach) reach = std::max(reach, x.second);
                bool cov = reach >= 52.0;
                printf("near: chain cells alone cover theta in [3215/64, 52]: %s (%zu chain cells)\n", cov ? "yes" : "NO", iv.size());
                if (!cov && r == 0) r = PARTIAL ? 5 : 1;
            }
            std::map<double, int> byw;
            for (auto& c : cells) byw[c.w]++;
            printf("%-12s: cells %zu, nodes %ld leaves %ld node-certificates %ld (sub-model %ld; checker subdivisions %ld; H %ld with %ld coordinate tests) failed %ld min M-margin over target %.3e -> %s\n",
                   "near", cells.size(), st.nodes, st.leaves, st.certs, st.subcerts, st.subdiv, HCERTS, HCOORD, st.fails,
                   st.min_margin, r == 0 ? "VERIFIED (cells tile [48,52]x[30.5,42.75])" : "REJECTED");
            for (auto& kv : byw) printf("   window %.6g deg: %d cells\n", kv.first, kv.second);
            fflush(stdout);
            tn += st.nodes;
            tl += st.leaves;
            tc += st.certs;
            if (r != 0) {
                all = false;
                if (r != 5) hard = true;
                if (FAILFAST) break;
            } else
                done.push_back(dn_);
            continue;
        }
        if (dn_ == "near_up") {
            Stats st;
            std::vector<WCell> wc;
            int r = check_cellfile(argv[i + 1], "near_up", target, st, wc, up_geo);
            int rc = (r == 0) ? up_coverage(wc) : 1;
            std::map<double, int> byw;
            for (auto& c : wc) byw[c.w]++;
            printf("%-12s: cells %zu, nodes %ld leaves %ld node-certificates %ld (sub-model %ld; checker subdivisions %ld) failed %ld min M-margin over target %.3e -> %s\n",
                   "near_up", wc.size(), st.nodes, st.leaves, st.certs, st.subcerts, st.subdiv, st.fails, st.min_margin,
                   (r == 0 && rc == 0) ? "VERIFIED (cells cover the strip 42.75 <= phi7 <= theta-5, theta in [47.75,3215/64])" : "REJECTED");
            for (auto& kv : byw) printf("   window %.6g deg: %d cells\n", kv.first, kv.second);
            fflush(stdout);
            tn += st.nodes;
            tl += st.leaves;
            tc += st.certs;
            if (r != 0 || rc != 0) {
                all = false;
                hard = true;
                if (FAILFAST) break;
            } else
                done.push_back(dn_);
            continue;
        }
        if (dn_ == "wide") {
            Stats st;
            std::vector<WCell> wc;
            int r = check_wide(argv[i + 1], target, st, wc);
            std::map<double, int> byw;
            for (auto& c : wc) byw[c.w]++;
            printf("%-12s: cells %zu, nodes %ld leaves %ld node-certificates %ld (sub-model %ld; checker subdivisions %ld) failed %ld min M-margin over target %.3e -> %s\n",
                   "wide", wc.size(), st.nodes, st.leaves, st.certs, st.subcerts, st.subdiv, st.fails, st.min_margin,
                   r == 0 ? "VERIFIED (all cells)" : "REJECTED");
            for (auto& kv : byw) printf("   window %.6g deg: %d cells\n", kv.first, kv.second);
            if (r == 0) wide_profile(wc);
            fflush(stdout);
            tn += st.nodes;
            tl += st.leaves;
            tc += st.certs;
            if (r != 0) {
                all = false;
                hard = true;
                if (FAILFAST) break;
            } else
                done.push_back(dn_);
            continue;
        }
        if (!DOMS.count(dn_)) {
            fprintf(stderr, "unknown domain %s\n", dn_.c_str());
            return 2;
        }
        Stats st;
        int r = check_file(DOMS[dn_], argv[i + 1], target, st);
        printf("%-12s: roots %zu, nodes %ld leaves %ld node-certificates %ld (sub-model %ld; checker subdivisions %ld) failed %ld min margin over target %.3e -> %s\n",
               dn_.c_str(), DOMS[dn_].roots.size(), st.nodes, st.leaves, st.certs, st.subcerts, st.subdiv, st.fails, st.min_margin,
               r == 0 ? (PARTIAL ? "present roots verified" : "VERIFIED") : "REJECTED");
        fflush(stdout);
        tn += st.nodes;
        tl += st.leaves;
        tc += st.certs;
        if (r != 0) {
            all = false;
            hard = true;  // old domains: check_file returns nonzero only for rejected/missing certificates
            if (FAILFAST) break;
        } else
            done.push_back(dn_);
    }
    printf("total: nodes %ld leaves %ld node-certificates %ld; target %.17g (U_HI + MU_C rounded up); window 1/10 deg\n", tn,
           tl, tc, target);
    if (all && !PARTIAL) {
        printf("ALL VERIFIED:");
        for (auto& s : done) printf(" %s", s.c_str());
        printf("\n");
    } else
        printf(PARTIAL ? "PARTIAL CHECK ONLY\n" : "NOT VERIFIED\n");
    if (hard) return 1;
    return (all && !PARTIAL) ? 0 : 5;
}
