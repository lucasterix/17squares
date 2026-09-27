"""le4-atlas-exact: common library (FLOAT part): atlas loading, D4 images, type definitions of the certified open
types, float embedding search.  The exact (interval) evaluation lives in member_arb.py (primary, python-flint arb)
and member_iv.py (independent checker, mpmath.iv).

Type definitions are transcribed from the certified sources (read-only):
  BURNS11  S4.2 Definition def:links/def:type (S4/s42-burns/tex/burns_s42.tex, code/geom.py LINKS)
  POCKET8  S4.2 pocket sub-word (links L1,L6..L11; tree 4-10-11-14), used by S4.2 pocket/pocketfar certificates
           (Burns frame hub phi4 in [10,50.5]) and g4a region C (phi4 in [57,80]); = g4a h-word under sigma
  ARCH     g4b Definition def:typeA (s42c/geom.py LINKS)
  L3P      g4b L3 pocket network type (s42l3/geom.py LINKS)
  E1OPEN   S1.6 word (S1/s16-e1open/code/word.py LINKS, signed axes)
Axis convention: (q,0) = u(phi_q), (q,1) = u(phi_q + pi/2) for the representative phi_q; signed axis (q,k,s) = s*(q,k).
Cell F_j = { |m.D| < rho (m in T_j), n.D > -rho (n in N_j) },  D = z_B - z_A, rho = (1 + |cos(phA-phB)| + |sin(phA-phB)|)/2.
"""
import json, math, os
import numpy as np

ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact'
G4A = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2'
G4B = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell'
S42 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s42-burns'
S16 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s16-e1open'
U_FLOAT = 4.675530093604551

# ---------------------------------------------------------------- atlas
def load_atlas():
    """list of variants: dict(level, key, ids, L, P (17x3 float, angle rad)); level = '%.6f' % L"""
    out = []
    for line in open(ME + '/data/atlas_configs.jsonl'):
        d = json.loads(line)
        out.append(dict(level='%.6f' % d['L'], key=d['key'], ids=d['ids'], L=d['L'], P=np.array(d['P'], float),
                        count=d.get('count')))
    return out


def load_table():
    return json.load(open(ME + '/data/atlas_table.json'))


# ---------------------------------------------------------------- D4 (on [0,L]^2); g = (swap, fx, fy):
# (x,y) -> (x',y') = (y,x) if swap; then x' -> L-x' if fx; y' -> L-y' if fy.  Orientation-reversing iff swap^fx^fy odd.
D4 = [(s, fx, fy) for s in (0, 1) for fx in (0, 1) for fy in (0, 1)]


def d4_float(P, L, g):
    s, fx, fy = g
    Q = P.copy()
    if s:
        Q[:, [0, 1]] = Q[:, [1, 0]]
    if fx:
        Q[:, 0] = L - Q[:, 0]
    if fy:
        Q[:, 1] = L - Q[:, 1]
    if (s + fx + fy) % 2 == 1:
        Q[:, 2] = -Q[:, 2]
    return Q


# ---------------------------------------------------------------- types
def _burns_links():
    return {
        'L1': (3, 14, [(14, 0, 1)], [(14, 1), (3, 0), (3, 1)]),
        'L2': (14, 1, [(14, 0, 1), (1, 0, 1)], [(14, 1), (1, 1)]),
        'L3': (1, 4, [(1, 0, 1), (4, 0, 1)], [(1, 1), (4, 1)]),
        'L4': (4, 6, [(4, 0, 1)], [(4, 1), (6, 0), (6, 1)]),
        'L5': (6, 8, [(6, 1, 1), (8, 1, 1)], [(6, 0), (8, 0)]),
        'L6': (14, 11, [(14, 0, 1), (11, 0, 1)], [(14, 1), (11, 1)]),
        'L7': (11, 10, [(11, 0, 1), (10, 0, 1)], [(11, 1), (10, 1)]),
        'L8': (4, 10, [(4, 1, 1), (10, 1, 1)], [(4, 0), (10, 0)]),
        'L9': (9, 4, [(4, 1, 1)], [(4, 0), (9, 0), (9, 1)]),
        'L10': (13, 9, [(13, 1, 1), (9, 1, 1)], [(13, 0), (9, 0)]),
        'L11': (10, 16, [(16, 1, 1)], [(16, 0), (10, 0), (10, 1)]),
    }


def _load_cells(fn, kind):
    """one-degree family cells -> list of ((lo1,hi1),(lo2,hi2)) in the type's T1 coordinates (degrees)"""
    cells = []
    for line in open(fn):
        d = json.loads(line)
        if d.get('status') != 'ok':
            continue
        wdt = float(eval(d.get('slab', '1')))
        if kind == 'arch':   # a = phi13 in [a0, a0+wdt] -> tauR in [90-a0-wdt, 90-a0]; b = phi14 in [b0, b0+wdt]
            a0, b0 = float(eval(d['a0'])), float(eval(d['b0']))
            cells.append(((90 - a0 - wdt, 90 - a0), (b0, b0 + wdt)))
        else:                # l3: (phi6, phi5) in [t0, t0+wdt] x [g0, g0+wdt]
            t0, g0 = float(eval(d['t0'])), float(eval(d['g0']))
            cells.append(((t0, t0 + wdt), (g0, g0 + wdt)))
    return cells


def make_types():
    T = {}
    BL = _burns_links()
    # classes: 'hub' (the T1 square), 'blk' (representative near the hub's), 'frm' (near 0), 'own' (own T1 angle)
    T['BURNS11'] = dict(
        src='S4.2 Thm 5.1 / Cor 5.2 (Burns frame)', squares=[3, 14, 1, 4, 6, 8, 11, 10, 9, 13, 16],
        cls={4: 'hub', 14: 'blk', 1: 'blk', 11: 'blk', 10: 'blk', 3: 'frm', 6: 'frm', 8: 'frm', 9: 'frm', 13: 'frm', 16: 'frm'},
        t1=lambda ph: {'hub': ph[4]}, rel=[(14, 1), (1, 4), (14, 11), (11, 10), (4, 10)], frame=[3, 6, 8, 9, 13, 16],
        links=BL,
        domains=[dict(name='S4.2 Thm5.1 phi4 in [45,58], w=0.1', box={'hub': (45, 58)}, w=0.1),
                 dict(name='S4.2 Cor5.2 phi4 in [10,80], w=0.1', box={'hub': (10, 80)}, w=0.1)])
    PL = {k: BL[k] for k in ('L1', 'L6', 'L7', 'L8', 'L9', 'L10', 'L11')}
    T['POCKET8'] = dict(
        src='S4.2 pocket sub-word (= g4a h-word under sigma); S4.2 pocket+pocketfar [10,50.5], g4a regC [57,80], g4a w15 [10,50.5]',
        squares=[3, 14, 11, 10, 4, 9, 13, 16],
        cls={4: 'hub', 14: 'blk', 11: 'blk', 10: 'blk', 3: 'frm', 9: 'frm', 13: 'frm', 16: 'frm'},
        t1=lambda ph: {'hub': ph[4]}, rel=[(14, 11), (11, 10), (4, 10)], frame=[3, 9, 13, 16], links=PL,
        domains=[dict(name='h-word w=0.15, phi4(Burns) in [10,50.5] (M2 hub [39.5,80]) [S4.2 cert_w15 + g4a w15]', box={'hub': (10, 50.5)}, w=0.15),
                 dict(name='h-word w=0.1, phi4(Burns) in [10,50.5] (M2 hub [39.5,80]) [S4.2 pocket+pocketfar]', box={'hub': (10, 50.5)}, w=0.1),
                 dict(name='h-word w=0.1, phi4(Burns) in [57,80] (M2 hub [10,33]) [g4a region C]', box={'hub': (57, 80)}, w=0.1)])
    AL = {
        'L1': (9, 3, [(9, 1, 1), (3, 1, 1)], [(9, 0), (3, 0)]),
        'L2': (3, 13, [(3, 1, 1)], [(3, 0), (13, 0), (13, 1)]),
        'L3': (13, 15, [(13, 1, 1), (15, 1, 1)], [(13, 0), (15, 0)]),
        'L4': (15, 1, [(15, 1, 1)], [(15, 0), (1, 0), (1, 1)]),
        'L5': (10, 4, [(10, 1, 1), (4, 1, 1)], [(10, 0), (4, 0)]),
        'L6': (4, 14, [(4, 1, 1)], [(4, 0), (14, 0), (14, 1)]),
        'L7': (14, 16, [(14, 0, 1), (16, 0, 1)], [(14, 1), (16, 1)]),
        'L8': (16, 1, [(16, 0, 1)], [(16, 1), (1, 0), (1, 1)]),
    }
    archfar = _load_cells(G4B + '/cert/arch_far_family_ok.jsonl', 'arch') + _load_cells(G4B + '/cert/archbf_far_family_ok.jsonl', 'arch')
    T['ARCH'] = dict(
        src='g4b Def typeA (B006 frame); Thm A, A-ext, A-far, A-far-bis', squares=[9, 3, 1, 4, 10, 13, 15, 14, 16],
        cls={13: 'hubR', 15: 'blkR', 14: 'hubL', 16: 'blkL', 9: 'frm', 3: 'frm', 1: 'frm', 4: 'frm', 10: 'frm'},
        t1=lambda ph: {'tR': 90.0 - ph[13], 'tL': ph[14]}, rel=[(13, 15), (14, 16)], frame=[9, 3, 1, 4, 10], links=AL,
        domains=[dict(name='g4b Thm A: tauR,tauL in [35,39], w=0.1', box={'tR': (35, 39), 'tL': (35, 39)}, w=0.1),
                 dict(name='g4b Thm A-ext: tauR in [35,39], tauL in [40.5,41.25], w=0.1', box={'tR': (35, 39), 'tL': (40.5, 41.25)}, w=0.1),
                 dict(name='g4b Thm A-far/A-far-bis: (tauR,tauL) sorted in a listed 1-deg cell, w=0.1', cells=archfar, sorted=True, w=0.1)])
    LL = {
        'L1': (0, 6, [(0, 0, 1), (6, 0, 1)], [(0, 1), (6, 1)]),
        'L2': (11, 0, [(0, 0, 1)], [(0, 1), (11, 0), (11, 1)]),
        'L3': (1, 3, [(1, 1, 1), (3, 1, 1)], [(1, 0), (3, 0)]),
        'L4': (6, 1, [(6, 1, 1), (1, 1, 1)], [(6, 0), (1, 0)]),
        'L5': (2, 3, [(2, 0, 1), (3, 0, 1)], [(2, 1), (3, 1)]),
        'L6': (16, 2, [(2, 0, 1)], [(2, 1), (16, 0), (16, 1)]),
        'L7': (4, 6, [(4, 1, 1), (6, 1, 1)], [(4, 0), (6, 0)]),
        'L8': (13, 4, [(13, 1, 1)], [(13, 0), (4, 0), (4, 1)]),
        'L9': (11, 5, [(5, 1, 1)], [(5, 0), (11, 0), (11, 1)]),
        'L10': (5, 16, [(5, 1, 1)], [(5, 0), (16, 0), (16, 1)]),
        'L11': (6, 14, [(6, 0, 1)], [(6, 1), (14, 0), (14, 1)]),
        'L12': (14, 8, [(14, 1, 1), (8, 1, 1)], [(14, 0), (8, 0)]),
    }
    l3far = _load_cells(G4B + '/cert/l3_far_family_ok.jsonl', 'l3') + _load_cells(G4B + '/cert/l3bf_far_family_ok.jsonl', 'l3')
    T['L3P'] = dict(
        src='g4b L3 pocket network type (B004 frame); Thm B, B-bis, B-far, B-far-bis', squares=[0, 1, 2, 3, 4, 6, 5, 8, 11, 13, 14, 16],
        cls={6: 'hub', 0: 'blk', 1: 'blk', 2: 'blk', 3: 'blk', 4: 'blk', 5: 'own', 8: 'frm', 11: 'frm', 13: 'frm', 14: 'frm', 16: 'frm'},
        t1=lambda ph: {'t': ph[6], 'g': ph[5]}, rel=[(6, 0), (6, 1), (6, 4), (1, 3), (3, 2)], frame=[8, 11, 13, 14, 16], links=LL,
        domains=[dict(name='g4b Thm B: phi6 in [49.5,49.75], phi5 in [36,36.25], w=0.1', box={'t': (49.5, 49.75), 'g': (36, 36.25)}, w=0.1),
                 dict(name='g4b Thm B-bis: phi6 in [49,50], phi5 in [35.5,36.5], w=0.1', box={'t': (49, 50), 'g': (35.5, 36.5)}, w=0.1),
                 dict(name='g4b Thm B-far/B-far-bis: (phi6,phi5) in a listed 1-deg cell, w=0.1', cells=l3far, sorted=False, w=0.1)])
    EL = {
        'b38': (3, 8, [(3, 0, 1), (8, 0, 1)], [(3, 1), (8, 1)]),
        'b80': (8, 0, [(8, 0, 1), (0, 0, 1)], [(8, 1), (0, 1)]),
        'b313': (3, 13, [(3, 1, -1), (13, 1, -1)], [(3, 0), (13, 0)]),
        'b48': (4, 8, [(4, 1, 1), (8, 1, 1)], [(4, 0), (8, 0)]),
        'b05': (0, 5, [(0, 1, -1), (5, 1, -1)], [(0, 0), (5, 0)]),
        'f26': (2, 6, [(2, 1, 1), (6, 1, 1)], [(2, 0), (6, 0)]),
        'f1112': (11, 12, [(11, 0, -1), (12, 0, -1)], [(11, 1), (12, 1)]),
        'f1116': (11, 16, [(11, 1, 1), (16, 1, 1)], [(11, 0), (16, 0)]),
        'x36': (3, 6, [(3, 0, -1)], [(3, 1), (6, 0), (6, 1)]),
        'x014': (0, 14, [(0, 0, 1)], [(0, 1), (14, 0), (14, 1)]),
        'x315': (3, 15, [(3, 1, 1)], [(3, 0), (15, 0), (15, 1)]),
        'x010': (0, 10, [(0, 1, 1)], [(0, 0), (10, 0), (10, 1)]),
        'x1312': (13, 12, [(13, 1, -1)], [(13, 0), (12, 0), (12, 1)]),
        'x416': (4, 16, [(4, 1, -1)], [(4, 0), (16, 0), (16, 1)]),
        'x165': (16, 5, [(16, 1, 1)], [(16, 0), (5, 0), (5, 1)]),
        'p71': (7, 1, [(7, 1, 1)], [(7, 0), (1, 0), (1, 1)]),
        'p710': (7, 10, [(7, 0, 1)], [(7, 1), (10, 0), (10, 1)]),
        'p715': (7, 15, [(7, 0, -1)], [(7, 1), (15, 0), (15, 1)]),
        'p87': (8, 7, [(8, 1, 1)], [(8, 0), (7, 0), (7, 1)]),
    }
    T['E1OPEN'] = dict(
        src='S1.6 T_E1(W*) (E1 normal form), window taken as 1/50 deg (the minimum of W* in the near field)',
        squares=[0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16],
        cls={8: 'hub', 0: 'blk', 3: 'blk', 4: 'blk', 5: 'blk', 13: 'blk', 7: 'own',
             1: 'frm', 2: 'frm', 6: 'frm', 10: 'frm', 11: 'frm', 12: 'frm', 14: 'frm', 15: 'frm', 16: 'frm'},
        t1=lambda ph: {'th': ph[8], 'p7': ph[7], 'gap': ph[8] - 5.0 - ph[7]},
        rel=[(3, 8), (8, 0), (3, 13), (4, 8), (0, 5)], frame=[1, 2, 6, 10, 11, 12, 14, 15, 16], links=EL,
        domains=[dict(name='S1.6 T_E1: theta in [10,80], 5<=phi7<=theta-5, window 1/50 deg (conservative)',
                      box={'th': (10, 80), 'p7': (5, 90), 'gap': (0, 1e9)}, w=0.02),
                 dict(name='S1.6 T_E1 w=1/20: window 1/20 deg where the certified cell window W* >= 1/20',
                      box={'th': (10, 80), 'p7': (5, 90), 'gap': (0, 1e9)}, w=0.05),
                 dict(name='S1.6 T_E1 w=1/10: window 1/10 deg where the certified cell window W* >= 1/10',
                      box={'th': (10, 80), 'p7': (5, 90), 'gap': (0, 1e9)}, w=0.1)])
    return T


# ---------------------------------------------------------------- float evaluation
def rep_angle_deg(theta_rad, near_deg):
    """representative theta + k*90 (degrees) closest to near_deg"""
    a = math.degrees(theta_rad)
    k = round((near_deg - a) / 90.0)
    return a + 90.0 * k


def axis_f(ph_deg, k, s=1):
    a = math.radians(ph_deg + 90.0 * k)
    return s * np.array([math.cos(a), math.sin(a)])


def rho_f(pa, pb):
    d = math.radians(pa - pb)
    return (1 + abs(math.cos(d)) + abs(math.sin(d))) / 2


def cell_margin_f(T, name, Z, ph):
    A, B, N, TT = T['links'][name]
    D = Z[B] - Z[A]
    r = rho_f(ph[A], ph[B])
    ms = [r - abs(axis_f(ph[q], k) @ D) for (q, k) in TT] + [axis_f(ph[q], k, s) @ D + r for (q, k, s) in N]
    return min(ms)


def reps_for(T, Pg, roles):
    """float representatives (deg) of the type squares for an embedding roles: type label -> packing index"""
    ph = {}
    cls = T['cls']
    hubs = [q for q in T['squares'] if cls[q] in ('hub', 'hubR', 'hubL')]
    for q in hubs:
        a = math.degrees(Pg[roles[q], 2]) % 90.0
        ph[q] = a
    for q in T['squares']:
        c = cls[q]
        if c in ('hub', 'hubR', 'hubL'):
            continue
        th = Pg[roles[q], 2]
        if c == 'frm':
            ph[q] = rep_angle_deg(th, 0.0)
        elif c == 'own':
            ph[q] = math.degrees(th) % 90.0
        elif c == 'blk':
            h = [x for x in hubs if cls[x] == 'hub'][0]
            ph[q] = rep_angle_deg(th, ph[h])
        elif c == 'blkR':
            ph[q] = rep_angle_deg(th, ph[13])
        elif c == 'blkL':
            ph[q] = rep_angle_deg(th, ph[14])
    return ph


def slacks_f(T, Pg, roles, dom):
    """float slacks of one domain: dict cond -> slack (deg for angles, length for cells); None if outside domain type"""
    ph = reps_for(T, Pg, roles)
    Z = {q: Pg[roles[q], :2] for q in T['squares']}
    w = dom['w']
    sl = {}
    t1 = T['t1'](ph)
    if 'box' in dom:
        sl['T1'] = min(min(t1[k] - lo, hi - t1[k]) for k, (lo, hi) in dom['box'].items())
    else:
        a, b = t1[list(t1)[0]], t1[list(t1)[1]]
        if dom.get('sorted'):
            a, b = min(a, b), max(a, b)
        best = -1e9
        for (i1, i2) in dom['cells']:
            best = max(best, min(a - i1[0], i1[1] - a, b - i2[0], i2[1] - b))
        sl['T1'] = best
    sl['T2'] = min(w - abs(ph[B] - ph[A]) for (A, B) in T['rel']) if T['rel'] else 9.0
    sl['T3'] = min(w - abs(ph[q]) for q in T['frame'])
    sl['T4'] = min(cell_margin_f(T, nm, Z, ph) for nm in T['links'])
    sl['T4_by_link'] = {nm: cell_margin_f(T, nm, Z, ph) for nm in T['links']}
    return sl, ph


def embed_search(T, Pg, win=1.0, celltol=-1e-6):
    """all injective roles (type label -> packing index) satisfying relaxed type conditions (float):
    block reps within win deg of the hub's, frame within win of 0, cells with margin > -celltol."""
    sq = T['squares']
    cls = T['cls']
    # BFS order over links from the first hub
    hubs = [q for q in sq if cls[q] in ('hub', 'hubR', 'hubL')]
    adj = {q: set() for q in sq}
    for nm, (A, B, N, TT) in T['links'].items():
        adj[A].add(B); adj[B].add(A)
    order = [hubs[0]]
    while len(order) < len(sq):
        nxt = [q for q in sq if q not in order and any(p in order for p in adj[q])]
        if not nxt:
            nxt = [q for q in sq if q not in order]
        order.append(nxt[0])
    n = Pg.shape[0]
    ang = [math.degrees(Pg[i, 2]) % 90.0 for i in range(n)]
    res = []

    def ok_angle(q, i, roles):
        c = cls[q]
        a = ang[i]
        if c == 'frm':
            return min(a, 90 - a) <= win
        if c in ('hub', 'hubR', 'hubL', 'own'):
            return 5.0 <= a <= 85.0
        ref = {'blk': [x for x in hubs if cls[x] == 'hub'], 'blkR': [13], 'blkL': [14]}[c][0]
        if ref not in roles:
            return 5.0 <= a <= 85.0
        d = abs((a - ang[roles[ref]] + 45) % 90 - 45)
        return d <= win

    def cells_ok(roles):
        ph = reps_partial(roles)
        Z = {q: Pg[roles[q], :2] for q in roles}
        for nm, (A, B, N, TT) in T['links'].items():
            if A in roles and B in roles:
                if cell_margin_f(T, nm, Z, ph) <= -celltol:
                    return False
        return True

    def reps_partial(roles):
        ph = {}
        for q in roles:
            c = cls[q]
            th = Pg[roles[q], 2]
            if c in ('hub', 'hubR', 'hubL', 'own'):
                ph[q] = math.degrees(th) % 90.0
        for q in roles:
            c = cls[q]
            th = Pg[roles[q], 2]
            if c == 'frm':
                ph[q] = rep_angle_deg(th, 0.0)
            elif c in ('blk', 'blkR', 'blkL'):
                ref = {'blk': [x for x in hubs if cls[x] == 'hub'], 'blkR': [13], 'blkL': [14]}[c][0]
                ph[q] = rep_angle_deg(th, ph[ref]) if ref in ph else math.degrees(th) % 90.0
        return ph

    def rec(k, roles, used):
        if k == len(order):
            res.append(dict(roles))
            return
        q = order[k]
        for i in range(n):
            if i in used or not ok_angle(q, i, roles):
                continue
            roles[q] = i
            if cells_ok(roles):
                used.add(i)
                rec(k + 1, roles, used)
                used.discard(i)
            del roles[q]
    rec(0, {}, set())
    return res
