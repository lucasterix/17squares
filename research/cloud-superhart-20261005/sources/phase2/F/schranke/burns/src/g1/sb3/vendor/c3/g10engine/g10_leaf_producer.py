"""g10 CHAIN producer for the c3-adapter leaf type 'excluded_g10' (runs in a Python with python-flint + highspy).

Derived from b2-crossover/scripts/g10_nodebox.py (B2's node test).  New: automatic handling of classes that cannot
enter a g10 box as they are (the rattler-range fix):
  * a class with n != 1 cannot be one box square: it is DROPPED (not assigned to any B0 square);
  * a class (n = 1) whose angle set needs a window wider than 3/2 rad (check_chain.py limit, e.g. a free rattler with
    any angle) is first DROPPED (mode 'drop': one chain without it); if that chain does not close, the class is SPLIT
    into its sign pieces (each at most 2*atan(20711/50000) = 45.0006 deg wide) and one chain is produced per piece
    (mode 'split'; the pieces of several such classes form a Cartesian product).
Soundness of dropping (sub-packing lemma, README_ADAPTER.md): the kept squares of a packing are a packing.

Enclosure (as in g10_nodebox.py; re-checked exactly by g10_contain_exact.py):
  positions: [X - rx, X + rx] contains [x0 * L_min / T, x1] (rx rounded up to 1e-9), same for y;
  angles:    phi0 + [elo, ehi] contains every sign piece of the class angle set modulo pi/2 (arb, outward 1e-8 rad).
Target of every chain: U_hi = upper end of U's isolating interval (e1_exact.json).

Usage: g10_leaf_producer.py NODE.json OUTDIR TAG [--mode auto|full|drop|split] [--rounds 10] [--max_nodes 150]
                            [--lmin 466001/100000]
NODE.json = {"classes": [bnb2 classes]}.  Prints one JSON line: ok, mode, splits, pieces (choice, assign, chain_file),
attempts, cpu.  Exit 0 if ok, 1 otherwise.
"""
import os
import sys
import json
import math
import time
import resource
import itertools
import argparse
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import assemble      # noqa: E402  (g10 engine, unchanged copy)
import tighten       # noqa: E402
from flint import arb, ctx   # noqa: E402

ctx.prec = 200
assemble.Node.PARVER = 2
T = F(4675530093604551, 10 ** 15)
THI = F(20711, 50000)
NFULL = 2486
U_HI = F(6516737830346070288263373431971037812025159, 1393796574908163946345982392040522594123776)
Q = 10 ** 8
MAXW = 1.5 - 1e-6        # float window width admitted (check_chain.py requires ehi - elo <= 3/2 exactly)
HALFPI = math.pi / 2


def tang(k):
    return THI if k >= NFULL else F(k, 6000)


def sign_pieces(c):
    """(sign, a, b): angles sign*[2 atan a, 2 atan b], a = tan lower end of chain slice k0, b = upper end of k1-1"""
    return [(s, tang(c['k0']), tang(c['k1'])) for s in sorted(set(int(v) for v in c['signs']), reverse=True)]


def float_window(c):
    """narrowest interval (lo, hi) containing every sign piece modulo pi/2 (direct hull or hull with the
    negative piece shifted by +pi/2); float, used only to place the reference angle and to test admissibility"""
    ivs = []
    for s, a, b in sign_pieces(c):
        ta, tb = 2 * math.atan(float(a)), 2 * math.atan(float(b))
        ivs.append((ta, tb) if s > 0 else (-tb, -ta))
    if len(ivs) == 1:
        return ivs[0]
    (l1, h1), (l2, h2) = ivs
    direct = (min(l1, l2), max(h1, h2))
    wrap = (min(l1, l2 + HALFPI), max(h1, h2 + HALFPI))
    return direct if direct[1] - direct[0] <= wrap[1] - wrap[0] else wrap


def admissible(c):
    lo, hi = float_window(c)
    return hi - lo <= MAXW


def node_box(classes, kept, lmin):
    sq = []
    bxs = []
    for i in kept:
        c = classes[i]
        x0, x1, y0, y1 = (F(str(v)) for v in c['box'])
        lx, ly = x0 * lmin / T, y0 * lmin / T
        lo, hi = float_window(c)
        sq.append((float(lx + x1) / 2, float(ly + y1) / 2, (lo + hi) / 2))
        bxs.append((lx, x1, ly, y1, sign_pieces(c)))
    cfg = assemble.Config('node', sq, float(T))
    rx, ry, elo, ehi = [], [], [], []
    for j, (lx, x1, ly, y1, pcs) in enumerate(bxs):
        X, Y = cfg.X[j], cfg.Y[j]
        r1 = max(X - lx, x1 - X)
        r2 = max(Y - ly, y1 - Y)
        rx.append(F(math.ceil(r1 * 10 ** 9), 10 ** 9))
        ry.append(F(math.ceil(r2 * 10 ** 9), 10 ** 9))
        phi0 = 2 * (arb(cfg.t[j].numerator) / arb(cfg.t[j].denominator)).atan()
        halfpi = arb.pi() / 2
        emin = emax = None
        for s, a, b in pcs:
            ta = 2 * (arb(a.numerator) / arb(a.denominator)).atan()
            tb = 2 * (arb(b.numerator) / arb(b.denominator)).atan()
            lo_, hi_ = (ta, tb) if s > 0 else (-tb, -ta)
            m = round((float(lo_.mid()) + float(hi_.mid())) / 2 / HALFPI - float(phi0.mid()) / HALFPI)
            e_lo = lo_ - m * halfpi - phi0
            e_hi = hi_ - m * halfpi - phi0
            lq = F(math.floor(float(e_lo.lower()) * Q) - 1, Q)
            uq = F(math.ceil(float(e_hi.upper()) * Q) + 1, Q)
            emin = lq if emin is None else min(emin, lq)
            emax = uq if emax is None else max(emax, uq)
        elo.append(emin)
        ehi.append(emax)
    return cfg, rx, ry, elo, ehi


def chain(classes, kept, lmin, rounds, max_nodes, outfn):
    cfg, rx, ry, elo, ehi = node_box(classes, kept, lmin)
    c0 = resource.getrusage(resource.RUSAGE_SELF).ru_utime
    w = [max(abs(a), abs(b)) for a, b in zip(elo, ehi)]
    res = tighten.chain_certify(cfg, rx, w, U_HI, rounds=rounds, max_nodes=max_nodes, log=False,
                                elo=elo, ehi=ehi, rx=rx, ry=ry)
    out = dict(ok=bool(res['ok']), rounds=res['rounds'], n=len(kept),
               cpu=round(resource.getrusage(resource.RUSAGE_SELF).ru_utime - c0, 2),
               wmax_rad=float(max(b - a for a, b in zip(elo, ehi))),
               last_bound=(res['hist'] or [{}])[-1].get('bound') if res.get('hist') else None)
    if res['ok']:
        json.dump(res['cert'], open(outfn, 'w'))
        out['chain_file'] = outfn
    return out


def apply_choice(classes, split_idx, alts, choice):
    pc = [dict(c) for c in classes]
    for i, a in zip(split_idx, choice):
        k0, k1, sg = alts[i][a]
        pc[i] = dict(pc[i], k0=k0, k1=k1, signs=list(sg))
    return pc


def sign_split(c):
    """alternatives covering the class: sign pieces (k0, k1, [s]); a one-signed class that is still too wide
    (not possible for the FULL chain: 45.0006 deg < 3/2 rad) is halved in k"""
    sg = sorted(set(int(v) for v in c['signs']), reverse=True)
    if len(sg) == 2:
        return [[c['k0'], c['k1'], [1]], [c['k0'], c['k1'], [-1]]]
    km = (c['k0'] + c['k1']) // 2
    return [[c['k0'], km, sg], [km, c['k1'], sg]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('node')
    ap.add_argument('outdir')
    ap.add_argument('tag')
    ap.add_argument('--mode', default='auto', choices=('auto', 'full', 'drop', 'split', 'forcefull'))
    ap.add_argument('--rounds', type=int, default=10)
    ap.add_argument('--max_nodes', type=int, default=150)
    ap.add_argument('--lmin', default='466001/100000')
    ap.add_argument('--max_pieces', type=int, default=8)
    a = ap.parse_args()
    lmin = F(a.lmin)
    classes = json.load(open(a.node))['classes']
    os.makedirs(a.outdir, exist_ok=True)
    c0 = resource.getrusage(resource.RUSAGE_SELF).ru_utime
    n1 = [i for i, c in enumerate(classes) if int(c['n']) == 1]
    inadm = [i for i in n1 if not admissible(classes[i])]
    attempts = []
    result = dict(ok=False)

    def done(ok, mode, splits, pieces):
        result.update(ok=ok, mode=mode, splits={str(k): v for k, v in splits.items()}, pieces=pieces)

    mode = a.mode
    if mode == 'forcefull':
        # NEGATIVE CONTROLS ONLY: one chain over all singleton classes even if a window exceeds 3/2 rad
        # (check_chain.py must then refuse the certificate)
        r = chain(classes, n1, lmin, a.rounds, a.max_nodes, os.path.join(a.outdir, 'chain_%s_forcefull.json' % a.tag))
        attempts.append(dict(mode='forcefull', kept=n1, **{k: v for k, v in r.items() if k != 'chain_file'}))
        if r['ok']:
            done(True, 'forcefull', {}, [dict(choice=[], assign=n1, chain_file=r['chain_file'])])
    if mode in ('auto', 'full') and not inadm:
        r = chain(classes, n1, lmin, a.rounds, a.max_nodes, os.path.join(a.outdir, 'chain_%s_full.json' % a.tag))
        attempts.append(dict(mode='full', kept=n1, **{k: v for k, v in r.items() if k != 'chain_file'}))
        if r['ok']:
            done(True, 'full', {}, [dict(choice=[], assign=n1, chain_file=r['chain_file'])])
    elif mode == 'full':
        attempts.append(dict(mode='full', error='inadmissible classes %s' % inadm))
    if not result['ok'] and inadm and mode in ('auto', 'drop'):
        kept = [i for i in n1 if i not in inadm]
        r = chain(classes, kept, lmin, a.rounds, a.max_nodes, os.path.join(a.outdir, 'chain_%s_drop.json' % a.tag))
        attempts.append(dict(mode='drop', dropped=inadm, kept=kept, **{k: v for k, v in r.items() if k != 'chain_file'}))
        if r['ok']:
            done(True, 'drop', {}, [dict(choice=[], assign=kept, chain_file=r['chain_file'])])
    if not result['ok'] and inadm and mode in ('auto', 'split'):
        alts = {i: sign_split(classes[i]) for i in inadm}
        split_idx = sorted(alts)
        choices = list(itertools.product(*[range(len(alts[i])) for i in split_idx]))
        if len(choices) > a.max_pieces:
            attempts.append(dict(mode='split', error='too many pieces %d' % len(choices)))
        else:
            pieces = []
            ok = True
            for ch in choices:
                pc = apply_choice(classes, split_idx, alts, ch)
                bad = [i for i in split_idx if not admissible(pc[i])]
                if bad:
                    attempts.append(dict(mode='split', choice=list(ch), error='piece still inadmissible %s' % bad))
                    ok = False
                    break
                tag = '%s_split_%s' % (a.tag, '_'.join(str(v) for v in ch))
                r = chain(pc, n1, lmin, a.rounds, a.max_nodes, os.path.join(a.outdir, 'chain_%s.json' % tag))
                attempts.append(dict(mode='split', choice=list(ch), **{k: v for k, v in r.items() if k != 'chain_file'}))
                if not r['ok']:
                    ok = False
                    break
                pieces.append(dict(choice=list(ch), assign=n1, chain_file=r['chain_file']))
            if ok:
                done(True, 'split', alts, pieces)
    result['attempts'] = attempts
    result['inadmissible'] = inadm
    result['dropped_n_ne_1'] = [i for i, c in enumerate(classes) if int(c['n']) != 1]
    result['cpu'] = round(resource.getrusage(resource.RUSAGE_SELF).ru_utime - c0, 2)
    print(json.dumps(result))
    sys.exit(0 if result['ok'] else 1)


if __name__ == '__main__':
    main()
