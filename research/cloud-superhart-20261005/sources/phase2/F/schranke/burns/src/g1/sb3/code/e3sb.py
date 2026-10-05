"""e3sb.py -- sb3: SEMI-first piece trees for tied leaves (survivor closure in tsb.produce(g10=True)).

At every piece (an untied node, one class per kept square) of a survivor:
  1. SEMI-Burns handover (sbh_core, exact; the checker verifies the witness with path B) -> leaf {'semi': witness};
  2. g10 chain (tg10.g10_node, strategies 'sym0' and plain) -> leaf {'chain', 'chain_sha256'};
  3. member-guided trims: a FLOAT near-packing inside the piece (e3tg.find_member, signed optimiser) located in the
     SEMI chart (point node -> witness pi) gives the POCKET classes; only they are trimmed to the member window
     (+-SB_GW_POS in x and y, |theta| +- SB_GW_DEG), near piece first (SEMI closes it once the pocket is inside the
     chart; the 9 free squares are never trimmed), far pieces recursively (steps 1-4, no member);
     members outside the chart: e3tg.trims (all squares, g10 near piece);
  4. otherwise bisection (e3tg.choose / split2).
Splits are exact (rational x/y cuts on a 2^-12 grid, integer t cuts); floats only choose cuts.  Budget SB_MAXPIECES."""
import os, json, math
from fractions import Fraction as F
import tg10, e3tg
import sbh_core as SB
import subnode

GWP = float(os.environ.get('SB_GW_POS', '0.02'))
GWD = float(os.environ.get('SB_GW_DEG', '0.5'))
MAXP = int(os.environ.get('SB_MAXPIECES', '80'))
STATS = dict(semi=0, chains=0, members=0, pocket_trims=0, all_trims=0, bisect=0, fails=0)


def _narrow(c):
    a, b = int(c['k0']) / 6000, min(int(c['k1']) / 6000, 20711 / 50000)
    w = 2 * (math.atan(b) - math.atan(a))
    if int(c['k0']) == 0 and len(set(int(s) for s in c['signs'])) == 2:
        w = 4 * math.atan(b)
    return w <= math.radians(8.0)


def semi_leaf(un):
    if os.environ.get('SB_NO_SEMI') == '1':          # control runs: g10 only
        return None
    if sum(1 for c in un if _narrow(c)) < 8:
        return None
    w = SB.search(un, max_split=2)
    if w is None:
        return None
    w['binding_sha256'] = SB.binding_sha256(un); STATS['semi'] += 1
    return {'semi': w}


def member_pocket(mem):
    """member [(x, y, theta_deg)] (piece frame, side T) -> set of member indices of the pocket (chart witness) or None"""
    pn = []
    for (x, y, th) in mem:
        th = (th + 45.0) % 90.0 - 45.0
        tt = math.tan(math.radians(th) / 2); kk = abs(tt) * 6000
        k0 = max(0, math.floor(kk) - 1); k1 = min(2486, math.ceil(kk) + 1)
        sg = [-1, 1] if k0 == 0 else ([1] if tt > 0 else [-1])
        X, Y = F(round(x * 10 ** 9), 10 ** 9), F(round(y * 10 ** 9), 10 ** 9); e = F(1, 10 ** 6)
        pn.append(dict(name='m', n=1, box=[str(max(F(0), X - e)), str(min(SB.T, X + e)), str(max(F(0), Y - e)), str(min(SB.T, Y + e))],
                       k0=k0, k1=k1, signs=sg))
    try:
        w = SB.search(pn, max_split=0)
    except AssertionError:
        return None
    return set(int(v) for v in w['pieces'][0]['pi'].values()) if w else None


def member_index_map(un, mem):
    out = {}; used = set()
    for j, c in enumerate(un):
        x0, x1, y0, y1 = (float(F(v)) for v in c['box'])
        best = None
        for s, (x, y, th) in enumerate(mem):
            if s in used or not (x0 - 1e-9 <= x <= x1 + 1e-9 and y0 - 1e-9 <= y <= y1 + 1e-9):
                continue
            d = (x - (x0 + x1) / 2) ** 2 + (y - (y0 + y1) / 2) ** 2
            if best is None or d < best[0]:
                best = (d, s)
        if best is not None:
            out[j] = best[1]; used.add(best[1])
    return out


def pocket_trims(un, mem, pocket):
    mm = member_index_map(un, mem)
    if len(mm) < len(un):
        return None
    res = []
    for j, c in enumerate(un):
        if mm[j] not in pocket:
            continue
        x, y, th = mem[mm[j]]
        x0, x1, y0, y1 = (F(v) for v in c['box'])
        for dim, v, lo, hi in (('x', x, x0, x1), ('y', y, y0, y1)):
            for side, tgt in (('lo', v + GWP), ('hi', v - GWP)):
                cut = F(round(tgt * 4096), 4096)
                if lo < cut < hi and ((side == 'lo' and float(hi) - tgt > 0.2 * GWP) or (side == 'hi' and tgt - float(lo) > 0.2 * GWP)):
                    res.append((float(hi - lo) / GWP, j, dim, cut, side))
        k0, k1 = int(c['k0']), int(c['k1'])
        a = abs((th + 45.0) % 90.0 - 45.0)
        both = k0 == 0 and len(set(int(s) for s in c['signs'])) == 2
        sides = (('lo', a + GWD),) if both else (('lo', a + GWD), ('hi', a - GWD))
        for side, tgt in sides:
            if tgt <= 0:
                continue
            kc = e3tg._kidx(tgt, 'up' if side == 'lo' else 'down')
            if k0 < kc < k1:
                res.append(((e3tg.kdeg(k1) - e3tg.kdeg(k0)) / GWD, j, 't', kc, side))
    res.sort(key=lambda r: -r[0])
    return res


FAR_DEPTH = int(os.environ.get('SB_FAR_DEPTH', '3'))


def piece_tree_sb(un, outdir, tag, depth, rounds, max_nodes, store, log=None, _budget=None, _member=None, _pocket=None,
                  _trimming=False):
    """_trimming: inside a chain of pocket trims (near pieces): no g10 attempt, depth and budget are not consumed
    (one k-way member-box split realised as a chain of binary near/far splits)"""
    if _budget is None:
        _budget = [MAXP]
    leaf = semi_leaf(un)
    if leaf:
        return leaf
    mem, pocket = _member, _pocket
    tr = None
    if _trimming and mem is not None and pocket:
        tr = pocket_trims(un, mem, pocket)
    r = dict(ok=False)
    if not tr:
        for ref in tg10.STRATEGIES:
            try:
                r = tg10.g10_node(un, outdir, tag, rounds, max_nodes, ref=ref)
            except RuntimeError as e:
                r = dict(ok=False, error=repr(e)[:120])
            STATS['chains'] += 1
            if r.get('ok'):
                return store(r)
        _budget[0] -= 1
        if depth <= 0 or _budget[0] <= 0:
            STATS['fails'] += 1
            if os.environ.get('SB_FAILDUMP'):       # g1 instrumentation: dump the failing piece (untied node)
                open(os.environ['SB_FAILDUMP'], 'a').write(json.dumps(dict(tag=tag, depth=depth, budget=_budget[0], member=mem is not None,
                                                                           bound=r.get('last_bound'), un=un), default=str) + chr(10))
            if log:
                log(json.dumps(dict(piece_fail=tag, bound=r.get('last_bound'), depth=depth, budget=_budget[0])))
            return None
        if mem is not None and len(member_index_map(un, mem)) < len(un):
            mem, pocket = None, None
        if mem is None and 'inadmissible' not in str(r.get('error')) and 'angle range' not in str(r.get('error')):
            mem = e3tg.find_member(un)
            if mem is not None:
                STATS['members'] += 1
                pocket = member_pocket(mem)
        if mem is not None and pocket:
            tr = pocket_trims(un, mem, pocket)
            if tr:
                STATS['pocket_trims'] += 1
                _trimming = True
        if not tr and mem is not None:
            e3tg.MEMBER = mem
            tr = e3tg.trims(un)
            if tr:
                STATS['all_trims'] += 1
                _trimming = False
    if not tr:
        STATS['bisect'] += 1
        j, dim, cut = e3tg.choose(un)
        a, b = e3tg.split2(un, j, dim, cut)
        ta = piece_tree_sb(a, outdir, tag + 'a', depth - 1, rounds, max_nodes, store, log, _budget, mem, pocket)
        if ta is None:
            return None
        tb = piece_tree_sb(b, outdir, tag + 'b', depth - 1, rounds, max_nodes, store, log, _budget, mem, pocket)
        if tb is None:
            return None
        return dict(split=[j, dim, (int(cut) if dim == 't' else str(cut))], kids=[ta, tb])
    _, j, dim, cut, side = tr[0]
    a, b = e3tg.split2(un, j, dim, cut)
    near, far = (a, b) if side == 'lo' else (b, a)
    if _trimming:
        tn = piece_tree_sb(near, outdir, tag + 'n', depth, rounds, max_nodes, store, log, _budget, mem, pocket, True)
    else:
        tn = piece_tree_sb(near, outdir, tag + 'n', depth - 1, rounds, max_nodes, store, log, _budget, mem, pocket)
    if tn is None:
        return None
    tf = piece_tree_sb(far, outdir, tag + 'f', min(depth - 1, FAR_DEPTH), rounds, max_nodes, store, log, _budget, None, None)
    if tf is None:
        return None
    kids = [tn, tf] if side == 'lo' else [tf, tn]
    return dict(split=[j, dim, (int(cut) if dim == 't' else str(cut))], kids=kids)


def install():
    tg10.piece_tree = piece_tree_sb
