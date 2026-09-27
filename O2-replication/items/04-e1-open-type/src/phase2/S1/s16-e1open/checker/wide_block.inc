// ------------------------------------------------------------------ VERSION 3 (27 Sep 2026): far-field WIDE cells
// Domain 'wide': cells [t0,t1] x [p0,p1] with their own window w (0 < w <= WIDE_WMAX degrees), read from the
// certificate file.  Full cells must lie in [35,48] x J7 or in the low region [10,3215/64] x [5,30.5] (added later in
// attempt 3), chain cells in [3215/64,80] and span J7 (3215/64 = 50.234375
// is where the near field's chain zone starts; chain cells there overlap near cells).  No tiling is required:
// a verified wide cell only RAISES the window function W* on its rectangle (W* = max of the windows of the verified
// cells containing the point; default 1/10 from the far_chain / far_pocket certificates).  Every line must have
// status ok; handover certificates are not admitted (they would fail semi_region anyway).
static const double WIDE_WMAX = 3.0000000001;
struct WCell {
    double t0, t1, p0, p1, w;
    std::string model;
    int id;
};
static bool wide_geo(const WCell& c) {
    bool geo = c.t0 < c.t1 && c.p0 < c.p1 && c.w > 0 && c.w <= WIDE_WMAX;
    if (c.model == "full")  // pocket band [35,48] x J7, or the low region [10,3215/64] x [5,30.5] (attempt 3)
        return geo && ((c.t0 >= 35.0 && c.t1 <= 48.0 && c.p0 >= NR_P0 && c.p1 <= NR_P1) ||
                       (c.t0 >= 10.0 && c.t1 <= 3215.0 / 64 && c.p0 >= 5.0 && c.p1 <= 30.5));
    if (c.model == "chain")
        return geo && c.t0 >= 50.234375 && c.t1 <= 80.0 && c.p0 == NR_P0 && c.p1 == NR_P1;
    return false;
}
// near_up (attempt 3): full cells in [47.75, 3215/64] x [42.75, 45.234375], windows <= 1/10 (upper pocket strip
// phi7 in [42.75, theta - 5]); coverage of the strip is checked by up_coverage()
static const double UP_T0 = 47.75, UP_T1 = 3215.0 / 64, UP_P0 = 42.75, UP_P1 = 3215.0 / 64 - 5.0;
static bool up_geo(const WCell& c) {
    return c.model == "full" && c.t0 < c.t1 && c.p0 < c.p1 && c.w > 0 && c.w <= 0.1000000001 && c.t0 >= UP_T0 &&
           c.t1 <= UP_T1 && c.p0 >= UP_P0 && c.p1 <= UP_P1;
}
static int check_cellfile(const char* fn, const std::string& dom, double target, Stats& st, std::vector<WCell>& cells,
                          bool (*geo_ok)(const WCell&)) {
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
            fprintf(stderr, "wide: unparsable certificate line (%s)\n", ex.what());
            return 3;
        }
        if (d.at("domain").str != dom) {
            fprintf(stderr, "%s: wrong domain\n", dom.c_str());
            return 3;
        }
        int ci = (int)d.at("cell").num;
        if (seen.count(ci)) {
            fprintf(stderr, "wide: duplicate cell %d\n", ci);
            return 3;
        }
        seen.insert(ci);
        if (d.at("status").str != "ok") {
            fprintf(stderr, "wide: cell %d status %s\n", ci, d.at("status").str.c_str());
            bad++;
            continue;
        }
        WCell c;
        c.id = ci;
        try {
            c.t0 = dyadic(d.at("th").arr[0].str);
            c.t1 = dyadic(d.at("th").arr[1].str);
            c.p0 = dyadic(d.at("p7").arr[0].str);
            c.p1 = dyadic(d.at("p7").arr[1].str);
            c.w = rat_up(d.at("w").str);
        } catch (std::exception& ex) {
            fprintf(stderr, "wide: cell %d: %s\n", ci, ex.what());
            return 3;
        }
        c.model = d.at("model").str;
        if (!geo_ok(c)) {
            fprintf(stderr, "wide: cell %d: bad model/geometry/window\n", ci);
            return 3;
        }
        const Model* M = c.model == "full" ? &FULL : &CHAIN;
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
        bool ok;
        try {
            ok = walk2(*M, tree, pos, lo, hi, pend, target, c.w, st, err, 0);
        } catch (std::exception& ex) {
            ok = false;
            err = std::string("exception: ") + ex.what();
        }
        if (ok && pos != tree.arr.size()) {
            ok = false;
            err = "trailing tree entries";
        }
        if (!ok) {
            bad++;
            if (bad <= 500) fprintf(stderr, "%s: cell %d REJECTED: %s\n", dom.c_str(), ci, err.c_str());
            if (FAILFAST) return 1;
            continue;
        }
        cells.push_back(c);
    }
    printf("%s: %zu verified cells, %ld rejected\n", dom.c_str(), cells.size(), bad);
    return bad ? 1 : 0;
}
static int check_wide(const char* fn, double target, Stats& st, std::vector<WCell>& cells) {
    return check_cellfile(fn, "wide", target, st, cells, wide_geo);
}
// coverage of the upper strip U = {(th, p7): th in [47.75, 3215/64], 42.75 <= p7 <= th - 5} by the verified near_up
// cells: every elementary rectangle [t_i, t_i+1] x [p_j, p_j+1] of the grid of all cell edges and region edges with
// p_j < t_{i+1} - 5 (i.e. meeting the interior of U) must lie in one verified cell.
static int up_coverage(const std::vector<WCell>& cells) {
    std::vector<double> tb = {UP_T0, UP_T1}, pb = {UP_P0, UP_P1};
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
    long holes = 0, need = 0;
    for (size_t i = 0; i + 1 < tb.size(); i++)
        for (size_t j = 0; j + 1 < pb.size(); j++) {
            if (tb[i] < UP_T0 || tb[i + 1] > UP_T1 || pb[j] < UP_P0 || pb[j + 1] > UP_P1) continue;
            // rectangles meeting the interior of the strip (p_j < t_{i+1} - 5; exact, all values dyadic); the strip is the
            // closure of its interior and the rectangles are closed, so covering these covers the strip
            if (!(pb[j] < tb[i + 1] - 5.0)) continue;
            need++;
            bool cov = false;
            for (auto& c : cells)
                if (c.t0 <= tb[i] && tb[i + 1] <= c.t1 && c.p0 <= pb[j] && pb[j + 1] <= c.p1) {
                    cov = true;
                    break;
                }
            if (!cov) {
                holes++;
                if (holes <= 10) fprintf(stderr, "near_up: uncovered [%.6f,%.6f] x [%.6f,%.6f]\n", tb[i], tb[i + 1], pb[j], pb[j + 1]);
            }
        }
    printf("near_up: %ld elementary rectangles meet the strip, %ld uncovered\n", need, holes);
    return holes ? 1 : 0;
}

// guaranteed window per theta-slab: min over the elementary rectangles of the slab (pocket slabs: the far_pocket root
// rectangles [t,t+1] x [30.5, min(42.75, t-4)]; chain slabs: slab x J7) of max(floor, windows of verified wide cells
// covering the rectangle); floor = 1/10 on the far field (far_chain / far_pocket certificates), 0 in the near field.
static void profile_part(const std::vector<WCell>& cells, double ta, double tbv, double pbot, double ptop, bool chain,
                         double floor_w, const char* label) {
    std::vector<double> tb = {ta, tbv}, pb = {pbot, ptop};
    for (auto& c : cells) {
        if (c.t1 <= ta || c.t0 >= tbv) continue;
        if (c.t0 > ta && c.t0 < tbv) tb.push_back(c.t0);
        if (c.t1 > ta && c.t1 < tbv) tb.push_back(c.t1);
        if ((c.model == "chain") != chain) continue;
        if (c.p0 > pbot && c.p0 < ptop) pb.push_back(c.p0);
        if (c.p1 > pbot && c.p1 < ptop) pb.push_back(c.p1);
    }
    std::sort(tb.begin(), tb.end());
    tb.erase(std::unique(tb.begin(), tb.end()), tb.end());
    std::sort(pb.begin(), pb.end());
    pb.erase(std::unique(pb.begin(), pb.end()), pb.end());
    double wmin = 1e9, wmaxv = 0;
    for (size_t i = 0; i + 1 < tb.size(); i++)
        for (size_t j = 0; j + 1 < pb.size(); j++) {
            double w = floor_w;
            for (auto& c : cells) {
                if ((c.model == "chain") != chain) continue;
                if (c.t0 <= tb[i] && tb[i + 1] <= c.t1 && c.p0 <= pb[j] && pb[j + 1] <= c.p1) w = std::max(w, c.w);
            }
            wmin = std::min(wmin, w);
            wmaxv = std::max(wmaxv, w);
        }
    printf("   profile theta [%.6g,%.6g] %s phi7 [%.6g,%.6g]: wide window >= %.6g deg on the whole part (max %.6g; floor %.6g)\n",
           ta, tbv, label, chain ? 5.0 : pbot, chain ? 75.0 : ptop, wmin, wmaxv, floor_w);
}
// guaranteed window per theta-slab and phi7-part: min over the elementary rectangles of the part of
// max(floor, windows of verified wide cells covering the rectangle).  Pocket slabs [t,t+1] (t = 10..49, and
// [50,3215/64]): part 'low' phi7 in [5, min(30.5, t-4)] (far_low roots, floor 1/10) and, for t = 35..47, part 'band'
// phi7 in [30.5, min(42.75, t-4)] (far_pocket roots, floor 1/10).  Chain slabs (theta >= 3215/64; any phi7): floor 0
// inside [3215/64, 52] (near chain cells, own table) and 1/10 beyond (far_chain).
static void wide_profile(const std::vector<WCell>& cells) {
    for (int t = 10; t < 50; t++) {
        double lt = std::min(30.5, (double)(t - 4));
        if (lt > 5.0) profile_part(cells, t, t + 1.0, 5.0, lt, false, 0.1, "pocket-low ");
        if (t >= 35 && t < 48) profile_part(cells, t, t + 1.0, 30.5, std::min(42.75, (double)(t - 4)), false, 0.1, "pocket-band");
    }
    profile_part(cells, 50.0, 50.234375, 5.0, 30.5, false, 0.1, "pocket-low ");
    double near_chain[5] = {50.234375, 50.5, 51.0, 51.5, 52.0};
    for (int k = 0; k < 4; k++) profile_part(cells, near_chain[k], near_chain[k + 1], NR_P0, NR_P1, true, 0.0, "chain      ");
    for (int t = 52; t < 80; t++) profile_part(cells, t, t + 1.0, NR_P0, NR_P1, true, 0.1, "chain      ");
}
