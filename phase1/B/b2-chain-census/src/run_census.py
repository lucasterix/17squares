"""Run the chain / stress-mechanism census on all catalogued basins (FLOAT).
Usage: python run_census.py <out.jsonl> <worker_id> <n_workers> [Lmax]
Items: 'E1exact' (80-digit E1, paper numbering), 'BurnsF2' (rational Burns F2), then basins_all (sorted by L)."""
import sys, os, json, math, time
import numpy as np
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(__file__))
from cclib import *

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def load_items(Lmax=4.75):
    items = []
    import e1_copy as e1
    P = np.array([(float(x), float(y), float(a)) for (x, y, a) in e1.SQ])
    items.append(dict(id='E1exact', L=float(e1.L), P=P.tolist(), src='probe-local-e1/e1.py (80 digits), paper numbering'))
    d = json.load(open(os.path.join(ROOT, 'data', 'burns_F2_exact_copy.json')))
    Pb = []
    for s in d['squares']:
        x, y, c, si = (float(F(s[k])) for k in ('x', 'y', 'cos', 'sin'))
        Pb.append((x, y, math.atan2(si, c)))
    items.append(dict(id='BurnsF2', L=float(F(d['L'])), P=Pb, src='probe-local-e1/burns_F2_exact.json (rational, dilated +9.5e-12)'))
    B = json.load(open(os.path.join(ROOT, 'data', 'basins_all_copy.json')))
    B.sort(key=lambda r: r['L'])
    for q, r in enumerate(B):
        if r['L'] > Lmax:
            continue
        items.append(dict(id='B%03d' % q, L=r['L'], P=r['sq'], src=r.get('in_src', ''), mult=r.get('mult'),
                          loose=r.get('loose'), n_stressed_ps=r.get('n_stressed')))
    return items


def sq_type(tdeg):
    a = abs(tdeg)
    return 'A' if a <= 2.0 else ('T' if a >= 20.0 else 'M')


def walls_of(V, L, tol=1e-7):
    out = []
    if V[:, 0].min() < tol: out.append('L')
    if V[:, 0].max() > L - tol: out.append('R')
    if V[:, 1].min() < tol: out.append('B')
    if V[:, 1].max() > L - tol: out.append('T')
    return out


def dir_angle(nv):
    a = math.degrees(math.atan2(nv[1], nv[0])) % 180.0
    if a > 180.0 - 1e-6:
        a = 0.0
    return a


def cluster_dirs(angs, tol=0.02):
    out = []
    for a in sorted(angs):
        if out and (abs(a - out[-1][0]) < tol or abs(a - out[-1][0] - 180) < tol):
            out[-1][1] += 1
        else:
            out.append([a, 1])
    if len(out) > 1 and abs(out[0][0] + 180 - out[-1][0]) < tol:
        out[0][1] += out[-1][1]; out.pop()
    return [(round(a, 4), c) for a, c in out]


def is_axis_dir(a, tol=0.02):
    return min(abs(a - 0), abs(a - 90), abs(a - 180)) < tol


def classify_stress(rows, lam, P, L, tilts, dvec, eps=1e-9):
    n = len(P)
    act = [q for q in range(len(rows)) if lam[q] > eps]
    S = sorted({i for q in act for i in rows[q]['sq']})
    angs = [dir_angle(rows[q]['nrm']) for q in act]
    cl = cluster_dirs(angs)
    nonaxis = [a for a, c in cl if not is_axis_dir(a)]
    walls = sorted({rows[q]['wall'] for q in act if rows[q]['kind'] == 'wall'})
    wallforce = {w: float(sum(lam[q] for q in act if rows[q]['kind'] == 'wall' and rows[q]['wall'] == w)) for w in 'LRBT'}
    # per-square direction sets
    persq = {i: set() for i in S}
    for q in act:
        a = round(dir_angle(rows[q]['nrm']), 2)
        for i in rows[q]['sq']:
            persq[i].add(a)
    turning = [i for i in S if sq_type(tilts[i]) != 'A' and len(cluster_dirs(list(persq[i]))) >= 2]
    share = {}
    for q in act:
        for i in rows[q]['sq']:
            share[i] = share.get(i, 0.0) + lam[q] * dvec[q] / L / len(rows[q]['sq'])
    kind = 'axis-only' if len(nonaxis) == 0 else ('straight' if len(nonaxis) == 1 else 'multi-angle')
    types = ''.join(sq_type(tilts[i]) for i in S)
    return dict(S=S, size=len(S), n_rows=len(act), kind=kind, dirs=cl, nonaxis=nonaxis, walls=walls,
                wallforce={k: round(v, 6) for k, v in wallforce.items()}, turning=turning,
                n_axis=sum(1 for i in S if sq_type(tilts[i]) == 'A'), n_tilt=sum(1 for i in S if sq_type(tilts[i]) == 'T'),
                n_mid=sum(1 for i in S if sq_type(tilts[i]) == 'M'),
                tilts=[round(tilts[i], 3) for i in S])


def describe_trace(tr, Q, L, phi_frame, tilts_frame):
    """Turn the DP trace into (terms, formula) : list of (square, role, contribution)."""
    c, s = max(math.cos(math.radians(phi_frame)), 0.0), max(math.sin(math.radians(phi_frame)), 0.0)
    V = verts(Q)
    D = {'x': np.array([1.0, 0.0]), 'y': np.array([0.0, 1.0]), 'u': np.array([c, s])}

    def width(i, d):
        pr = V[i] @ D[d]
        return float(pr.max() - pr.min())
    terms = []

    def walk(seq, side):
        for it in seq:
            if it[0] in ('anchor-lo', 'anchor-hi'):
                terms.append(('anchor', side, it[1]))
            elif it[0] in ('mix-lo', 'mix-hi'):
                i = it[1]
                sub = it[2]
                for d in ('x', 'y'):
                    for jt in sub[d]:
                        if jt[0] in ('anchor-lo', 'anchor-hi'):
                            terms.append(('anchor', side, d))
                        elif jt[1] != i:
                            terms.append((jt[1], d, width(jt[1], d) * (c if d == 'x' else s)))
                terms.append(('mix', side, i))
            else:
                d, j = it
                terms.append((j, d, width(j, d) * (c if d == 'x' else (s if d == 'y' else 1.0))))
    walk(tr['lo'], 'lo')
    terms.append((tr['center'], 'u', width(tr['center'], 'u')))
    walk(tr['hi'], 'hi')
    # formula
    total = sum(t[2] for t in terms if isinstance(t[0], (int, np.integer)))
    seq = []
    for t in terms:
        if t[0] == 'anchor':
            seq.append('W%s-%s' % (t[1], t[2]))
        elif t[0] == 'mix':
            seq.append('mix@%d' % t[2])
        else:
            seq.append('%d:%s%s(%.2f)' % (t[0], t[1], sq_type(tilts_frame[t[0]]), tilts_frame[t[0]]))
    return dict(total_over_cs=total / (c + s), seq=seq,
                squares=sorted({int(t[0]) for t in terms if isinstance(t[0], (int, np.integer))}))


def process(item, tol=1e-7, max_trans=40, max_full=12):
    t0 = time.time()
    P0 = np.array(item['P'], float)
    P, L, w, h = normalize(P0)
    n = len(P)
    tilts = [signed_tilt_deg(t) for t in P[:, 2]]
    V = verts(P)
    out = dict(id=item['id'], L=L, L_in=item['L'], w=w, h=h, src=item.get('src', ''), mult=item.get('mult'),
               tilts=[round(x, 4) for x in tilts], types=''.join(sq_type(x) for x in tilts),
               walls=[walls_of(V[i], L, tol) for i in range(n)])
    sep = pair_sep(P)
    out['min_sep'] = float(sep[np.triu_indices(n, 1)].min())
    rows = contact_rows(P, L, tol)
    dvec = dil_weights(P, L, rows)
    out['n_rows'] = len(rows); out['n_vv_rows'] = int(sum(r['vv'] for r in rows)); out['dil_min'] = float(dvec.min())
    M = L / np.maximum(dvec, 1e-12)
    nonvv = np.array([q for q in range(len(rows)) if not rows[q]['vv']], int)
    allc = np.arange(len(rows))
    res = {}
    for mode in ('full', 'trans'):
        A = build_A(rows, n, mode); e = e_vec(n, mode)
        cols0 = nonvv
        ok, _ = lp_feasible(A, e, cols0)
        disj = False
        if not ok:
            cols0 = allc; disj = True
            ok, _ = lp_feasible(A, e, cols0)
        r = dict(ok=bool(ok), disj_used=disj)
        if ok:
            lam, pos = max_support(A, e, cols=cols0)
            cols = np.where(pos)[0]
            r['n_pos'] = int(len(cols))
            r['stressed'] = sorted({i for q in cols for i in rows[q]['sq']})
            r['maxsupp'] = classify_stress(rows, lam, P, L, tilts, dvec)
            sols, st = minimal_supports(A, e, rows, n, M, cols, max_sol=(max_trans if mode == 'trans' else max_full),
                                        extra=(6 if mode == 'trans' else 2), time_limit=20.0)
            r['enum_status'] = st
            mins = []
            for S, lamS in sols:
                # re-solve inside S for a max-support representative
                colsS = rows_within(rows, S, cols)
                lam2, pos2 = max_support(A, e, cols=colsS)
                if lam2 is None:
                    lam2 = lamS
                cs = classify_stress(rows, lam2, P, L, tilts, dvec)
                cs['S_milp'] = list(S)
                mins.append(cs)
            r['minimal'] = mins
            r['_lam_cols'] = (lam, cols)
        res[mode] = r
    # chain share / pocket decomposition.  For the best translational chain C (prefer straight, then smallest):
    #   maximise alpha s.t. lam_F in P (full), mu >= 0 supported on rows inside C, A_T mu = alpha e_L, lam_F - mu >= 0.
    # Then lam_R = (lam_F - mu)/(1-alpha) is a translational stress (fixed-angle certificate) = the torque-closing
    # ("pocket") load structure; alpha = max virtual-work weight of the chain inside a torque-balanced stress.
    tr = res['trans']; fu = res['full']
    if tr.get('ok') and fu.get('ok') and tr['minimal']:
        cand = sorted(tr['minimal'], key=lambda m: ({'straight': 0, 'axis-only': 1, 'multi-angle': 2}[m['kind']], m['size']))
        pdec = []
        for C in cand[:3]:
            Cset = set(C['S'])
            AF = build_A(rows, n, 'full'); eF = e_vec(n, 'full')
            AT = build_A(rows, n, 'trans'); eT = e_vec(n, 'trans')
            colsF = fu['_lam_cols'][1]
            colsC = np.array([q for q in tr['_lam_cols'][1] if set(rows[q]['sq']) <= Cset], int)
            m = len(rows)
            nF, nC = len(colsF), len(colsC)
            # variables: lamF (nF), mu (nC), alpha
            nv = nF + nC + 1
            cobj = np.zeros(nv); cobj[-1] = -1.0
            Aeq1 = np.hstack([AF[:, colsF], np.zeros((AF.shape[0], nC)), np.zeros((AF.shape[0], 1))])
            Aeq2 = np.hstack([np.zeros((AT.shape[0], nF)), AT[:, colsC], -eT[:, None]])
            Aeq = np.vstack([Aeq1, Aeq2]); beq = np.concatenate([eF, np.zeros(AT.shape[0])])
            # lamF - mu >= 0 on rows of C  ->  mu_q - lamF_q <= 0 ; rows of C not in colsF force mu_q <= 0
            Aub = []
            posF = {q: j for j, q in enumerate(colsF)}
            for jc, q in enumerate(colsC):
                r = np.zeros(nv); r[nF + jc] = 1.0
                if q in posF:
                    r[posF[q]] = -1.0
                Aub.append(r)
            Aub = np.array(Aub) if Aub else np.zeros((0, nv))
            rr = linprog(cobj, A_ub=Aub, b_ub=np.zeros(len(Aub)), A_eq=Aeq, b_eq=beq,
                         bounds=[(0, None)] * (nF + nC) + [(0, 1)], method='highs')
            if rr.status != 0:
                pdec.append(dict(C=C['S'], C_kind=C['kind'], err='lp%d' % rr.status))
                continue
            alpha = float(rr.x[-1])
            lamF = np.zeros(m); lamF[colsF] = rr.x[:nF]
            mu = np.zeros(m); mu[colsC] = rr.x[nF:nF + nC]
            lamR = lamF - mu
            lamR[lamR < 0] = 0.0
            load = {}
            for q in np.where(lamR > 1e-10)[0]:
                for i in rows[q]['sq']:
                    load[i] = load.get(i, 0.0) + lamR[q] * dvec[q] / L / len(rows[q]['sq'])
            Rsq = sorted(load)
            entry = dict(C=C['S'], C_kind=C['kind'], C_size=C['size'], alpha=alpha,
                         R_squares=Rsq, R_load=sorted([(i, round(v, 4)) for i, v in load.items()], key=lambda t: -t[1]),
                         pocket_only=sorted(set(Rsq) - Cset))
            # minimal translational substructures inside the residual (pocket) structure
            if alpha < 1 - 1e-9:
                colsR = np.array([q for q in np.where(lamR > 1e-10)[0]], int)
                AT2 = AT
                sols, st = minimal_supports(AT2, eT, rows, n, M, colsR, max_sol=12, extra=3, time_limit=15.0)
                entry['R_enum'] = st
                entry['R_minimal'] = []
                for S, lamS in sols:
                    colsS = rows_within(rows, S, colsR)
                    lam2, pos2 = max_support(AT2, eT, cols=colsS)
                    if lam2 is None:
                        lam2 = lamS
                    cs = classify_stress(rows, lam2, P, L, tilts, dvec)
                    entry['R_minimal'].append(cs)
            pdec.append(entry)
        out['pocket_decomp'] = pdec
    for mode in res:
        res[mode].pop('_lam_cols', None)
    out['stress'] = res
    # straight layered chain
    bc = best_straight_chain(P, L, step_deg=0.01, tol=tol)
    Q = np.array(P, float)
    if bc['mirror']:
        Q[:, 0] = L - Q[:, 0]; Q[:, 2] = np.pi - Q[:, 2]
    tilts_frame = [signed_tilt_deg(t) for t in Q[:, 2]]
    desc = describe_trace(bc['trace'], Q, L, bc['phi_frame'], tilts_frame)
    out['straight'] = dict(bound=bc['bound'], slack=L - bc['bound'], phi=bc['phi'], phi_frame=bc['phi_frame'],
                           mirror=bc['mirror'], seq=desc['seq'], squares=desc['squares'], top=bc['top'])
    bx, by = axis_chain_bounds(P, L, tol)
    out['axis_chain'] = dict(x=bx, y=by)
    # best straight chain restricted to face-normal directions of stressed tilted squares (both frames)
    out['time'] = time.time() - t0
    return out


def main():
    outp = sys.argv[1]; wid = int(sys.argv[2]); nw = int(sys.argv[3])
    Lmax = float(sys.argv[4]) if len(sys.argv) > 4 else 4.75
    items = load_items(Lmax)
    done = set()
    if os.path.exists(outp):
        for l in open(outp):
            try:
                done.add(json.loads(l)['id'])
            except Exception:
                pass
    with open(outp, 'a') as f:
        for q, it in enumerate(items):
            if q % nw != wid or it['id'] in done:
                continue
            try:
                r = process(it)
            except Exception as ex:
                import traceback
                r = dict(id=it['id'], L=it['L'], err=repr(ex), tb=traceback.format_exc()[-2000:])
            f.write(json.dumps(r, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o)) + '\n')
            f.flush()
            print(it['id'], '%.7f' % it['L'], 'straight slack %.3g' % r.get('straight', {}).get('slack', float('nan')),
                  '%.1fs' % r.get('time', 0), flush=True)


if __name__ == '__main__':
    main()
