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

