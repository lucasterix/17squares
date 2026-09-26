"""rv-strut4: POINT-SAMPLING FALSIFIER for the STRUT-4 leaf claims (independent specification, float64).

Written from tex/strut4_lemma.tex only (not from check1/check2). For every leaf of a certificate, sample points
(random corners and uniform interior points) and test the leaf's claim at those points with the VERTEX form of SAT:
  code 1     : uB.(aQ - a8^E1) < umin at every sample                     (T0)
  code 2     : h >= 3/2 at every sample                                    (T1)
  code 10+j  : Q overlaps obstacle j for every sample and every sampled obstacle pose (T2); obstacles 5,0,12,3,11
               are sampled at corners / interior of their E1 delta-boxes
  code 3     : (i) |phi| < pi/4; (ii) lines of (Q,16) other than edge 3 of Q non-separating; (iii) lines of (Q,8)
               other than edge 3 of 8 and edge 1 of Q non-separating; (iv) if some sample has edge 3 of 8
               separating Q then slack = 1/2-|beta|-tan(|phi|/2) >= 0 at all samples; (v) if some sample has edge 1
               of Q separating 8 then |f| <= 1/2 and h >= 1/2 at all samples; and DIRECT: h >= 3/2 at every sample
               where Q is interior-disjoint from 8 and from 16.
Global (code-independent): at every sample z that is FEASIBLE ((H3) holds, Q disjoint from 8 and 16, and for some
sampled obstacle configuration disjoint from all five obstacles) we need h(z) >= 3/2.
A violation by more than TOL = 1e-9 is a finding against the certificate (the arb checkers claim strict inequalities).
Output: JSON summary with integer counts and extreme values.   Usage: leafsample.py cert.npz S K seed
"""
import sys, json, time, math
import numpy as np
E1PATH = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json"
_d = json.load(open(E1PATH))
E1 = {}
for s in _d["squares"]:
    x, y, c, sn = s["float"]
    E1[s["i"]] = np.array([x, y, math.atan2(sn, c)])
THB = E1[8][2]
UB = np.array([math.cos(THB), math.sin(THB)])
OBS = [8, 16, 5, 0, 12, 3, 11]
KMAX = 40
TOL = 1e-9
EPS = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)], float)


def verts_normals(P):
    """P: (N,3) poses -> vertices (N,4,2), normals (N,4,2) per the tex conventions."""
    c, s = np.cos(P[:, 2]), np.sin(P[:, 2])
    u = np.stack([c, s], -1); v = np.stack([-s, c], -1)
    V = P[:, None, :2] + (EPS[None, :, 0, None] * u[:, None, :] + EPS[None, :, 1, None] * v[:, None, :]) / 2
    N = np.stack([u, v, -u, -v], 1)
    return V, N


def G_lines(PA, PB):
    """(N,8): for m<4 the line (A,m) against B's vertices, for 4+m the line (B,m) against A's vertices.
    value = min_vertex n.(p-a) - 1/2 ; >= 0 iff that line separates."""
    VA, NA = verts_normals(PA); VB, NB = verts_normals(PB)
    dA = VB[:, None, :, :] - PA[:, None, None, :2]          # (N,1,4,2) vertices of B relative to a_A
    gA = np.einsum('nmk,nmvk->nmv', NA, np.broadcast_to(dA, (len(PA), 4, 4, 2))).min(-1) - 0.5
    dB = VA[:, None, :, :] - PB[:, None, None, :2]
    gB = np.einsum('nmk,nmvk->nmv', NB, np.broadcast_to(dB, (len(PB), 4, 4, 2))).min(-1) - 0.5
    return np.concatenate([gA, gB], 1)


def strut_quantities(P8, P16, PQ):
    V16, _ = verts_normals(P16)
    P161 = V16[:, 1, :]
    n8 = np.stack([np.sin(P8[:, 2]), -np.cos(P8[:, 2])], -1)
    u8 = np.stack([np.cos(P8[:, 2]), np.sin(P8[:, 2])], -1)
    d = P161 - P8[:, :2]
    h = (n8 * d).sum(-1); f = (u8 * d).sum(-1)
    uQ = np.stack([np.cos(PQ[:, 2]), np.sin(PQ[:, 2])], -1)
    beta = (uQ * (P161 - PQ[:, :2])).sum(-1)
    phi = PQ[:, 2] - P8[:, 2]
    return h, f, beta, phi


def main():
    path, S, K, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    t0 = time.process_time()
    Z = np.load(path)
    delta, umin, thlo, thhi = float(Z["delta"]), float(Z["umin"]), float(Z["thlo"]), float(Z["thhi"])
    A = Z["a"].astype(np.int64); B = Z["b"].astype(np.int64); C = Z["code"].astype(np.int64)
    rlo = np.array([-delta] * 6 + [2.5, 1.35, thlo]); rhi = np.array([delta] * 6 + [3.9, 2.85, thhi])
    span = rhi - rlo
    rng = np.random.default_rng(seed)
    n = len(C)
    out = {"cert": path, "leaves": n, "delta": delta, "umin": umin, "theta": [thlo, thhi], "S": S, "K": K,
           "codes": {int(k): int(v) for k, v in zip(*np.unique(C, return_counts=True))}}
    viol = {"T0": 0, "T1": 0, "T2": 0, "T3_i": 0, "T3_ii": 0, "T3_iii": 0, "T3_iv": 0, "T3_v": 0, "T3_direct": 0, "GLOBAL": 0}
    ext = {"T0_max_u_minus_umin": -np.inf, "T1_min_h": np.inf, "T2_max_G": -np.inf, "T3_max_phi": 0.0,
           "T3_max_G_nondesignated": -np.inf, "T3_min_slack_caseA": np.inf, "T3_max_absf_caseB": -np.inf,
           "T3_min_h_caseB": np.inf, "T3_min_h_direct": np.inf, "GLOBAL_min_h_feasible": np.inf,
           "GLOBAL_feasible_samples": 0, "GLOBAL_feasible_leaves_by_code": {}}
    caseA_leaves = 0; caseB_leaves = 0; direct_samples = 0
    CH = 100000
    for st in range(0, n, CH):
        a = A[st:st + CH]; b = B[st:st + CH]; c = C[st:st + CH]; m = len(c)
        lo = rlo + a * (span / (1 << KMAX)); hi = rlo + b * (span / (1 << KMAX))
        # samples: (m, S, 9); half corners, half uniform
        corner = rng.integers(0, 2, (m, S, 9)).astype(float)
        unif = rng.random((m, S, 9))
        mix = rng.random((m, S, 1)) < 0.5
        t = np.where(mix, corner, unif)
        pts = lo[:, None, :] + t * (hi - lo)[:, None, :]
        z = pts.reshape(-1, 9)
        leaf_of = np.repeat(np.arange(m), S)
        P8 = E1[8][None, :] + z[:, 0:3]; P16 = E1[16][None, :] + z[:, 3:6]; PQ = z[:, 6:9]
        u = UB[0] * (PQ[:, 0] - E1[8][0]) + UB[1] * (PQ[:, 1] - E1[8][1])
        h, f, beta, phi = strut_quantities(P8, P16, PQ)
        G8 = G_lines(PQ, P8)      # lines 0-3: Q's edges vs 8 ; 4-7: 8's edges vs Q
        G16 = G_lines(PQ, P16)
        disj8 = G8.max(1) >= 0; disj16 = G16.max(1) >= 0
        # obstacle samples: K configurations per point
        obs_disj_all = np.zeros(len(z), bool)          # exists sampled obstacle config with all five disjoint
        obs_maxG = {j: np.full(len(z), -np.inf) for j in range(2, 7)}   # max over configs of maxG (Q vs obstacle j)
        for kk in range(K):
            alld = np.ones(len(z), bool)
            for j in range(2, 7):
                s = OBS[j]
                cc = rng.integers(0, 2, (len(z), 3)).astype(float); uu = rng.random((len(z), 3))
                tt = np.where(rng.random((len(z), 1)) < 0.5, cc, uu)
                PO = E1[s][None, :] + (2 * tt - 1) * delta
                if kk == 0:
                    PO[:] = E1[s][None, :]  # first configuration: exact E1 poses
                G = G_lines(PQ, PO).max(1)
                obs_maxG[j] = np.maximum(obs_maxG[j], G)
                alld &= G >= 0
            obs_disj_all |= alld
        H3 = (u >= umin) & (PQ[:, 0] >= 2.5) & (PQ[:, 0] <= 3.9) & (PQ[:, 1] >= 1.35) & (PQ[:, 1] <= 2.85)
        feas = H3 & disj8 & disj16 & obs_disj_all
        if feas.any():
            ext["GLOBAL_feasible_samples"] += int(feas.sum())
            ext["GLOBAL_min_h_feasible"] = min(ext["GLOBAL_min_h_feasible"], float(h[feas].min()))
            viol["GLOBAL"] += int((h[feas] < 1.5 - TOL).sum())
            for cd, cnt in zip(*np.unique(c[leaf_of[feas]], return_counts=True)):
                k = str(int(cd)); ext["GLOBAL_feasible_leaves_by_code"][k] = ext["GLOBAL_feasible_leaves_by_code"].get(k, 0) + int(cnt)
        # per-code claims
        cz = c[leaf_of]
        s0 = cz == 1
        if s0.any():
            vals = u[s0] - umin
            ext["T0_max_u_minus_umin"] = max(ext["T0_max_u_minus_umin"], float(vals.max()))
            viol["T0"] += int((vals >= -TOL).sum())
        s1 = cz == 2
        if s1.any():
            ext["T1_min_h"] = min(ext["T1_min_h"], float(h[s1].min()))
            viol["T1"] += int((h[s1] < 1.5 + TOL).sum())
        for j in range(7):
            sj = cz == 10 + j
            if not sj.any():
                continue
            if j == 0:
                G = G8[sj].max(1)
            elif j == 1:
                G = G16[sj].max(1)
            else:
                G = obs_maxG[j][sj]
            ext["T2_max_G"] = max(ext["T2_max_G"], float(G.max()))
            viol["T2"] += int((G >= -TOL).sum())
        s3 = cz == 3
        if s3.any():
            idx = np.where(s3)[0]
            pa = np.abs(phi[idx])
            ext["T3_max_phi"] = max(ext["T3_max_phi"], float(pa.max()))
            viol["T3_i"] += int((pa >= math.pi / 4 - TOL).sum())
            # (ii): (Q,16): Q edges 0,1,2 (cols 0,1,2) and all 16 edges (cols 4..7) must be < 0
            g16 = G16[idx][:, [0, 1, 2, 4, 5, 6, 7]]
            # (iii): (Q,8): 8 edges 0,1,2 (cols 4,5,6) and Q edges 0,2,3 (cols 0,2,3)
            g8 = G8[idx][:, [4, 5, 6, 0, 2, 3]]
            mx = max(float(g16.max()), float(g8.max()))
            ext["T3_max_G_nondesignated"] = max(ext["T3_max_G_nondesignated"], mx)
            viol["T3_ii"] += int((g16 >= -TOL).any(1).sum())
            viol["T3_iii"] += int((g8 >= -TOL).any(1).sum())
            # leaf-level case logic
            lf = leaf_of[idx]
            A_pt = G8[idx][:, 7] >= 0          # edge 3 of 8 separates Q at this sample
            B_pt = G8[idx][:, 1] >= 0          # edge 1 of Q separates 8 at this sample
            slack = 0.5 - np.abs(beta[idx]) - np.tan(pa / 2)
            leaves_here = np.unique(lf)
            anyA = np.zeros(m, bool); anyB = np.zeros(m, bool)
            np.logical_or.at(anyA, lf, A_pt); np.logical_or.at(anyB, lf, B_pt)
            caseA_leaves += int(anyA.sum()); caseB_leaves += int(anyB.sum())
            selA = anyA[lf]; selB = anyB[lf]
            if selA.any():
                ext["T3_min_slack_caseA"] = min(ext["T3_min_slack_caseA"], float(slack[selA].min()))
                viol["T3_iv"] += int((slack[selA] < -TOL).sum())
            if selB.any():
                ext["T3_max_absf_caseB"] = max(ext["T3_max_absf_caseB"], float(np.abs(f[idx][selB]).max()))
                ext["T3_min_h_caseB"] = min(ext["T3_min_h_caseB"], float(h[idx][selB].min()))
                viol["T3_v"] += int(((np.abs(f[idx][selB]) > 0.5 + TOL) | (h[idx][selB] < 0.5 - TOL)).sum())
            dd = disj8[idx] & disj16[idx]
            if dd.any():
                direct_samples += int(dd.sum())
                ext["T3_min_h_direct"] = min(ext["T3_min_h_direct"], float(h[idx][dd].min()))
                viol["T3_direct"] += int((h[idx][dd] < 1.5 - TOL).sum())
    out["violations"] = viol
    out["extremes"] = {k: (v if not isinstance(v, float) else (None if not np.isfinite(v) else v)) for k, v in ext.items()}
    out["caseA_possible_leaves_sampled"] = caseA_leaves; out["caseB_possible_leaves_sampled"] = caseB_leaves
    out["T3_direct_samples"] = direct_samples
    out["total_violations"] = int(sum(viol.values()))
    out["cpu_s"] = round(time.process_time() - t0, 1)
    out["exit"] = 0 if out["total_violations"] == 0 else 1
    print(json.dumps(out))
    sys.exit(out["exit"])


if __name__ == "__main__":
    main()
