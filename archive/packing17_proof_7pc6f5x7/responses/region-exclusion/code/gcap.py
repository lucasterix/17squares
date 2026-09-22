"""Grouped-point capacity LP for packings of unit squares in [0,L]^2.

Certificate form.  Groups S_1..S_m (finite point sets in [0,L]^2) with integer capacities
kappa_k  >=  max # of pairwise-interior-disjoint unit squares in [0,L]^2 each containing a
point of S_k in its INTERIOR, and weights y_k >= 0 such that
        for every legal placement Q:   sum_{k : int(Q) cap S_k != empty} y_k  >= 1.
Then every admissible packing of n squares satisfies  n <= sum_k y_k kappa_k.

This module builds the LP and (separately) verifies coverage with a shrink margin so that a
grid of placements certifies the whole continuum.
"""
import numpy as np, itertools
from scipy.sparse import csr_matrix
from scipy.optimize import linprog

SQ2 = np.sqrt(2.0)

def wid(t): return np.cos(t)+np.sin(t)          # t in [0,pi/2]

def point_grid(L, M):
    h = L/M
    xs = (np.arange(M)+0.5)*h
    P = np.array([[x,y] for x in xs for y in xs])
    return P, h

def placements(L, dxy, K):
    """grid of placements; returns arrays cx,cy,t. Angles are cell centres of [0,pi/2)."""
    ts = (np.arange(K)+0.5)*(np.pi/2)/K
    out=[]
    for t in ts:
        w = wid(t); lo=w/2; hi=L-w/2
        if hi<lo: continue
        nn = max(1,int(np.ceil((hi-lo)/dxy)))
        g = np.linspace(lo,hi,nn+1)
        X,Y = np.meshgrid(g,g,indexing='ij')
        c = np.stack([X.ravel(),Y.ravel()],1)
        out.append((c, np.full(len(c),t), (g[1]-g[0]) if nn>0 else 0.0))
    return out, (np.pi/2)/K

def incidence(P, c, t, margin):
    """boolean matrix (len(c) x len(P)): P_j inside the square shrunk by `margin`."""
    u = np.array([np.cos(t),np.sin(t)]); v = np.array([-np.sin(t),np.cos(t)])
    d = P[None,:,:]-c[:,None,:]
    lx = d@u; ly = d@v
    h = 0.5-margin
    return (np.abs(lx)<=h)&(np.abs(ly)<=h)
