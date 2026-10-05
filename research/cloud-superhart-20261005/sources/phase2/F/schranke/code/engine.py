"""Numerical exploration engine for charge (weighted piercing) relaxations.

NOT a proof tool: floating point, sampled placements.  Used to estimate how
strong site/feature relaxations can be at a given container side L.

Unit squares, container [0,L]^2, placement p=(cx,cy,theta), theta in [0,pi/4]
(D4-symmetric weights make this sufficient).
"""
import numpy as np
import highspy

def d4_images(x, y, L):
    c = L / 2.0
    X, Y = x - c, y - c
    imgs = [(X, Y), (-X, Y), (X, -Y), (-X, -Y), (Y, X), (-Y, X), (Y, -X), (-Y, -X)]
    return [(a + c, b + c) for a, b in imgs]

def make_orbit_sites(base_pts, L, tol=1e-9):
    """base_pts: list of (x,y). Returns sites array (N,2) and orbit id per site."""
    sites = []
    orbit = []
    for k, (x, y) in enumerate(base_pts):
        imgs = d4_images(x, y, L)
        uniq = []
        for p in imgs:
            if all(abs(p[0] - q[0]) > tol or abs(p[1] - q[1]) > tol for q in uniq):
                uniq.append(p)
        for p in uniq:
            sites.append(p)
            orbit.append(k)
    return np.array(sites), np.array(orbit)

def charge_grid(site_w, sites, L, theta, h=0.01, half=0.5):
    """For fixed theta, compute charge (sum of weights of sites strictly inside the
    unit square) for rotated-centre grid.  Returns (charge array over legal centres,
    list of centres).  Rotated coordinates: u = R(-theta) x."""
    ct, st = np.cos(theta), np.sin(theta)
    u = ct * sites[:, 0] + st * sites[:, 1]
    v = -st * sites[:, 0] + ct * sites[:, 1]
    # grid in rotated centre coords covering the rotated container
    corners = np.array([[0, 0], [L, 0], [0, L], [L, L]])
    cu = ct * corners[:, 0] + st * corners[:, 1]
    cv = -st * corners[:, 0] + ct * corners[:, 1]
    umin, umax = cu.min() - 1, cu.max() + 1
    vmin, vmax = cv.min() - 1, cv.max() + 1
    nu = int(np.ceil((umax - umin) / h)) + 1
    nv = int(np.ceil((vmax - vmin) / h)) + 1
    # histogram site weights into cells
    iu = np.floor((u - umin) / h).astype(int)
    iv = np.floor((v - vmin) / h).astype(int)
    H = np.zeros((nu + 1, nv + 1))
    np.add.at(H, (iu, iv), site_w)
    S = np.zeros((nu + 2, nv + 2))
    S[1:, 1:] = H.cumsum(0).cumsum(1)
    # centre grid points at cell centres (umin + (i+0.5) h)
    k = int(round(half / h))
    ii = np.arange(nu)
    jj = np.arange(nv)
    # box of cells [i-k+1 .. i+k-1] approximates |u - c| < half (open), c at cell centre
    lo_i = np.clip(ii - k + 1, 0, nu); hi_i = np.clip(ii + k, 0, nu)
    lo_j = np.clip(jj - k + 1, 0, nv); hi_j = np.clip(jj + k, 0, nv)
    Q = (S[hi_i[:, None], hi_j[None, :]] - S[lo_i[:, None], hi_j[None, :]]
         - S[hi_i[:, None], lo_j[None, :]] + S[lo_i[:, None], lo_j[None, :]])
    # legal centres: back-rotate grid centres, test inside [r, L-r]^2
    r = (ct + st) / 2.0
    cuu = umin + (ii + 0.5) * h
    cvv = vmin + (jj + 0.5) * h
    CU, CV = np.meshgrid(cuu, cvv, indexing='ij')
    X = ct * CU - st * CV
    Y = st * CU + ct * CV
    legal = (X >= r) & (X <= L - r) & (Y >= r) & (Y <= L - r)
    return Q, legal, X, Y

def captured_sites(sites, p, half=0.5):
    cx, cy, th = p
    ct, st = np.cos(th), np.sin(th)
    dx = sites[:, 0] - cx; dy = sites[:, 1] - cy
    u = ct * dx + st * dy
    v = -st * dx + ct * dy
    return np.nonzero((np.abs(u) < half) & (np.abs(v) < half))[0]
