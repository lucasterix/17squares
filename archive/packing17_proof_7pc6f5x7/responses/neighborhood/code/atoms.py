"""
Exact normal form for square packing constraints (Lemma 0 of REPORT.md).

Variables ordering for a configuration of n squares:
    z = [ax_0, ay_0, th_0, ax_1, ay_1, th_1, ..., ax_{n-1}, ay_{n-1}, th_{n-1}, L]
    dim = 3n+1.  Index helpers below.

Atom kinds:
  ('wall', i, side, e1, e2) with side in 0..3
      side 0: g = ax_i - h_e(th_i)                (left)
      side 1: g = L - ax_i - h_e(th_i)            (right)
      side 2: g = ay_i - h_e(th_i)                (bottom)
      side 3: g = L - ay_i - h_e(th_i)            (top)
  ('pair', i, j, owner, ax, s, e1, e2)  with i<j, owner in {0,1} (0 -> i owns
      the separating axis, 1 -> j owns it), ax in {0,1} (0 -> u, 1 -> v),
      s in {+1,-1}
      n = u(th_owner) or v(th_owner)
      g = s*<a_j - a_i, n> - 1/2 - h_e(th_j - th_i)
  h_e(t) = 0.5*(e1*cos t + e2*sin t)
"""
import numpy as np
import itertools

def idx_a(i):  return (3*i, 3*i+1)
def idx_t(i):  return 3*i+2
def idx_L(n):  return 3*n

def h(e1, e2, t):   return 0.5*(e1*np.cos(t) + e2*np.sin(t))
def hp(e1, e2, t):  return 0.5*(-e1*np.sin(t) + e2*np.cos(t))
def hpp(e1, e2, t): return -h(e1, e2, t)

def phi(t): return 0.5*(abs(np.cos(t)) + abs(np.sin(t)))

def all_wall_atoms(n):
    return [('wall', i, side, e1, e2)
            for i in range(n) for side in range(4)
            for e1 in (1,-1) for e2 in (1,-1)]

def pair_branches(i, j):
    """the 8 separating-axis branches for pair (i,j)."""
    return [(owner, ax, s) for owner in (0,1) for ax in (0,1) for s in (1,-1)]

def pair_atoms_for_branch(i, j, br):
    owner, ax, s = br
    return [('pair', i, j, owner, ax, s, e1, e2)
            for e1 in (1,-1) for e2 in (1,-1)]

# ---------------------------------------------------------------- evaluation
def val(atom, z, n):
    if atom[0] == 'wall':
        _, i, side, e1, e2 = atom
        ax, ay = z[idx_a(i)[0]], z[idx_a(i)[1]]
        t = z[idx_t(i)]; L = z[idx_L(n)]
        base = [ax, L-ax, ay, L-ay][side]
        return base - h(e1, e2, t)
    else:
        _, i, j, owner, axk, s, e1, e2 = atom
        ti, tj = z[idx_t(i)], z[idx_t(j)]
        to = ti if owner == 0 else tj
        nv = np.array([np.cos(to), np.sin(to)]) if axk == 0 else np.array([-np.sin(to), np.cos(to)])
        d = np.array([z[idx_a(j)[0]]-z[idx_a(i)[0]], z[idx_a(j)[1]]-z[idx_a(i)[1]]])
        return s*float(nv @ d) - 0.5 - h(e1, e2, tj-ti)

def grad(atom, z, n):
    g = np.zeros(3*n+1)
    if atom[0] == 'wall':
        _, i, side, e1, e2 = atom
        t = z[idx_t(i)]
        if side == 0: g[idx_a(i)[0]] = 1.0
        elif side == 1: g[idx_a(i)[0]] = -1.0; g[idx_L(n)] = 1.0
        elif side == 2: g[idx_a(i)[1]] = 1.0
        else: g[idx_a(i)[1]] = -1.0; g[idx_L(n)] = 1.0
        g[idx_t(i)] = -hp(e1, e2, t)
        return g
    _, i, j, owner, axk, s, e1, e2 = atom
    ti, tj = z[idx_t(i)], z[idx_t(j)]
    to = ti if owner == 0 else tj
    if axk == 0:
        nv = np.array([np.cos(to), np.sin(to)]); nvp = np.array([-np.sin(to), np.cos(to)])
    else:
        nv = np.array([-np.sin(to), np.cos(to)]); nvp = np.array([-np.cos(to), -np.sin(to)])
    d = np.array([z[idx_a(j)[0]]-z[idx_a(i)[0]], z[idx_a(j)[1]]-z[idx_a(i)[1]]])
    g[idx_a(j)[0]] = s*nv[0]; g[idx_a(j)[1]] = s*nv[1]
    g[idx_a(i)[0]] = -s*nv[0]; g[idx_a(i)[1]] = -s*nv[1]
    dl = tj - ti
    # d/dt_owner of s<d,n>
    to_idx = idx_t(i) if owner == 0 else idx_t(j)
    g[to_idx] += s*float(nvp @ d)
    g[idx_t(i)] += hp(e1, e2, dl)     # d/dt_i of (-h_e(t_j-t_i))
    g[idx_t(j)] += -hp(e1, e2, dl)
    return g

def hess(atom, z, n):
    H = np.zeros((3*n+1, 3*n+1))
    if atom[0] == 'wall':
        _, i, side, e1, e2 = atom
        t = z[idx_t(i)]
        H[idx_t(i), idx_t(i)] = -hpp(e1, e2, t)
        return H
    _, i, j, owner, axk, s, e1, e2 = atom
    ti, tj = z[idx_t(i)], z[idx_t(j)]
    to = ti if owner == 0 else tj
    if axk == 0:
        nv = np.array([np.cos(to), np.sin(to)]); nvp = np.array([-np.sin(to), np.cos(to)])
    else:
        nv = np.array([-np.sin(to), np.cos(to)]); nvp = np.array([-np.cos(to), -np.sin(to)])
    nvpp = -nv
    d = np.array([z[idx_a(j)[0]]-z[idx_a(i)[0]], z[idx_a(j)[1]]-z[idx_a(i)[1]]])
    to_idx = idx_t(i) if owner == 0 else idx_t(j)
    # d^2/dt_owner^2 of s<d,n>
    H[to_idx, to_idx] += s*float(nvpp @ d)
    # cross d/dt_owner d/da
    for c in (0,1):
        H[to_idx, idx_a(j)[c]] += s*nvp[c]; H[idx_a(j)[c], to_idx] += s*nvp[c]
        H[to_idx, idx_a(i)[c]] += -s*nvp[c]; H[idx_a(i)[c], to_idx] += -s*nvp[c]
    # -h_e(t_j-t_i) part
    dl = tj - ti
    hh = hpp(e1, e2, dl)
    H[idx_t(i), idx_t(i)] += -hh
    H[idx_t(j), idx_t(j)] += -hh
    H[idx_t(i), idx_t(j)] += hh
    H[idx_t(j), idx_t(i)] += hh
    return H

# ------------------------------------------------------------ admissibility
def pair_sep_margin(i, j, z, n):
    """max over the 8 branches of (min over the 4 e of atom value).
       >= 0 iff interiors are disjoint (Lemma 0)."""
    best = -np.inf; bestbr = None
    for br in pair_branches(i, j):
        m = min(val(a, z, n) for a in pair_atoms_for_branch(i, j, br))
        if m > best: best, bestbr = m, br
    return best, bestbr

def wall_margin(z, n):
    return min(val(a, z, n) for a in all_wall_atoms(n))

def admissible_margin(z, n):
    m = wall_margin(z, n)
    for i in range(n):
        for j in range(i+1, n):
            m = min(m, pair_sep_margin(i, j, z, n)[0])
    return m
