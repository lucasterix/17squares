"""SEMI-Burns pocket-tube cell builder + solver (primary path; g10 producer).
Chart (spec): reference Burns F2 (exact rationals), pocket K, block Bk; unit vectors u=(c14,s14), v=(-s14,c14) of the
F2 square-14 angle (exact rationals from burns_F2_exact.json).
Cell = (beta slab [b0,b1] (rad, rational), s14 piece [a14,b14] along u, s4 piece [a4,b4] along v, s16 piece [a16,b16] along x).
Box for the cell: q=14: d in {s u + t v : s in [a14-rp, b14+rp], t in [-rp, rp]} -> axis-aligned bounding box (exact);
q=4: d in {s v + t u : s in [a4-rp, b4+rp], t in [-rp, rp]}; q=16: dx in [a16-rp, b16+rp], dy in [-rp, rp];
others |dx|,|dy| <= rp. Angles: block q: phi0_q + [b0 - ra - pad, b1 + ra + pad]; frame: phi0_q + [-ra-pad, ra+pad],
where pad >= |theta_q^ref - phi0_q| is verified by the cover checker (phi0 = g10 Pythagorean snap of theta_ref)."""
import sys, os, json, math, time, resource, hashlib
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + '/../g10src'); sys.path.insert(0, HERE)
import assemble, window_chain as wc
assemble.Node.PARVER = 2
ROOT = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
F2 = ROOT + '/phase2/E/le4-atlas-exact/data/burns_F2_exact.json'
U_hi = F(6516737830346070288263373431971037812025159, 1393796574908163946345982392040522594123776)
POCKET = [3, 14, 11, 10, 16, 13, 9, 4]
BLOCK = [14, 11, 10, 4]
DEG = F(314159265358979, 18000000000000000)
PAD = F(1, 10 ** 9)


def deg(v):
    return F(v) * DEG


def load_ref():
    d = json.load(open(F2))
    sq = [dict(x=F(s['x']), y=F(s['y']), c=F(s['cos']), s=F(s['sin'])) for s in d['squares']]
    return F(d['L']), sq


LREF, REF = load_ref()
U_VEC = (REF[14]['c'], REF[14]['s']); V_VEC = (-REF[14]['s'], REF[14]['c'])


def base_cfg():
    fl = [(float(r['x']), float(r['y']), math.atan2(float(r['s']), float(r['c']))) for r in REF]
    return assemble.Config('F2pocket', [fl[q] for q in POCKET], float(LREF))


CFG0 = base_cfg()


def para_bbox(s_lo, s_hi, t_lo, t_hi, a, b):
    """axis bbox of {s a + t b}"""
    xs = [s * a[0] + t * b[0] for s in (s_lo, s_hi) for t in (t_lo, t_hi)]
    ys = [s * a[1] + t * b[1] for s in (s_lo, s_hi) for t in (t_lo, t_hi)]
    return min(xs), max(xs), min(ys), max(ys)


def cell_box(rp, ra, beta, s14, s4, s16):
    rp, ra = F(rp), F(ra)
    n = len(POCKET)
    Xc, Yc, rx, ry, elo, ehi = [], [], [], [], [], []
    for t, q in enumerate(POCKET):
        if q == 14:
            x0, x1, y0, y1 = para_bbox(F(s14[0]) - rp, F(s14[1]) + rp, -rp, rp, U_VEC, V_VEC)
        elif q == 4:
            x0, x1, y0, y1 = para_bbox(F(s4[0]) - rp, F(s4[1]) + rp, -rp, rp, V_VEC, U_VEC)
        elif q == 16:
            x0, x1, y0, y1 = F(s16[0]) - rp, F(s16[1]) + rp, -rp, rp
        else:
            x0, x1, y0, y1 = -rp, rp, -rp, rp
        Xc.append(REF[q]['x'] + (x0 + x1) / 2); rx.append((x1 - x0) / 2)
        Yc.append(REF[q]['y'] + (y0 + y1) / 2); ry.append((y1 - y0) / 2)
        b0, b1 = (F(beta[0]), F(beta[1])) if q in BLOCK else (F(0), F(0))
        elo.append(b0 - ra - PAD); ehi.append(b1 + ra + PAD)
    c2 = assemble.Config.__new__(assemble.Config)
    c2.__dict__.update(CFG0.__dict__)
    c2.X = Xc; c2.Y = Yc
    return (c2, rx, ry, elo, ehi)


def solve_cell(box, target=U_hi, budget=60, rounds=8, max_nodes=150):
    bud = wc.Budget(budget)
    c0 = resource.getrusage(resource.RUSAGE_SELF).ru_utime
    err = None
    try:
        cert = wc.solve(box[0], box, target, bud, rounds=rounds, max_nodes=max_nodes)
    except Exception as e:  # numerical LP trouble -> treated as NOT closed
        cert = None; err = repr(e)[:120]
    cpu = resource.getrusage(resource.RUSAGE_SELF).ru_utime - c0
    return cert, dict(ok=cert is not None, evals=bud.evals, closed=bud.closed, cpu=round(cpu, 2), err=err,
                      min_open=None if bud.min_open is None else float(bud.min_open - target))


def run_cells(cells, rp, ra, target, budget, outjsonl, certdir, tag):
    os.makedirs(certdir, exist_ok=True)
    with open(outjsonl, 'a') as out:
        for cid, (beta, s14, s4, s16) in cells:
            box = cell_box(rp, ra, beta, s14, s4, s16)
            cert, st = solve_cell(box, target, budget)
            st.update(tag=tag, cid=cid, rp=str(rp), ra=str(ra), beta=[str(v) for v in beta], s14=[str(v) for v in s14],
                      s4=[str(v) for v in s4], s16=[str(v) for v in s16], target=str(target))
            if cert is not None:
                fn = os.path.join(certdir, '%s_%s.json' % (tag, cid))
                s = json.dumps(cert); open(fn, 'w').write(s)
                st['cert'] = fn; st['sha'] = hashlib.sha256(s.encode()).hexdigest()[:16]
            out.write(json.dumps(st) + '\n'); out.flush()
            print(json.dumps({k: st[k] for k in ('cid', 'ok', 'evals', 'cpu', 'min_open', 'err')}), flush=True)


if __name__ == '__main__':
    # quick experiments: tile.py EXP  (see code)
    exp = sys.argv[1]
    Z = (F(0), F(0))
    tgt = U_hi
    if exp == 'x1':
        rp, ra = F(1, 20), deg(1)
        cells = [('b-05_0', ((deg('-0.5'), deg(0)), Z, Z, Z)), ('b0_05', ((deg(0), deg('0.5')), Z, Z, Z)),
                 ('b-4_-35', ((deg(-4), deg('-3.5')), Z, Z, Z)), ('b05_075', ((deg('0.5'), deg('0.75')), Z, Z, Z)),
                 ('s14lo', ((deg(0), deg(0)), (F(-15, 100), F(-15, 100)), Z, Z)),
                 ('s4lo', ((deg(0), deg(0)), Z, (F(-26, 100), F(-26, 100)), Z)),
                 ('s16lo', ((deg(0), deg(0)), Z, Z, (F(-8, 100), F(-8, 100)))),
                 ('s14p', ((deg(0), deg(0)), (F(-5, 100), F(0)), Z, Z)),
                 ('s4p', ((deg(0), deg(0)), Z, (F(-5, 100), F(0)), Z)),
                 ('allo', ((deg(0), deg(0)), (F(-15, 100), F(-15, 100)), (F(-26, 100), F(-26, 100)), (F(-8, 100), F(-8, 100))))]
        run_cells(cells, rp, ra, tgt, 60, HERE + '/../runs/tile_x1.jsonl', HERE + '/../certs/x1', 'x1')
    elif exp == 'x3':
        T5 = F(4675540093604551, 10**15)
        rp, ra = F(1, 20), deg(1)
        cells = [('b-1_0', ((deg(-1), deg(0)), Z, Z, Z)),
                 ('b-6_-5', ((deg(-6), deg(-5)), Z, Z, Z)), ('b-8_-7', ((deg(-8), deg(-7)), Z, Z, Z)),
                 ('b-95_-9', ((deg('-9.5'), deg(-9)), Z, Z, Z)),
                 ('s14_01', ((deg(0), deg(0)), (F(-15, 100), F(-5, 100)), Z, Z)),
                 ('s4_01', ((deg(0), deg(0)), Z, (F(-26, 100), F(-16, 100)), Z)),
                 ('s16_full', ((deg(0), deg(0)), Z, Z, (F(-8, 100), F(5, 100)))),
                 ('b0_025', ((deg(0), deg('0.25')), Z, Z, Z)),
                 ('corner', ((deg('-0.5'), deg(0)), (F(-15, 100), F(-10, 100)), (F(-26, 100), F(-21, 100)), (F(-8, 100), F(-3, 100))))]
        run_cells(cells, rp, ra, T5, 60, HERE + '/../runs/tile_x3.jsonl', HERE + '/../certs/x3', 'x3')
        run_cells([('b0_05_ra075', ((deg(0), deg('0.5')), Z, Z, Z))], rp, deg('0.75'), T5, 60, HERE + '/../runs/tile_x3.jsonl', HERE + '/../certs/x3', 'x3')
    elif exp == 'x4':
        T5 = F(4675540093604551, 10**15)
        # wider radii probes: ra=1.5 deg on beta<0 slabs; rp=0.075 at ra=1
        cells = [('ra15_b-1_-05', ((deg(-1), deg('-0.5')), Z, Z, Z)), ('ra15_b-2_-15', ((deg(-2), deg('-1.5')), Z, Z, Z)),
                 ('ra15_b-35_-3', ((deg('-3.5'), deg(-3)), Z, Z, Z))]
        run_cells(cells, F(1, 20), deg('1.5'), T5, 30, HERE + '/../runs/tile_x4.jsonl', HERE + '/../certs/x4', 'x4a')
        cells = [('rp075_b-1_0', ((deg(-1), deg(0)), Z, Z, Z)), ('rp075_b0_025', ((deg(0), deg('0.25')), Z, Z, Z)),
                 ('rp075_corner', ((deg('-0.5'), deg(0)), (F(-15, 100), F(-10, 100)), (F(-26, 100), F(-21, 100)), (F(-8, 100), F(-3, 100)))),
                 ('rp075_b-35_-3', ((deg('-3.5'), deg(-3)), Z, Z, Z))]
        run_cells(cells, F(3, 40), deg(1), T5, 30, HERE + '/../runs/tile_x4.jsonl', HERE + '/../certs/x4', 'x4b')
    elif exp == 'ncp':
        # producer non-vacuity: Burns F2's own pocket (a genuine 8-packing, side L_R = 4677648294974493/1e15) lies in the
        # beta=0, no-slide cell; with target L_R + 1e-4 the producer must NOT close it.
        LR = F(4677648294974493, 10**15)
        run_cells([('ncp_burns', ((deg(0), deg(0)), Z, Z, Z))], F(1, 20), deg(1), LR + F(1, 10**4), 40,
                  HERE + '/../runs/ncp.jsonl', HERE + '/../certs/ncp', 'ncp')
        # and just below L_R (target L_R - 1e-4, i.e. still above U+1e-5): should close
        run_cells([('ncp_below', ((deg(0), deg(0)), Z, Z, Z))], F(1, 20), deg(1), LR - F(1, 10**4), 40,
                  HERE + '/../runs/ncp.jsonl', HERE + '/../certs/ncp', 'ncp')
    elif exp == 'x5':
        T5 = F(4675540093604551, 10**15)
        c4 = [('v4_corner_b-05_0', ((deg('-0.5'), deg(0)), (F(-127, 1000), F(-100, 1000)), (F(-230, 1000), F(-200, 1000)), (F(-54, 1000), F(-30, 1000)))),
              ('v4_corner_b0_025', ((deg(0), deg('0.25')), (F(-127, 1000), F(-100, 1000)), (F(-230, 1000), F(-200, 1000)), (F(-54, 1000), F(-30, 1000)))),
              ('v4_hi_b0_025', ((deg(0), deg('0.25')), (F(0), F(21, 1000)), (F(-30, 1000), F(0)), (F(0), F(16, 1000))))]
        run_cells(c4, F(3, 40), deg(1), T5, 30, HERE + '/../runs/tile_x5.jsonl', HERE + '/../certs/x5', 'x5a')
        c5 = [('v5_corner_b-1_-05', ((deg(-1), deg('-0.5')), (F(-15, 100), F(-10, 100)), (F(-26, 100), F(-21, 100)), (F(-8, 100), F(-15, 1000)))),
              ('v5_hi_b-1_-05', ((deg(-1), deg('-0.5')), (F(0), F(5, 100)), (F(0), F(5, 100)), (F(-15, 1000), F(5, 100))))]
        run_cells(c5, F(1, 20), deg('1.5'), T5, 30, HERE + '/../runs/tile_x5.jsonl', HERE + '/../certs/x5', 'x5b')
        c6 = [('ra2_b-15_-1', ((deg('-1.5'), deg(-1)), Z, Z, Z)), ('ra2_b-35_-3', ((deg('-3.5'), deg(-3)), Z, Z, Z))]
        run_cells(c6, F(1, 20), deg(2), T5, 30, HERE + '/../runs/tile_x5.jsonl', HERE + '/../certs/x5', 'x5c')
    elif exp == 'x6':
        T5 = F(4675540093604551, 10**15)
        fam = dict(s14=(F(-13, 100), F(3, 100)), s4=(F(-235, 1000), F(1, 100)), s16=(F(-6, 100), F(2, 100)))
        cells = [('ra3_b-3_-25', ((deg(-3), deg('-2.5')), Z, Z, Z)), ('ra3_b-25_-2', ((deg('-2.5'), deg(-2)), Z, Z, Z)),
                 ('ra3_b-3_-25_corner', ((deg(-3), deg('-2.5')), (F(-13, 100), F(-9, 100)), (F(-235, 1000), F(-186, 1000)), (F(-6, 100), F(-2, 100)))),
                 ('ra3_b-25_-2_hi', ((deg('-2.5'), deg(-2)), (F(-1, 100), F(3, 100)), (F(-39, 1000), F(1, 100)), (F(-2, 100), F(2, 100))))]
        run_cells(cells, F(1, 20), deg(3), T5, 20, HERE + '/../runs/tile_x6.jsonl', HERE + '/../certs/x6', 'x6')
    elif exp == 'x7':
        T5 = F(4675540093604551, 10**15)
        rp = F(3, 50)
        cA = [('A6_corner_b0_025', ((deg(0), deg('0.25')), (F(-15, 100), F(-10, 100)), (F(-26, 100), F(-208, 1000)), (F(-8, 100), F(-15, 1000)))),
              ('A6_hi_b0_025', ((deg(0), deg('0.25')), (F(0), F(5, 100)), (F(0), F(5, 100)), (F(-15, 1000), F(5, 100)))),
              ('A6_mid_b-1_0', ((deg(-1), deg(0)), (F(-5, 100), F(0)), (F(-103, 1000), F(-52, 1000)), (F(-15, 1000), F(5, 100))))]
        run_cells(cA, rp, deg(1), T5, 20, HERE + '/../runs/tile_x7.jsonl', HERE + '/../certs/x7', 'x7a')
        cC = [('C6_corner_b-15_-1', ((deg('-1.5'), deg(-1)), (F(-13, 100), F(-9, 100)), (F(-235, 1000), F(-186, 1000)), (F(-6, 100), F(-2, 100))))]
        run_cells(cC, rp, deg(2), T5, 20, HERE + '/../runs/tile_x7.jsonl', HERE + '/../certs/x7', 'x7c')
    elif exp == 'x8':
        T5 = F(4675540093604551, 10**15)
        rp = F(3, 50)
        c = [('A6_corner_b-05_-025', ((deg('-0.5'), deg('-0.25')), (F(-13, 100), F(-9, 100)), (F(-235, 1000), F(-186, 1000)), (F(-6, 100), F(-2, 100)))),
             ('A6_hi_b-05_-025', ((deg('-0.5'), deg('-0.25')), (F(-1, 100), F(3, 100)), (F(-39, 1000), F(1, 100)), (F(-2, 100), F(2, 100))))]
        run_cells(c, rp, deg(1), T5, 20, HERE + '/../runs/tile_x8.jsonl', HERE + '/../certs/x8', 'x8')
    elif exp == 'x2':
        cells = [('ra15', ((deg(0), deg(0)), Z, Z, Z)), ]
        run_cells(cells, F(1, 20), deg('1.5'), tgt, 60, HERE + '/../runs/tile_x2.jsonl', HERE + '/../certs/x2', 'x2a')
        run_cells([('ra2', ((deg(0), deg(0)), Z, Z, Z))], F(3, 100), deg(2), tgt, 60, HERE + '/../runs/tile_x2.jsonl', HERE + '/../certs/x2', 'x2b')
        run_cells([('m1e5', ((deg(0), deg(0)), Z, Z, Z))], F(1, 20), deg(1), F(4675540093604551, 10**15), 60, HERE + '/../runs/tile_x2.jsonl', HERE + '/../certs/x2', 'x2c')
