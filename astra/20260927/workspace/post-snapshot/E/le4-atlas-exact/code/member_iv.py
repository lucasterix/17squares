"""INDEPENDENT CHECKER (mpmath.iv, 50 digits) of the primary membership claims in runs/member_arb.json.
Independent of member_arb.py / lib.py in: number library (mpmath.iv instead of arb), link tables (parsed at run time
from the certified sources with ast: S4.2 code/geom.py, g4b code/s42c/geom.py and code/s42l3/geom.py, S1.6 code/word.py),
windows/domains (re-transcribed here from the theorem statements; family cells re-read from the certificate files),
D4 (matrix form about the centre), representatives (k from interval comparisons), cell formula (support-function
form), and for the h-word additionally the M2-frame formulation of g4a (anti-diagonal reflection, roles X..W, links
K1..K7 with nominal axes).  Input data: data/polished_0_235.jsonl (exact rationals) or the float representative, as
recorded by the primary.  Each claim is re-verified on the chart box of radius r0 and of radius r_cert.
E1 chart distance: exact E1 from data/e1_exact.json (K-elements at the isolating interval of t0).
Exit 0 iff every claim is re-verified.  Usage: member_iv.py [--nc]  (--nc: run the negative controls instead)."""
import sys, json, math, ast, time
from fractions import Fraction as Fr
import mpmath as mp
from mpmath import iv

iv.dps = 50
mp.mp.dps = 50
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact'
SRC = {'S42': '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s42-burns/code/geom.py',
       'ARCH': '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code/s42c/geom.py',
       'L3': '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code/s42l3/geom.py',
       'E1': '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s16-e1open/code/word.py'}
G4B = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell'
S16 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s16-e1open'
PI = iv.pi


def parse_links(fn):
    s = open(fn).read()
    i = s.index('LINKS = {')
    j = i + len('LINKS = ')
    depth = 0
    for k in range(j, len(s)):
        if s[k] == '{':
            depth += 1
        elif s[k] == '}':
            depth -= 1
            if depth == 0:
                break
    d = ast.literal_eval(s[j:k + 1])
    out = {}
    for nm, (A, B, kind, N, T) in d.items():
        N2 = [(q, kk, 1) if len(t) == 2 else (q, kk, t[2]) for t in N for (q, kk) in [t[:2]]]
        out[nm] = (A, B, N2, [tuple(t) for t in T])
    return out


def I(q):
    q = Fr(q)
    return iv.mpf(q.numerator) / q.denominator


def Ibox(q, r):
    c = I(q)
    return iv.mpf([c.a - I(r).b, c.b + I(r).b])


def pos(x):
    return x.a > 0


# ------------------------------------------------------------------ types (re-transcribed)
def types():
    S42L = parse_links(SRC['S42'])
    ARL = parse_links(SRC['ARCH'])
    L3L = parse_links(SRC['L3'])
    E1L = parse_links(SRC['E1'])
    pocket = {k: S42L[k] for k in ('L1', 'L6', 'L7', 'L8', 'L9', 'L10', 'L11')}

    def cells(fn, kind):
        out = []
        for line in open(fn):
            d = json.loads(line)
            if d.get('status') != 'ok':
                continue
            w = Fr(d.get('slab', '1'))
            if kind == 'arch':
                a0, b0 = Fr(d['a0']), Fr(d['b0'])
                out.append(((90 - a0 - w, 90 - a0), (b0, b0 + w)))
            else:
                t0, g0 = Fr(d['t0']), Fr(d['g0'])
                out.append(((t0, t0 + w), (g0, g0 + w)))
        return out
    archcells = cells(G4B + '/cert/arch_far_family_ok.jsonl', 'arch') + cells(G4B + '/cert/archbf_far_family_ok.jsonl', 'arch')
    l3cells = cells(G4B + '/cert/l3_far_family_ok.jsonl', 'l3') + cells(G4B + '/cert/l3bf_far_family_ok.jsonl', 'l3')
    T = {}
    # hub: square whose representative lies in (0,90) deg; blk: rep within 45 deg of `ref`; frm: rep within 45 of 0
    T['BURNS11'] = dict(links=S42L, hub={4: None}, blk={14: 4, 1: 4, 11: 4, 10: 4}, frm=[3, 6, 8, 9, 13, 16],
                        rel=[(14, 1), (1, 4), (14, 11), (11, 10), (4, 10)],
                        t1=lambda p: [p[4]], doms={'S4.2 Thm5.1': ([(Fr(45), Fr(58))], Fr(1, 10)), 'S4.2 Cor5.2': ([(Fr(10), Fr(80))], Fr(1, 10))})
    T['POCKET8'] = dict(links=pocket, hub={4: None}, blk={14: 4, 11: 4, 10: 4}, frm=[3, 9, 13, 16],
                        rel=[(14, 11), (11, 10), (4, 10)], t1=lambda p: [p[4]],
                        doms={'h-word w=0.15': ([(Fr(10), Fr(101, 2))], Fr(3, 20)), 'h-word w=0.1, phi4(Burns) in [10,50.5]': ([(Fr(10), Fr(101, 2))], Fr(1, 10)),
                              'h-word w=0.1, phi4(Burns) in [57,80]': ([(Fr(57), Fr(80))], Fr(1, 10))})
    T['ARCH'] = dict(links=ARL, hub={13: None, 14: None}, blk={15: 13, 16: 14}, frm=[9, 3, 1, 4, 10], rel=[(13, 15), (14, 16)],
                     t1=lambda p: [90 - p[13], p[14]],
                     doms={'g4b Thm A:': ([(Fr(35), Fr(39)), (Fr(35), Fr(39))], Fr(1, 10)),
                           'g4b Thm A-ext': ([(Fr(35), Fr(39)), (Fr(81, 2), Fr(165, 4))], Fr(1, 10)),
                           'g4b Thm A-far': ('cells', archcells, True, Fr(1, 10))})
    T['L3P'] = dict(links=L3L, hub={6: None, 5: None}, blk={0: 6, 1: 6, 2: 6, 3: 6, 4: 6}, frm=[8, 11, 13, 14, 16],
                    rel=[(6, 0), (6, 1), (6, 4), (1, 3), (3, 2)], t1=lambda p: [p[6], p[5]],
                    doms={'g4b Thm B:': ([(Fr(99, 2), Fr(199, 4)), (Fr(36), Fr(145, 4))], Fr(1, 10)),
                          'g4b Thm B-bis': ([(Fr(49), Fr(50)), (Fr(71, 2), Fr(73, 2))], Fr(1, 10)),
                          'g4b Thm B-far': ('cells', l3cells, False, Fr(1, 10))})
    T['E1OPEN'] = dict(links=E1L, hub={8: None, 7: None}, blk={0: 8, 3: 8, 4: 8, 5: 8, 13: 8},
                       frm=[1, 2, 6, 10, 11, 12, 14, 15, 16], rel=[(3, 8), (8, 0), (3, 13), (4, 8), (0, 5)],
                       t1=lambda p: [p[8], p[7], p[8] - 5 - p[7]],
                       doms={'S1.6 T_E1:': ([(Fr(10), Fr(80)), (Fr(5), Fr(90)), (Fr(0), Fr(10**6))], Fr(1, 50)),
                             'S1.6 T_E1 w=1/20': ([(Fr(10), Fr(80)), (Fr(5), Fr(90)), (Fr(0), Fr(10**6))], Fr(1, 20)),
                             'S1.6 T_E1 w=1/10': ([(Fr(10), Fr(80)), (Fr(5), Fr(90)), (Fr(0), Fr(10**6))], Fr(1, 10))})
    return T


def dom_of(T, name):
    for k, v in T['doms'].items():
        if name.startswith(k) or k in name:
            return k, v
    raise KeyError(name)


# ------------------------------------------------------------------ geometry
def d4_mat(g):
    """(swap, fx, fy) -> integer matrix M acting on z - c (c = centre)"""
    s, fx, fy = g
    M = [[0, 1], [1, 0]] if s else [[1, 0], [0, 1]]
    if fx:
        M = [[-M[0][0], -M[0][1]], M[1]]
    if fy:
        M = [M[0], [-M[1][0], -M[1][1]]]
    return M


def apply_g(X, L, g):
    M = d4_mat(g)
    det = M[0][0] * M[1][1] - M[0][1] * M[1][0]
    c = L / 2
    out = []
    for (x, y, t) in X:
        u, v = x - c, y - c
        out.append((c + M[0][0] * u + M[0][1] * v, c + M[1][0] * u + M[1][1] * v, t * det))
    return out


def reps(T, Xg, roles, r):
    """interval representatives (radians) of all word squares on the box of radius r: hubs in (0, pi/2),
    block squares within pi/4 of their reference, frame within pi/4 of 0.  k chosen by midpoints and then
    checked on the interval (the representative condition must hold on the whole box)."""
    ph = {}
    q4 = PI / 2
    for q in T['hub']:
        t = Ibox(Xg[roles[q]][2], r)
        k = math.floor(-float(mp.mpf(t.mid)) / (math.pi / 2))
        p = t + k * q4
        if not (p.a > 0 and p.b < q4.a):
            k += 1 if p.a <= 0 else -1
            p = t + k * q4
        ph[q] = p
    for q, ref in T['blk'].items():
        t = Ibox(Xg[roles[q]][2], r)
        k = round((float(mp.mpf(ph[ref].mid)) - float(mp.mpf(t.mid))) / (math.pi / 2))
        ph[q] = t + k * q4
    for q in T['frm']:
        t = Ibox(Xg[roles[q]][2], r)
        k = round(-float(mp.mpf(t.mid)) / (math.pi / 2))
        ph[q] = t + k * q4
    return ph


def verify(T, dom, Xg, roles, r):
    """returns (ok, details) for the chart box of radius r"""
    ph = reps(T, Xg, roles, r)
    Z = {q: (Ibox(Xg[roles[q]][0], r), Ibox(Xg[roles[q]][1], r)) for q in ph}
    deg = {q: ph[q] * 180 / PI for q in ph}
    det = {}
    t1 = T['t1'](deg)
    if dom[0] == 'cells':
        _, cells, srt, w = dom
        a, b = t1
        if srt and float(mp.mpf(a.mid)) > float(mp.mpf(b.mid)):
            a, b = b, a
        good = False
        order_ok = (not srt) or pos(b - a)
        for (i1, i2) in cells:
            if order_ok and pos(a - I(i1[0])) and pos(I(i1[1]) - a) and pos(b - I(i2[0])) and pos(I(i2[1]) - b):
                good = True
                det['cell'] = [str(i1[0]), str(i2[0])]
                break
        okT1 = good
    else:
        box, w = dom
        okT1 = all(pos(v - I(lo)) and pos(I(hi) - v) for v, (lo, hi) in zip(t1, box))
    wr = I(w) * PI / 180
    okT2 = all(pos(wr - abs(ph[B] - ph[A])) for (A, B) in T['rel'])
    okT3 = all(pos(wr - abs(ph[q])) for q in T['frm'])
    okT4 = True
    mins = {}
    for nm, (A, B, N, TT) in T['links'].items():
        dx, dy = Z[B][0] - Z[A][0], Z[B][1] - Z[A][1]
        a = ph[A] - ph[B]
        rho = (1 + abs(iv.cos(a)) + abs(iv.sin(a))) / 2
        m = []
        for (q, k) in TT:
            ang = ph[q] + k * PI / 2
            m.append(rho - abs(iv.cos(ang) * dx + iv.sin(ang) * dy))
        for (q, k, s) in N:
            ang = ph[q] + k * PI / 2
            m.append(s * (iv.cos(ang) * dx + iv.sin(ang) * dy) + rho)
        okl = all(pos(v) for v in m)
        okT4 = okT4 and okl
        mins[nm] = min(float(mp.mpf(v.a)) for v in m)
    det.update(T1=okT1, T2=okT2, T3=okT3, T4=okT4, cellmin=min(mins.values()))
    return okT1 and okT2 and okT3 and okT4, det


# ------------------------------------------------------------------ g4a M2-frame h-word (second formulation)
HROLE = {'X': 16, 'A1': 10, 'A2': 11, 'A3': 14, 'Y': 3, 'B': 4, 'Z': 9, 'W': 13}   # symmetry lemma (g4a tex)
KL = [('K1', 'X', 'A1', 'nA', 'frame'), ('K2', 'A1', 'A2', 'pp', 'u'), ('K3', 'A2', 'A3', 'pp', 'u'),
      ('K4', 'A3', 'Y', 'nA', 'u'), ('K5', 'B', 'A1', 'pp', 'v'), ('K6', 'Z', 'B', 'nB', 'v'), ('K7', 'Z', 'W', 'pp', 'frame')]


def verify_m2frame(Xg, L, roles, r, w, hubI):
    """sigma(x,y) = (L-y, L-x); h-word roles from the Burns-frame pocket roles; g4a's conditions T1-T4."""
    Xs = [(L - y, L - x, -t) for (x, y, t) in Xg]
    b_deg = None
    ph = {}
    # hub B: representative in (0, 90) deg
    tB = Ibox(Xs[roles[HROLE['B']]][2], r)
    k = math.floor(-float(mp.mpf(tB.mid)) / (math.pi / 2))
    pB = tB + k * PI / 2
    if pB.a <= 0:
        pB = pB + PI / 2
    ph['B'] = pB
    bmid = float(mp.mpf(pB.mid))
    for role in ('A1', 'A2', 'A3'):
        t = Ibox(Xs[roles[HROLE[role]]][2], r)
        kk = round((bmid - float(mp.mpf(t.mid))) / (math.pi / 2))
        ph[role] = t + kk * PI / 2
    for role in ('X', 'Y', 'Z', 'W'):
        t = Ibox(Xs[roles[HROLE[role]]][2], r)
        kk = round(-float(mp.mpf(t.mid)) / (math.pi / 2))
        ph[role] = t + kk * PI / 2
    z = {role: (Ibox(Xs[roles[HROLE[role]]][0], r), Ibox(Xs[roles[HROLE[role]]][1], r)) for role in HROLE}
    wr = I(w) * PI / 180
    hub = ph['B'] * 180 / PI
    okT1 = any(pos(hub - I(lo)) and pos(I(hi) - hub) for (lo, hi) in hubI)
    okT2 = all(pos(wr - abs(ph[a] - ph[b])) for a, b in (('A2', 'A3'), ('A1', 'A2'), ('B', 'A1')))
    okT3 = all(pos(wr - abs(ph[q])) for q in ('X', 'Y', 'Z', 'W'))
    okT4 = True
    bdeg = math.degrees(bmid)
    for (name, Ar, Br, kind, nomk) in KL:
        pA, pB2 = ph[Ar], ph[Br]
        rho = (1 + abs(iv.cos(pA - pB2)) + abs(iv.sin(pA - pB2))) / 2
        Dx, Dy = z[Br][0] - z[Ar][0], z[Br][1] - z[Ar][1]
        nom = {'frame': 0.0, 'u': bdeg, 'v': bdeg + 90.0}[nomk]

        def ax(p, nd):
            c = math.degrees(float(mp.mpf(p.mid)))
            return p + round((nd - c) / 90.0) * PI / 2
        nA, nB, tA, tB2 = ax(pA, nom), ax(pB2, nom), ax(pA, nom + 90), ax(pB2, nom + 90)
        if kind == 'pp':
            cand, trans = [nA, nB], [tA, tB2]
        elif kind == 'nA':
            cand, trans = [nA], [tA, nB, tB2]
        else:
            cand, trans = [nB], [tB2, nA, tA]
        dot = lambda t: iv.cos(t) * Dx + iv.sin(t) * Dy
        okT4 = okT4 and all(pos(rho - abs(dot(t))) for t in trans) and all(pos(dot(t) + rho) for t in cand)
    return okT1 and okT2 and okT3 and okT4, dict(T1=okT1, T2=okT2, T3=okT3, T4=okT4, hub_deg_M2=float(mp.mpf(hub.mid)))


# ------------------------------------------------------------------ S1.6 window lookup
S16CELLS = None


def s16_cell(T, Xg, roles, r):
    """the S1.6 certified cell containing (theta, phi7) on the whole box: near field [48,52]x[30.5,42.75] from
    cells_final.json (window, handover flag); far_pocket [35,48]x[30.5,min(42.75,theta-4)] (window 1/10, S1.6 RESULT
    table, EXTERN).  covered = the box lies in such a cell with window >= 1/50."""
    global S16CELLS
    if S16CELLS is None:
        S16CELLS = json.load(open(S16 + '/cells_final.json'))
    ph = reps(T, Xg, roles, r)
    th, p7 = ph[8] * 180 / PI, ph[7] * 180 / PI
    # union coverage: split the (theta, phi7) box at all cell boundaries inside it; every piece must lie in a cell
    # (closed cells; a piece between consecutive boundaries lies in the cell containing its midpoint)
    tl, th_ = th.a, th.b
    pl, ph_ = p7.a, p7.b
    hit = [c for c in S16CELLS if I(Fr(c['th'][0])).a <= th_ and I(Fr(c['th'][1])).b >= tl
           and I(Fr(c['p7'][0])).a <= ph_ and I(Fr(c['p7'][1])).b >= pl]
    if hit:
        tb = sorted(set([tl, th_] + [I(Fr(c['th'][k])).a for c in hit for k in (0, 1) if tl < I(Fr(c['th'][k])).a < th_]))
        pb = sorted(set([pl, ph_] + [I(Fr(c['p7'][k])).a for c in hit for k in (0, 1) if pl < I(Fr(c['p7'][k])).a < ph_]))
        used = []
        allin = True
        for i in range(len(tb) - 1):
            for j in range(len(pb) - 1):
                lo_t, hi_t, lo_p, hi_p = tb[i], tb[i + 1], pb[j], pb[j + 1]
                found = None
                for c in hit:
                    if (I(Fr(c['th'][0])).b <= lo_t and hi_t <= I(Fr(c['th'][1])).a and
                            I(Fr(c['p7'][0])).b <= lo_p and hi_p <= I(Fr(c['p7'][1])).a):
                        found = c
                        break
                if found is None:
                    allin = False
                else:
                    used.append(found)
        if allin and used:
            wmin = min(Fr(c['w']) for c in used)
            return dict(covered=wmin >= Fr(1, 50), region='near', cells=sorted(set(c['cell'] for c in used)), w_min=str(wmin),
                        handover=any(c['handover'] for c in used), all_handover=all(c['handover'] for c in used),
                        models=sorted(set(c['model'] for c in used)))
    if pos(th - 35) and pos(48 - th) and pos(p7 - I(Fr(61, 2))) and pos(I(Fr(171, 4)) - p7) and pos(th - 4 - p7):
        return dict(covered=True, region='far_pocket [35,48]x[30.5,min(42.75,t-4)]', w='1/10', handover=False)
    return dict(covered=False, region='none', th=float(mp.mpf(th.mid)), p7=float(mp.mpf(p7.mid)))


# ------------------------------------------------------------------ E1 chart distance
CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]


def e1_exact():
    e = json.load(open(ME + '/data/e1_exact.json'))
    a, b = [Fr(s) for s in e['t0_isolating_interval']]
    t0 = iv.mpf([I(a).a, I(b).b])
    ev = lambda cs: sum((I(Fr(c)) * t0 ** k for k, c in enumerate(cs)), iv.mpf(0))
    out = {}
    for s in e['squares']:
        c, sn = ev(s['cos']), ev(s['sin'])
        # angle: atan(sn/c) for c > 0 (E1 frame angles are in (-pi/2, pi/2) mod pi/2 representative irrelevant)
        th = iv.atan2(sn, c)
        out[int(s['i'])] = (ev(s['x']), ev(s['y']), th)
    return out


def e1_delta_iv(X, L, E):
    best_up, lower = None, None
    for g in [(s, fx, fy) for s in (0, 1) for fx in (0, 1) for fy in (0, 1)]:
        Xg = apply_g(X, L, g)
        lo_g, up_g, used = 0.0, 0.0, set()
        for i in CORE:
            ex, ey, et = E[i]
            cand = []
            for j, (x, y, t) in enumerate(Xg):
                dx, dy = abs(I(x) - ex), abs(I(y) - ey)
                d = I(t) - et
                kk = round(-float(mp.mpf(d.mid)) / (math.pi / 2))
                dts = [abs(d + k * PI / 2) for k in (kk - 1, kk, kk + 1)]
                lo = max(float(mp.mpf(dx.a)), float(mp.mpf(dy.a)), min(float(mp.mpf(v.a)) for v in dts))
                hi = max(float(mp.mpf(dx.b)), float(mp.mpf(dy.b)), float(mp.mpf(dts[1].b)))
                cand.append((lo, hi, j))
            cand.sort()
            lo_g = max(lo_g, cand[0][0])
            if cand[0][2] in used:
                up_g = 99.0
            used.add(cand[0][2])
            up_g = max(up_g, cand[0][1])
        lower = lo_g if lower is None else min(lower, lo_g)
        best_up = up_g if best_up is None else min(best_up, up_g)
    return best_up, lower


def load_data():
    pol = {}
    for line in open(ME + '/data/polished_0_235.jsonl'):
        d = json.loads(line)
        pol[d['idx']] = d
    flt = [json.loads(l) for l in open(ME + '/data/atlas_configs.jsonl')]
    return pol, flt


def data_for(rec, pol, flt):
    if rec['data'] == 'polished':
        d = pol[rec['idx']]
        return [tuple(Fr(s) for s in row) for row in d['X']], Fr(d['L'])
    f = flt[rec['idx']]
    return [(Fr(p[0]), Fr(p[1]), Fr(p[2])) for p in f['P']], Fr(f['L'])


if __name__ == '__main__':
    t0 = time.process_time()
    T = types()
    M = json.load(open(ME + '/runs/member_arb.json'))
    pol, flt = load_data()
    E = e1_exact()
    nc_mode = '--nc' in sys.argv
    allok = True
    out = []
    n_claims = n_ok = 0
    for rec in M['records']:
        X, L = data_for(rec, pol, flt)
        assert flt[rec['idx']]['key'] == rec['key']
        rr = dict(idx=rec['idx'], level=rec['level'], key=rec['key'], checks=[])
        for e in rec['emb']:
            t = T[e['type']]
            dn, dom = dom_of(t, e['domain'])
            roles = {int(k): v for k, v in e['roles'].items()}
            Xg = apply_g(X, L, tuple(e['g']))
            for rname, rv in (('r0', Fr(rec['r0']).limit_denominator(10**15)), ('r_cert', Fr(e['r_cert']) if e['r_cert'] else None)):
                if rv is None:
                    continue
                n_claims += 1
                ok, det = verify(t, dom, Xg, roles, rv)
                extra = {}
                if e['type'] == 'E1OPEN':
                    extra = dict(s16=s16_cell(t, Xg, roles, rv))
                    wcell = Fr(extra['s16'].get('w_min', extra['s16'].get('w', '0')))
                    extra['s16']['window_claimed'] = str(dom[1])
                    ok = ok and extra['s16']['covered'] and wcell >= dom[1]
                if e['type'] == 'POCKET8':
                    wv = Fr(3, 20) if 'w=0.15' in e['domain'] else Fr(1, 10)
                    hubI = [(Fr(79, 2), Fr(80))] if '[10,50.5]' in e['domain'] else [(Fr(10), Fr(33))]
                    ok2, det2 = verify_m2frame(Xg, L, roles, rv, wv, hubI)
                    extra = dict(m2frame_ok=ok2, m2=det2)
                    ok = ok and ok2
                n_ok += ok
                allok = allok and ok
                rr['checks'].append(dict(type=e['type'], domain=e['domain'], radius=rname, r=str(rv), ok=ok, det=det, **extra))
        du, dl = e1_delta_iv(X, L, E)
        rr['e1_delta_up'], rr['e1_delta_lo'] = du, dl
        agree = (abs(du - rec['e1_delta_up']) <= 1e-9 + 1e-6 * du) if du < 1 else True
        rr['e1_delta_agree'] = agree
        allok = allok and agree
        out.append(rr)
        print('%3d %s %-9s claims %d ok %d  delta [%.4g, %.4g] agree %s' % (rec['idx'], rec['level'], rec['data'], len(rr['checks']),
              sum(c['ok'] for c in rr['checks']), dl, du, agree), flush=True)
    json.dump(dict(records=out, n_claims=n_claims, n_ok=n_ok, all_ok=allok, cpu_s=time.process_time() - t0),
              open(ME + '/runs/member_iv.json', 'w'), indent=0)
    print('CLAIMS', n_claims, 'VERIFIED', n_ok, 'ALL', 'VERIFIED' if allok else 'NOT VERIFIED', 'cpu %.1f' % (time.process_time() - t0))
    sys.exit(0 if allok else 1)
