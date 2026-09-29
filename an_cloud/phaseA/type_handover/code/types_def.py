"""types_def.py -- hypotheses of the certified open word types, as data (transcribed from the certified sources, read-only).

Every type: labelled word (squares), roles (for the choice of representatives), T1 domain(s), tree edges (T2),
frame squares (T3), window(s), links (forcing cells).  Link = (A, B, N, T): Delta = z_B - z_A,
N = candidate normals as signed axes (q, k, s), T = transverse axes (q, k); axis (q,0) = u(phi_q), (q,1) = u(phi_q+90deg).
Cell F_j = { |m.Delta| < rho (m in T), n.Delta > -rho (n in N) }, rho = (1 + |cos(phA-phB)| + |sin(phA-phB)|)/2.

Sources (all EXTERN for this strand):
  E1OPEN  S1.6  phase2/S1/s16-e1open/tex/e1_open.tex  Def 2.3 (links, Table 1), Def 2.6 (type), Def 5.1 (cells, W*), Thm 5.5, Cor 5.6
  BURNS11 S4.2  phase2/S4/s42-burns/tex/burns_s42.tex Def 2.1 (links), Def 2.4 (type), Thm 5.1, Cor 5.2
  POCKET8 S4.2 pocket sub-word (Burns frame) = g4a h-word under sigma (phase2/G/g4a-atlas-m2/tex/sec_m2b.tex Lemma sym,
          Cor open; window 0.15: g4a RESULT claim 'Window 0.15 deg', VERIFIZIERT-EXAKT there)
  ARCH    g4b   phase2/G/g4b-l3-cantrell/tex/g4b_full.tex Def arch, Def typeA, Thm A (arch), Thm A-ext, Thm A-far/-bis
  L3P     g4b   Def typeL3, Thm B (l3), Thm B-bis (l3bf), Thm B-far/-bis
The link tables of ARCH/L3P coincide with le4-atlas-exact/code/lib.py (independently parsed there); E1OPEN and
BURNS11 were re-read from the tex tables for this strand (identical)."""
import json
from fractions import Fraction as F

S16 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s16-e1open'
G4B = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell'

BURNS_LINKS = {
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

E1_LINKS = {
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

ARCH_LINKS = {
    'L1': (9, 3, [(9, 1, 1), (3, 1, 1)], [(9, 0), (3, 0)]),
    'L2': (3, 13, [(3, 1, 1)], [(3, 0), (13, 0), (13, 1)]),
    'L3': (13, 15, [(13, 1, 1), (15, 1, 1)], [(13, 0), (15, 0)]),
    'L4': (15, 1, [(15, 1, 1)], [(15, 0), (1, 0), (1, 1)]),
    'L5': (10, 4, [(10, 1, 1), (4, 1, 1)], [(10, 0), (4, 0)]),
    'L6': (4, 14, [(4, 1, 1)], [(4, 0), (14, 0), (14, 1)]),
    'L7': (14, 16, [(14, 0, 1), (16, 0, 1)], [(14, 1), (16, 1)]),
    'L8': (16, 1, [(16, 0, 1)], [(16, 1), (1, 0), (1, 1)]),
}

L3_LINKS = {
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


# ---------------------------------------------------------------- T1 conditions (all angles in DEGREES, exact rationals)
#   ('in', q, lo, hi)          phi_q in [lo, hi]
#   ('in90m', q, lo, hi)       90 - phi_q in [lo, hi]           (arch tau_R)
#   ('gap', a, b, d)           phi_a - phi_b >= d               (S1.6: theta - phi7 >= 5)
#   ('any', [cond-lists])      one of the alternatives holds on the whole box
#   ('cells2', (qa, fa), (qb, fb), cells, sorted)   (fa(phi_qa), fb(phi_qb)) (sorted if flag) in a listed closed cell
#   window: ('const', w) or ('s16', ) (W* from S1.6's certified cells)

def _cells_1deg(fn, kind):
    out = []
    for line in open(fn):
        d = json.loads(line)
        if d.get('status') != 'ok':
            continue
        wdt = F(d.get('slab', '1'))
        if kind == 'arch':      # a = phi13 in [a0, a0+w] -> tauR in [90-a0-w, 90-a0]; b = phi14 in [b0, b0+w]
            a0, b0 = F(d['a0']), F(d['b0'])
            out.append(((90 - a0 - wdt, 90 - a0), (b0, b0 + wdt)))
        else:                   # l3: (phi6, phi5) in [t0,t0+w] x [g0,g0+w]
            t0, g0 = F(d['t0']), F(d['g0'])
            out.append(((t0, t0 + wdt), (g0, g0 + wdt)))
    return out


def s16_cells():
    """certified cells of S1.6 Definition 5.1: list of (theta-interval, phi7-interval, w) in degrees (exact)."""
    cells = []
    # far_chain: [t,t+1], t=52..79, chain model (phi7-free: Phi=[5,75]), w=1/10
    for t in range(52, 80):
        cells.append(((F(t), F(t + 1)), (F(5), F(75)), F(1, 10), 'far_chain'))
    # far_pocket: [t,t+1] x [p, min(p+1, min(42.75, t-4))], t=35..47, p=30.5,31.5,..., w=1/10
    for t in range(35, 48):
        top = min(F(4275, 100), F(t - 4))
        p = F(61, 2)
        while p < top:
            cells.append(((F(t), F(t + 1)), (p, min(p + 1, top)), F(1, 10), 'far_pocket'))
            p += 1
    # far_low: [t,t+1] x [p, min(p+1, min(30.5, t-4))], t=10..49, p=5,6,...; and [50,3215/64] x [p, min(p+1,30.5)]
    for t in range(10, 50):
        top = min(F(61, 2), F(t - 4))
        p = F(5)
        while p < top:
            cells.append(((F(t), F(t + 1)), (p, min(p + 1, top)), F(1, 10), 'far_low'))
            p += 1
    p = F(5)
    while p < F(61, 2):
        cells.append(((F(50), F(3215, 64)), (p, min(p + 1, F(61, 2))), F(1, 10), 'far_low'))
        p += 1
    # near cells (cells_final.json): chain cells have Phi = [5,75]
    for c in json.load(open(S16 + '/cells_final.json')):
        th = (F(c['th'][0]), F(c['th'][1]))
        ph = (F(5), F(75)) if c['model'] == 'chain' else (F(c['p7'][0]), F(c['p7'][1]))
        cells.append((th, ph, F(c['w']), 'near'))
    for fn, tag in (('near_up.jsonl', 'near_up'), ('wide.jsonl', 'wide')):
        for line in open(S16 + '/cert/' + fn):
            i = line.find('"tree"')
            head = json.loads(line[:i].rstrip().rstrip(',') + '}') if i > 0 else json.loads(line)
            if head.get('status') != 'ok':
                continue
            th = (F(head['th'][0]), F(head['th'][1]))
            ph = (F(5), F(75)) if head['model'] == 'chain' else (F(head['p7'][0]), F(head['p7'][1]))
            cells.append((th, ph, F(head['w']), tag))
    return cells


def make_types(load_cells=True):
    T = {}
    T['BURNS11'] = dict(
        src='S4.2 Thm 5.1 / Cor 5.2 (Burns frame, burns_F2_exact.json)',
        squares=[3, 14, 1, 4, 6, 8, 11, 10, 9, 13, 16],
        role={4: 'hub', 14: 'blk', 1: 'blk', 11: 'blk', 10: 'blk', 3: 'frm', 6: 'frm', 8: 'frm', 9: 'frm', 13: 'frm', 16: 'frm'},
        edges=[(14, 1), (1, 4), (14, 11), (11, 10), (4, 10)], frame=[3, 6, 8, 9, 13, 16], links=BURNS_LINKS,
        domains={'S4.2 Thm5.1': dict(t1=[('in', 4, F(45), F(58))], window=('const', F(1, 10))),
                 'S4.2 Cor5.2': dict(t1=[('in', 4, F(10), F(80))], window=('const', F(1, 10)))})
    PL = {k: BURNS_LINKS[k] for k in ('L1', 'L6', 'L7', 'L8', 'L9', 'L10', 'L11')}
    T['POCKET8'] = dict(
        src='S4.2 pocket sub-word, Burns frame (= g4a h-word under sigma(x,y)=(L-y,L-x))',
        squares=[3, 14, 11, 10, 4, 9, 13, 16],
        role={4: 'hub', 14: 'blk', 11: 'blk', 10: 'blk', 3: 'frm', 9: 'frm', 13: 'frm', 16: 'frm'},
        edges=[(14, 11), (11, 10), (4, 10)], frame=[3, 9, 13, 16], links=PL,
        domains={'h-word w=0.15 [10,50.5]': dict(t1=[('in', 4, F(10), F(101, 2))], window=('const', F(3, 20))),
                 'h-word w=0.1 [10,50.5]': dict(t1=[('in', 4, F(10), F(101, 2))], window=('const', F(1, 10))),
                 'h-word w=0.1 [57,80]': dict(t1=[('in', 4, F(57), F(80))], window=('const', F(1, 10)))})
    arch_doms = {'g4b Thm A': dict(t1=[('in90m', 13, F(35), F(39)), ('in', 14, F(35), F(39))], window=('const', F(1, 10))),
                 'g4b Thm A-ext': dict(t1=[('any', [[('in90m', 13, F(35), F(39)), ('in', 14, F(81, 2), F(165, 4))],
                                                    [('in', 14, F(35), F(39)), ('in90m', 13, F(81, 2), F(165, 4))]])],
                                       window=('const', F(1, 10)))}
    if load_cells:
        archfar = _cells_1deg(G4B + '/cert/arch_far_family_ok.jsonl', 'arch') + _cells_1deg(G4B + '/cert/archbf_far_family_ok.jsonl', 'arch')
        arch_doms['g4b Thm A-far/bis'] = dict(t1=[('cells2', (13, 'in90m'), (14, 'id'), archfar, True)], window=('const', F(1, 10)))
    T['ARCH'] = dict(
        src='g4b Def typeA (B006 frame); Thm A, A-ext, A-far, A-far-bis', squares=[9, 3, 1, 4, 10, 13, 15, 14, 16],
        role={13: 'hub', 15: 'blk13', 14: 'hub2', 16: 'blk14', 9: 'frm', 3: 'frm', 1: 'frm', 4: 'frm', 10: 'frm'},
        edges=[(13, 15), (14, 16)], frame=[9, 3, 1, 4, 10], links=ARCH_LINKS, domains=arch_doms)
    l3_doms = {'g4b Thm B': dict(t1=[('in', 6, F(99, 2), F(199, 4)), ('in', 5, F(36), F(145, 4))], window=('const', F(1, 10))),
               'g4b Thm B-bis': dict(t1=[('in', 6, F(49), F(50)), ('in', 5, F(71, 2), F(73, 2))], window=('const', F(1, 10)))}
    if load_cells:
        l3far = _cells_1deg(G4B + '/cert/l3_far_family_ok.jsonl', 'l3') + _cells_1deg(G4B + '/cert/l3bf_far_family_ok.jsonl', 'l3')
        l3_doms['g4b Thm B-far/bis'] = dict(t1=[('cells2', (6, 'id'), (5, 'id'), l3far, False)], window=('const', F(1, 10)))
    T['L3P'] = dict(
        src='g4b L3 pocket type (B004 frame); Thm B, B-bis, B-far', squares=[0, 1, 2, 3, 4, 6, 5, 8, 11, 13, 14, 16],
        role={6: 'hub', 0: 'blk', 1: 'blk', 2: 'blk', 3: 'blk', 4: 'blk', 5: 'own', 8: 'frm', 11: 'frm', 13: 'frm', 14: 'frm', 16: 'frm'},
        edges=[(6, 0), (6, 1), (6, 4), (1, 3), (3, 2)], frame=[8, 11, 13, 14, 16], links=L3_LINKS, domains=l3_doms)
    e1_doms = {'S1.6 W* (cells)': dict(t1=[('in', 8, F(10), F(80)), ('in', 7, F(5), F(90)), ('gap', 8, 7, F(5))],
                                       window=('s16',))}
    e1_doms['S1.6 W=1/50 (global min of W*)'] = dict(t1=[('in', 8, F(10), F(80)), ('in', 7, F(5), F(90)), ('gap', 8, 7, F(5))],
                                                     window=('const', F(1, 50)))
    T['E1OPEN'] = dict(
        src='S1.6 T_E1(W*) (E1 normal form, e1_exact.json)',
        squares=[0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16],
        role={8: 'hub', 0: 'blk', 3: 'blk', 4: 'blk', 5: 'blk', 13: 'blk', 7: 'own',
              1: 'frm', 2: 'frm', 6: 'frm', 10: 'frm', 11: 'frm', 12: 'frm', 14: 'frm', 15: 'frm', 16: 'frm'},
        edges=[(3, 8), (8, 0), (3, 13), (4, 8), (0, 5)], frame=[1, 2, 6, 10, 11, 12, 14, 15, 16], links=E1_LINKS,
        domains=e1_doms, s16cells=(s16_cells() if load_cells else None))
    return T
