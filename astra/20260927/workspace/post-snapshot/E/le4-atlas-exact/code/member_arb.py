"""PRIMARY exact membership check (python-flint arb, 256 bits, outward rounded).
For every atlas variant and every embedding (type, D4 element g, roles) found by scan_float.py whose float slack is
positive in some certified domain, verify with interval arithmetic that the whole chart box
   B(x0, r) = { |x - x0|, |y - y0| <= r (length), |theta - theta0| <= r (rad) }  (all squares of the word)
lies in the domain's type: (T1) T1-coordinates inside the domain (box or listed 1-deg cell), (T2) |phi_B - phi_A| <= w,
(T3) |phi_q| <= w, (T4) open cells (|m.D| < rho, n.D > -rho).  x0 = polished data (exact rationals; polish.py) when the
polish converged, else the float representative.  Checked at r0 = max(1e-9, 1.01*disp) (covers x_pol, the float
representative and the exactly feasible scaled packing) and at the certified radius r_cert (bisection, floor to 2
significant digits, then verified).  Also the SEMI-E1/LOCAL-E1 chart distance delta (exact upper bound for E1
variants, exact lower bound > 17/500 certificate for all other variants).
Output runs/member_arb.json.  Exit 0 iff every float-inside embedding verified at r0."""
import sys, json, math, time
from fractions import Fraction as Fr
import numpy as np
from flint import arb, fmpq, ctx

sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact/code')
from lib import ME, make_types, load_atlas, reps_for, d4_float, D4

ctx.prec = 256
PI = arb.pi()
D2R = PI / 180


def A(q):
    q = Fr(q)
    return arb(fmpq(q.numerator, q.denominator))


def ball(c, r):
    return arb.union(c - r, c + r)


def load_x0():
    pol = {}
    for line in open(ME + '/data/polished_0_235.jsonl'):
        d = json.loads(line)
        pol[d['idx']] = d
    rec = {r['idx']: r for r in json.load(open(ME + '/runs/polish_0_235.json'))['records']}
    return pol, rec


def exact_g(X, L, g):
    """X list of (x,y,th) Fractions -> D4 image (exact rationals)"""
    s, fx, fy = g
    out = []
    for (x, y, t) in X:
        if s:
            x, y = y, x
        if fx:
            x = L - x
        if fy:
            y = L - y
        if (s + fx + fy) % 2 == 1:
            t = -t
        out.append((x, y, t))
    return out


def check_emb(T, dom, Xg, roles, kq, r):
    """arb verification over the chart box of radius r (Fraction). Returns (ok, slacks dict of float lower bounds)"""
    rr = A(r)
    ph = {}
    Z = {}
    for q in T['squares']:
        x, y, t = Xg[roles[q]]
        ph[q] = ball(A(t), rr) + kq[q] * PI / 2
        Z[q] = (ball(A(x), rr), ball(A(y), rr))
    phd = {q: ph[q] / D2R for q in ph}
    w = A(Fr(dom['w']).limit_denominator(1000)) * D2R
    sl = {}
    oks = []
    # T1
    t1 = T['t1'](phd)
    if 'box' in dom:
        vals = []
        for k, (lo, hi) in dom['box'].items():
            lo_a, hi_a = A(Fr(lo).limit_denominator(1000)), A(Fr(hi).limit_denominator(1000))
            vals += [t1[k] - lo_a, hi_a - t1[k]]
    else:
        keys = list(t1)
        a, b = t1[keys[0]], t1[keys[1]]
        mid_a, mid_b = float(a.mid()), float(b.mid())
        if dom.get('sorted') and mid_a > mid_b:
            a, b = b, a
            mid_a, mid_b = mid_b, mid_a
        cell = None
        for (i1, i2) in dom['cells']:
            if i1[0] < mid_a < i1[1] and i2[0] < mid_b < i2[1]:
                cell = (i1, i2)
                break
        if cell is None:
            return False, {'T1': -1.0}
        vals = [a - A(Fr(cell[0][0]).limit_denominator(1000)), A(Fr(cell[0][1]).limit_denominator(1000)) - a,
                b - A(Fr(cell[1][0]).limit_denominator(1000)), A(Fr(cell[1][1]).limit_denominator(1000)) - b]
        if dom.get('sorted'):
            vals.append(b - a)   # the order used for the sorted pair holds on the whole box
        sl['cell'] = [list(cell[0]), list(cell[1])]
    oks.append(all(v > 0 for v in vals)); sl['T1_deg'] = min(float(v.lower()) for v in vals)
    vals = [w - abs(ph[B] - ph[A_]) for (A_, B) in T['rel']]
    oks.append(all(v > 0 for v in vals)); sl['T2_deg'] = min(float((v / D2R).lower()) for v in vals) if vals else 9.0
    vals = [w - abs(ph[q]) for q in T['frame']]
    oks.append(all(v > 0 for v in vals)); sl['T3_deg'] = min(float((v / D2R).lower()) for v in vals)
    cm = {}
    for nm, (A_, B, N, TT) in T['links'].items():
        Dx, Dy = Z[B][0] - Z[A_][0], Z[B][1] - Z[A_][1]
        dd = ph[A_] - ph[B]
        rho = (1 + abs(dd.cos()) + abs(dd.sin())) / 2
        vv = []
        for (q, k) in TT:
            a = ph[q] + k * PI / 2
            vv.append(rho - abs(a.cos() * Dx + a.sin() * Dy))
        for (q, k, s) in N:
            a = ph[q] + k * PI / 2
            vv.append(s * (a.cos() * Dx + a.sin() * Dy) + rho)
        oks.append(all(v > 0 for v in vv))
        cm[nm] = min(float(v.lower()) for v in vv)
    sl['T4_len'] = min(cm.values())
    sl['T4_binding'] = min(cm, key=cm.get)
    return all(oks), sl


# ------------------------------------------------------------------ E1 chart distance (SEMI-E1 / LOCAL-E1)
CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]


def e1_core():
    e = json.load(open(ME + '/data/e1_exact.json'))
    a, b = [Fr(s) for s in e['t0_isolating_interval']]
    t0 = arb.union(A(a), A(b))
    def ev(coefs):
        v = arb(0)
        for c in reversed(coefs):
            v = v * t0 + A(Fr(c))
        return v
    out = {}
    for s in e['squares']:
        i = int(s['i'])
        x, y, c, sn = ev(s['x']), ev(s['y']), ev(s['cos']), ev(s['sin'])
        th = arb.atan2(sn, c)
        out[i] = (x, y, th)
    Lu = [Fr(s) for s in e['U_isolating_interval']]
    return out, arb.union(A(Lu[0]), A(Lu[1]))


def angdist_mod90(a, b):
    """(lower, upper) float bounds of |a - b| modulo pi/2 = min_k |a - b + k pi/2| (a, b arb, radians)"""
    d = a - b
    k0 = round(-float(d.mid()) / float((PI / 2).mid()))
    cands = [abs(d + k * PI / 2) for k in (k0 - 1, k0, k0 + 1)]
    return min(float(c.lower()) for c in cands), float(cands[1].upper())


def e1_delta(X, L, E1c):
    """SEMI-E1/LOCAL-E1 chart distance delta(P) = min_{g,pi} max_{i in core} max(|dx|,|dy|,|dtheta|_{pi/2}).
    Returns (upper bound via the float-nearest injective labelling, its g, rigorous lower bound
    min_g max_i min_j dist_lower(gQ_j, E1_i))."""
    best_up, best_g, lower_all = None, None, None
    for g in D4:
        Xg = exact_g(X, Fr(L), g)
        lo_g, up_g, used = 0.0, 0.0, set()
        for i in CORE:
            ex, ey, et = E1c[i]
            dl = []
            for j, (x, y, t) in enumerate(Xg):
                dx, dy = abs(A(x) - ex), abs(A(y) - ey)
                tl, tu = angdist_mod90(A(t), et)
                lo = max(float(dx.lower()), float(dy.lower()), tl)
                hi = max(float(dx.upper()), float(dy.upper()), tu)
                dl.append((lo, hi, j))
            dl.sort()
            lo_g = max(lo_g, dl[0][0])
            if dl[0][2] in used:
                up_g = 99.0
            used.add(dl[0][2])
            up_g = max(up_g, dl[0][1])
        lower_all = lo_g if lower_all is None else min(lower_all, lo_g)
        if best_up is None or up_g < best_up:
            best_up, best_g = up_g, g
    return best_up, best_g, lower_all


_S16 = None


def s16_window_float(th, p7, margin=0.02):
    """FLOAT lookup of S1.6's certified window W* near (theta, phi7) (degrees): min window over the near-field cells
    of S1/s16-e1open/cells_final.json meeting the square [th +- margin] x [p7 +- margin]; far_pocket region
    [35,48] x [30.5, min(42.75, th-4)] has window 1/10 (S1.6 RESULT); 0 elsewhere.  Only selects which windows are
    claimed; the checker verifies the cell coverage and window exactly."""
    global _S16
    if _S16 is None:
        _S16 = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s16-e1open/cells_final.json'))
    ws = [Fr(c['w']) for c in _S16 if float(Fr(c['th'][0])) <= th + margin and float(Fr(c['th'][1])) >= th - margin
          and float(Fr(c['p7'][0])) <= p7 + margin and float(Fr(c['p7'][1])) >= p7 - margin]
    if ws:
        return min(ws)
    if 35 < th < 48 and 30.5 < p7 < min(42.75, th - 4):
        return Fr(1, 10)
    return Fr(0)


def r_cert_search(T, dom, Xg, roles, kq, r0):
    lo, hi = float(r0), 0.05
    if not check_emb(T, dom, Xg, roles, kq, Fr(hi).limit_denominator(10**12))[0]:
        for _ in range(30):
            mid = math.sqrt(lo * hi) if lo > 0 else hi / 2
            if check_emb(T, dom, Xg, roles, kq, Fr(mid).limit_denominator(10**15))[0]:
                lo = mid
            else:
                hi = mid
            if hi / lo < 1.02:
                break
    else:
        lo = hi
    # floor to 2 significant digits and verify
    e = math.floor(math.log10(lo))
    rc = Fr(math.floor(lo / 10 ** e * 10), 10) * Fr(10) ** e
    ok, sl = check_emb(T, dom, Xg, roles, kq, rc)
    return (rc if ok else None), sl


if __name__ == '__main__':
    t0 = time.process_time()
    T = make_types()
    S = json.load(open(ME + '/runs/scan_float.json'))
    atlas = load_atlas()
    pol, rec = load_x0()
    E1c, Uarb = e1_core()
    out = []
    allok = True
    for idx, v in enumerate(S['variants']):
        a = atlas[idx]
        assert a['key'] == v['key']
        r = rec[idx]
        if r['converged'] and r['feas_pol']:
            X = [tuple(Fr(s) for s in row) for row in pol[idx]['X']]
            Lq = Fr(pol[idx]['L'])
            src = 'polished'
            r0 = Fr(max(1e-9, 1.01 * r['disp'])).limit_denominator(10**15)
        else:
            X = [(Fr(float(a['P'][i, 0])), Fr(float(a['P'][i, 1])), Fr(float(a['P'][i, 2]))) for i in range(17)]
            Lq = Fr(float(a['L']))
            src = 'float_rep'
            r0 = Fr(1, 10**8)
        vrec = dict(idx=idx, level=v['level'], key=v['key'], id0=v['id0'], data=src, r0=float(r0), emb=[])
        for e in v['emb']:
            t = T[e['type']]
            roles = {int(k): val for k, val in e['roles'].items()}
            g = tuple(e['g'])
            Xg = exact_g(X, Lq, g)
            Pg = d4_float(a['P'], a['L'], g)
            phf = reps_for(t, Pg, roles)
            kq = {q: int(round((phf[q] - math.degrees(float(Xg[roles[q]][2]))) / 90.0)) for q in t['squares']}
            for di, dom in enumerate(t['domains']):
                fl = e['domains'][di]
                if not fl['inside']:
                    continue
                if e['type'] == 'E1OPEN' and Fr(dom['w']).limit_denominator(1000) > s16_window_float(e['t1']['th'], e['t1']['p7']):
                    continue      # S1.6's certified window W*(theta, phi7) is smaller than this domain's window
                ok0, sl0 = check_emb(t, dom, Xg, roles, kq, r0)
                rc, slc = (r_cert_search(t, dom, Xg, roles, kq, r0) if ok0 else (None, None))
                allok = allok and ok0
                vrec['emb'].append(dict(type=e['type'], g=list(g), roles=e['roles'], domain=dom['name'], ok_r0=ok0,
                                        slack_r0=sl0, r_cert=(str(rc) if rc else None), r_cert_f=(float(rc) if rc else None),
                                        t1=e['t1']))
        du, dg, dlo = e1_delta(X, Lq, E1c)
        vrec['e1_delta_up'] = du
        vrec['e1_delta_g'] = list(dg)
        vrec['e1_delta_lo'] = dlo
        out.append(vrec)
        ems = ['%s/%s:%s r=%s' % (x['type'], x['domain'][:12], 'OK' if x['ok_r0'] else 'FAIL', x['r_cert']) for x in vrec['emb']]
        print('%3d %s %-16s %-9s delta_up %.2e delta_lo %.3f | %s' % (idx, v['level'], v['id0'][:16], src, du, dlo, '; '.join(ems)), flush=True)
    json.dump(dict(records=out, all_ok=allok, cpu_s=time.process_time() - t0), open(ME + '/runs/member_arb.json', 'w'), indent=0)
    print('ALL', 'VERIFIED' if allok else 'NOT VERIFIED', 'cpu %.1f' % (time.process_time() - t0))
    sys.exit(0 if allok else 1)
