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
    if (!(beta < 0.9)) return false;  // Neumann bound valid for beta < 1 (S4.2 used 0.5)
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

