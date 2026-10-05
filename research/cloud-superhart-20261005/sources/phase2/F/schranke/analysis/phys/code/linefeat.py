"""Collinear k-of-n threshold features (line capacity rules).

For collinear sites s_1..s_n (in order) and convex closed cores, 'captures >= k' has
indicator  sum_j [s_j & s_{j+k-1}] - sum_j [s_j & s_{j+k}]  (boxes of extreme pairs).
Budget floor(n/k).
"""
import numpy as np

def add_line_terms(fs, sites_in_order, k, fid):
    n = len(sites_in_order)
    terms = []
    for j in range(n - k + 1):
        terms.append(((j, j + k - 1), 1))
    for j in range(n - k):
        terms.append(((j, j + k), -1))
    fs.imgs.append((tuple(sites_in_order), terms))
    fs.fid.append(fid)

def line_site_positions(L, h, delta, horizontal=True):
    n = int(np.floor(L / delta))
    off = (L - (n - 1) * delta) / 2
    xs = off + delta * np.arange(n)
    if horizontal:
        return np.stack([xs, np.full(n, h)], 1)
    return np.stack([np.full(n, h), xs], 1)
