"""Exact local refinement of min-charge placements (for fixed theta, enumerate the
arrangement cells in a small window around a candidate centre)."""
import numpy as np

def local_min(model, p, w=0.03, dth=(0.0,), half=0.5 - 1e-12):
    """model: ChargeModel with weights; p=(cx,cy,th). Returns (best_charge, best_p)."""
    S = model.S
    best = (np.inf, p)
    L = model.L
    # precompute per-site feature incidence (images) once per model
    if not hasattr(model, '_inc') or model._inc_n != len(model.feats):
        inc = {}
        for k, f in enumerate(model.feats):
            if model.w[k] <= 1e-12:
                continue
            for im in f.images:
                for s in im:
                    inc.setdefault(s, []).append((k, im))
        model._inc = inc; model._inc_n = len(model.feats)
    for d in dth:
        cx, cy, th = p[0], p[1], p[2] + d
        c, s = np.cos(th), np.sin(th)
        J = np.array(S.tree.query_ball_point((cx, cy), np.sqrt(2) / 2 + w * 1.5 + 1e-9))
        if len(J) == 0:
            continue
        dx = S.xy[J, 0] - cx; dy = S.xy[J, 1] - cy
        u = c * dx + s * dy; v = -s * dx + c * dy
        # candidate breakpoints within window
        bu = np.concatenate([u - .5, u + .5]); bv = np.concatenate([v - .5, v + .5])
        bu = np.unique(np.concatenate([[-w, w], bu[(bu > -w) & (bu < w)]]))
        bv = np.unique(np.concatenate([[-w, w], bv[(bv > -w) & (bv < w)]]))
        mu_ = 0.5 * (bu[1:] + bu[:-1]); mv_ = 0.5 * (bv[1:] + bv[:-1])
        # evaluate capture pattern for each cell (vectorised)
        CU, CV = np.meshgrid(mu_, mv_, indexing='ij')
        CU = CU.ravel(); CV = CV.ravel()
        # legality
        X = cx + c * CU - s * CV; Y = cy + s * CU + c * CV
        r = 0.5 * (abs(c) + abs(s))
        leg = (X >= r) & (X <= L - r) & (Y >= r) & (Y <= L - r)
        if not leg.any():
            continue
        CU, CV, X, Y = CU[leg], CV[leg], X[leg], Y[leg]
        capm = (np.abs(u[None, :] - CU[:, None]) < half) & (np.abs(v[None, :] - CV[:, None]) < half)
        # charge per cell
        pos = {int(sid): t for t, sid in enumerate(J)}
        # features touching these sites
        feats = {}
        for sid in J:
            for (k, im) in model._inc.get(int(sid), []):
                feats[(k, im)] = 1
        ch = np.zeros(len(CU))
        for (k, im) in feats:
            f = model.feats[k]
            cols = [pos.get(sx, -1) for sx in im]
            if any(cc < 0 for cc in cols):
                # some site of the image is outside the neighbourhood -> never captured here
                cols = [cc for cc in cols if cc >= 0]
            cnt = capm[:, cols].sum(1) if cols else np.zeros(len(CU))
            ch += model.w[k] * (cnt >= f.thr)
        i = int(np.argmin(ch))
        if ch[i] < best[0]:
            best = (float(ch[i]), (float(X[i]), float(Y[i]), th))
    return best
