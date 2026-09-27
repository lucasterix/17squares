// ------------------------------------------------------------------ VERSION 2: near-field cells, handover certificates
#include "e1core.inc"
static double TOLC = 0.0295;  // checked handover tolerance: |xi - xi^E1| <= 0.0295 < 3/100 (SEMI-E1 radius)
static double RADC = 0.0;           // 0.03 rad in degrees, rounded down (set in main)
static long HCERTS = 0, HCOORD = 0;

static bool parse_rat(const std::string& s, long long& a, long long& b) {
    size_t k = s.find('/');
    try {
        if (k == std::string::npos) {
            a = std::stoll(s);
            b = 1;
        } else {
            a = std::stoll(s.substr(0, k));
            b = std::stoll(s.substr(k + 1));
        }
    } catch (...) {
        return false;
    }
    return b > 0;
}
// exact dyadic rational -> double (throws if not exactly representable)
static double dyadic(const std::string& s) {
    long long a, b;
    if (!parse_rat(s, a, b)) throw std::runtime_error("bad rational " + s);
    if ((b & (b - 1)) != 0 || b > (1LL << 30) || std::llabs(a) > (1LL << 50)) throw std::runtime_error("not dyadic " + s);
    return (double)a / (double)b;  // exact
}
static double rat_up(const std::string& s) {
    long long a, b;
    if (!parse_rat(s, a, b)) throw std::runtime_error("bad rational " + s);
    return up((double)a / (double)b);  // >= a/b (one ulp above the rounded quotient)
}

static bool semi_region(const std::vector<double>& lo, const std::vector<double>& hi, int ith, int ip7, double w) {
    // block angles of the core (0, 3, 5, 8) lie within |th - th0| + 2w of th0; phi7 within |p7 - p70|; frame <= w
    double a = up(up(hi[ith] - TH0_DEG_LO) + up(2.0 * w));
    double b = up(up(TH0_DEG_HI - lo[ith]) + up(2.0 * w));
    double c = up(hi[ip7] - P70_DEG_LO);
    double d = up(P70_DEG_HI - lo[ip7]);
    return a <= RADC && b <= RADC && c <= RADC && d <= RADC && w <= RADC;
}

static bool walk2(const Model& M, const J& tree, size_t& pos, std::vector<double> lo, std::vector<double> hi,
                  std::set<int> pending, double target, double wcell, Stats& st, std::string& err, int depth) {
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
        if (c.t != J::ARR || c.arr.size() != 5) {
            err = "bad certificate";
            return false;
        }
        int bi = (int)c.arr[0].num;
        if (!pending.count(bi)) {
            err = "branch not pending " + std::to_string(bi);
            return false;
        }
        std::string kind = c.arr[1].str;
        if (kind == "M") {
            std::vector<std::string> basis;
            for (auto& b : c.arr[2].arr) basis.push_back(b.str);
            Model S = M;
            if (c.arr[3].t != J::NUL) {
                std::vector<int> sq;
                for (auto& x : c.arr[3].arr) sq.push_back((int)x.num);
                try {
                    S = submodel(M, sq);
                } catch (std::exception& ex) {
                    err = std::string("sub-model: ") + ex.what();
                    return false;
                }
                st.subcerts++;
            }
            NodeResult r = node_test_sub(S, bi, basis, lo, hi, target, 0, st.subdiv);
            st.certs++;
            if (!r.ok) {
                st.fails++;
                err = "M node test failed: " + r.why + " bound " + std::to_string(r.bound);
                return false;
            }
            st.min_margin = std::min(st.min_margin, r.bound - target);
        } else if (kind == "H") {
            int ith = -1, ip7 = -1;
            for (size_t k = 0; k < M.params.size(); k++) {
                if (M.params[k] == "th") ith = (int)k;
                if (M.params[k] == "p7") ip7 = (int)k;
            }
            if (ith < 0 || ip7 < 0 || M.name != "full") {
                err = "H certificate needs the full model";
                return false;
            }
            if (!semi_region(lo, hi, ith, ip7, wcell)) {
                err = "H certificate outside the SEMI-E1 angular region";
                return false;
            }
            std::set<std::pair<std::string, int>> need;
            for (auto& ce : E1CORE) {
                need.insert({ce.name, 1});
                need.insert({ce.name, -1});
            }
            if (c.arr[2].t != J::ARR || c.arr[2].arr.size() != need.size()) {
                err = "H payload size";
                return false;
            }
            for (auto& h : c.arr[2].arr) {
                if (h.t != J::ARR || h.arr.size() != 4) {
                    err = "bad H entry";
                    return false;
                }
                std::string nm = h.arr[0].str;
                int sg = (int)h.arr[1].num;
                if (!need.count({nm, sg})) {
                    err = "H coordinate duplicate/unknown " + nm;
                    return false;
                }
                need.erase({nm, sg});
                const E1C* ce = nullptr;
                for (auto& x : E1CORE)
                    if (nm == x.name) ce = &x;
                std::vector<int> sq;
                for (auto& x : h.arr[3].arr) sq.push_back((int)x.num);
                Model S;
                int ov;
                try {
                    S = submodel(M, sq);
                    size_t p = 1;
                    int q = parse_int(nm, p);
                    ov = varx(S, q) + (nm[0] == 'y' ? 1 : 0);
                } catch (std::exception& ex) {
                    err = std::string("H sub-model: ") + ex.what();
                    return false;
                }
                std::vector<std::string> basis;
                for (auto& b : h.arr[2].arr) basis.push_back(b.str);
                // sg=+1: xi >= xi^E1 - TOLC ; sg=-1: -xi >= -(xi^E1 + TOLC)
                double tg = sg == 1 ? up(up(ce->v + ce->r) - TOLC) : up(-dn(dn(ce->v - ce->r) + TOLC));
                NodeResult r = node_test_sub(S, bi, basis, lo, hi, tg, 0, st.subdiv, ov, sg);
                HCOORD++;
                if (!r.ok) {
                    st.fails++;
                    err = "H coordinate test failed: " + nm + " " + r.why;
                    return false;
                }
            }
            HCERTS++;
            st.certs++;
        } else {
            err = "unknown certificate kind";
            return false;
        }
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
    if (!walk2(M, tree, pos, lo, hi1, pending, target, wcell, st, err, depth + 1)) return false;
    if (!walk2(M, tree, pos, lo2, hi, pending, target, wcell, st, err, depth + 1)) return false;
    return true;
}

// near field: cells read from the certificate file; the region [48,52] x [30.5,42.75] must be tiled
static const double NR_T0 = 48.0, NR_T1 = 52.0, NR_P0 = 30.5, NR_P1 = 42.75;
struct Cell {
    double t0, t1, p0, p1, w;
    std::string model;
};
static int check_near(const char* fn, double target, Stats& st, bool partial, std::vector<Cell>& cells) {
    std::ifstream f(fn);
    if (!f) {
        fprintf(stderr, "cannot open %s\n", fn);
        return 2;
    }
    std::string line;
    std::set<int> seen;
    long bad = 0;
    while (std::getline(f, line)) {
        if (line.empty()) continue;
        J d;
        try {
            JP jp(line);
            d = jp.parse();
            (void)d.at("domain");
            (void)d.at("cell");
            (void)d.at("status");
        } catch (std::exception& ex) {
            fprintf(stderr, "near: unparsable certificate line (%s)\n", ex.what());
            return 3;
        }
        if (d.at("domain").str != "near") {
            fprintf(stderr, "wrong domain\n");
            return 3;
        }
        int ci = (int)d.at("cell").num;
        if (seen.count(ci)) {
            fprintf(stderr, "duplicate cell %d\n", ci);
            return 3;
        }
        seen.insert(ci);
        if (d.at("status").str != "ok") {
            fprintf(stderr, "cell %d status %s\n", ci, d.at("status").str.c_str());
            bad++;
            continue;
        }
        Cell c;
        try {
            c.t0 = dyadic(d.at("th").arr[0].str);
            c.t1 = dyadic(d.at("th").arr[1].str);
            c.p0 = dyadic(d.at("p7").arr[0].str);
            c.p1 = dyadic(d.at("p7").arr[1].str);
            c.w = rat_up(d.at("w").str);
        } catch (std::exception& ex) {
            fprintf(stderr, "cell %d: %s\n", ci, ex.what());
            return 3;
        }
        c.model = d.at("model").str;
        if (!(c.t0 < c.t1 && c.p0 < c.p1 && c.t0 >= NR_T0 && c.t1 <= NR_T1 && c.p0 >= NR_P0 && c.p1 <= NR_P1 && c.w > 0 &&
              c.w <= 0.1000000001)) {
            fprintf(stderr, "cell %d: bad geometry/window\n", ci);
            return 3;
        }
        const Model* M = c.model == "full" ? &FULL : (c.model == "chain" ? &CHAIN : nullptr);
        if (!M) {
            fprintf(stderr, "cell %d: model\n", ci);
            return 3;
        }
        if (c.model == "chain" && !(c.p0 == NR_P0 && c.p1 == NR_P1)) {
            fprintf(stderr, "cell %d: chain cell must span J7\n", ci);
            return 3;
        }
        std::vector<double> lo, hi;
        for (auto& nm : M->params) {
            if (nm == "th") {
                lo.push_back(c.t0);
                hi.push_back(c.t1);
            } else if (nm == "p7") {
                lo.push_back(c.p0);
                hi.push_back(c.p1);
            } else {
                lo.push_back(-c.w);
                hi.push_back(c.w);
            }
        }
        const J& tree = d.at("tree");
        int nbr = 1 << (int)M->pp.size();
        std::set<int> pend;
        for (int b = 0; b < nbr; b++) pend.insert(b);
        size_t pos = 0;
        std::string err;
        bool ok = walk2(*M, tree, pos, lo, hi, pend, target, c.w, st, err, 0);
        if (ok && pos != tree.arr.size()) {
            ok = false;
            err = "trailing tree entries";
        }
        if (!ok) {
            bad++;
            if (bad <= 20) fprintf(stderr, "near: cell %d REJECTED: %s\n", ci, err.c_str());
            if (FAILFAST) return 1;
            continue;
        }
        cells.push_back(c);
    }
    // tiling of the near region by the verified cells (closed rectangles)
    std::vector<double> tb = {NR_T0, NR_T1}, pb = {NR_P0, NR_P1};
    for (auto& c : cells) {
        tb.push_back(c.t0);
        tb.push_back(c.t1);
        pb.push_back(c.p0);
        pb.push_back(c.p1);
    }
    std::sort(tb.begin(), tb.end());
    tb.erase(std::unique(tb.begin(), tb.end()), tb.end());
    std::sort(pb.begin(), pb.end());
    pb.erase(std::unique(pb.begin(), pb.end()), pb.end());
    long holes = 0;
    for (size_t i = 0; i + 1 < tb.size(); i++)
        for (size_t j = 0; j + 1 < pb.size(); j++) {
            double tm = 0.5 * (tb[i] + tb[i + 1]), pm = 0.5 * (pb[j] + pb[j + 1]);
            bool cov = false;
            for (auto& c : cells)
                if (c.t0 <= tb[i] && tb[i + 1] <= c.t1 && c.p0 <= pb[j] && pb[j + 1] <= c.p1) {
                    cov = true;
                    break;
                }
            if (!cov) {
                holes++;
                if (holes <= 10 && !partial)
                    fprintf(stderr, "near: uncovered [%.6f,%.6f] x [%.6f,%.6f]\n", tb[i], tb[i + 1], pb[j], pb[j + 1]);
                (void)tm;
                (void)pm;
            }
        }
    printf("near: %zu verified cells, %ld rejected, elementary holes %ld\n", cells.size(), bad, holes);
    if (bad) return 1;
    if (holes) return partial ? 5 : 1;
    return 0;
}
