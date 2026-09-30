"""tsb.py -- sb3-handover: TIED SEMI-Burns leaf producer, format 'excluded_semiburns_tied/1'.

Tied node claim (tbnb.py, as in tg10.py): a packing of 17 closed unit squares in [0,L]^2, L <= T, stretched to side T,
has n_k distinct squares in class k (sum 17); a square is in class k iff SOME D4 image of it lies in the piece
P_k = (closed centre box, tan(theta/2) in [k0/6000, min(k1/6000, THI)]).
Leaf argument (d1 design, survivors closed by SEMI-Burns instead of g10):
  (1) images: the merged image list of every class covers its 8 D4 images (tg10.images, checked exactly);
  (2) WLOG: global D4 + relabelling -> anchor slot has image 0, indices non-decreasing inside a class;
  (3) nogoods: n2 pair (and partial) refutations with exact proof trees (checked by n2 check_proof.py);
  (4) every assignment without a nogood is a SURVIVOR; its untied node (17 classes, n = 1: image box, k0/k1 of the
      tied class, sign set of the image) carries a SEMI-Burns handover witness (sbh_core; L-pieces of [L_min, T],
      g, tau, layer, pi), verified by the independent path B sbh_check.py.  Survivors that no witness closes may be
      closed by g10 chains (tg10.piece_tree) if --g10 is given; otherwise the leaf FAILS.
Claim if the checker (check_tsb.py) passes: no packing with L in [L_min, T] satisfies the tied node claim;
L < L_min = 466001/100000 is excluded by Kleddamag (EXTERN)."""
import os, sys, json, time, hashlib, resource
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tg10
import sbh_core as SB

FMT = 'excluded_semiburns_tied/1'


def cpu():
    return resource.getrusage(resource.RUSAGE_SELF).ru_utime


def diagnose(un):
    """FLOAT-free structural diagnosis of a failing untied node: max over (layer EF/C, g) of the number of pocket labels
    with a candidate square (pos+angle / pos only / angle only), tau = 1/2, whole L range"""
    sq = SB.node_squares(un); best = None
    for X in ('EF', 'C'):
        for g in range(8):
            both = posn = ang = 0; miss = []
            for q in SB.POCKET:
                hb = hp = ha = False
                for box, (lo, hi) in sq:
                    b = SB.d4_box(g, box); ilo, ihi = (lo, hi) if g < 4 else (-hi, -lo)
                    a_ok = SB.angle_cand(q, X, ilo, ihi) is not None
                    p_ok = SB.rows_ok(q, X, SB.placed_points(b, SB.LMIN, SB.T, SB.Q(1, 2)))
                    hb |= a_ok and p_ok; hp |= p_ok; ha |= a_ok
                both += hb; posn += hp; ang += ha
                if not hb:
                    miss.append((q, 'pos' if not hp else ('ang' if not ha else 'pair')))
            key = (both, posn, ang)
            if best is None or key > best[0]:
                best = (key, X, g, miss)
    return dict(both=best[0][0], pos=best[0][1], ang=best[0][2], layer=best[1], g=best[2], miss=best[3])


def produce(nid, classes, max_surv=3000, time_limit=600.0, node_limit=1500, partial=True, stop_on_fail=True,
            g10=False, split_depth=2, outdir=None, log=None, keep=None, use_semi=True):
    c0 = cpu(); t0 = time.time()
    rec = dict(node_id=nid)
    lf = tg10.Leaf(classes, (), node_limit=node_limit, max_surv=max_surv, time_limit=time_limit, partial=partial, keep=keep)
    if lf.n < 8:
        rec.update(ok=False, reason='fewer than 8 kept squares'); return False, rec, None
    lf.layer1()
    rec['layer1_cpu'] = round(cpu() - c0, 2)
    try:
        surv = lf.enumerate()
    except OverflowError:
        rec.update(ok=False, reason='survivors > %d' % max_surv, st=lf.st, cpu=round(cpu() - c0, 2)); return False, rec, None
    except TimeoutError:
        rec.update(ok=False, reason='enumeration timeout', st=lf.st, cpu=round(cpu() - c0, 2)); return False, rec, None
    rec['nsurv'] = len(surv); rec['enum_cpu'] = round(cpu() - c0, 2)
    sv = []; nfail = 0; cache = {}; ng10 = 0
    for j, asg in enumerate(surv):
        un = tg10.untied_node(classes, lf.kept, lf.slots, asg, lf.imgs)
        key = json.dumps(un, sort_keys=True)
        if key in cache:
            w = cache[key]
        else:
            w = SB.search(un, max_split=2) if use_semi else None
            if w is not None:
                w['binding_sha256'] = SB.binding_sha256(un)
            cache[key] = w
        if w is not None:
            sv.append(dict(asg=list(asg), untied=un, semi=w)); continue
        if g10 and outdir is not None:
            tree = g10_tree(nid, un, outdir, j, split_depth)
            if tree is not None:
                sv.append(dict(asg=list(asg), untied=un, tree=tree)); ng10 += 1; continue
        nfail += 1
        if nfail == 1:
            rec['first_fail'] = dict(survivor=j, asg=list(asg), diag=diagnose(un))
        if stop_on_fail:
            break
    rec.update(nfail=nfail, nsemi=len(sv) - ng10, ng10=ng10, st=lf.st, cpu=round(cpu() - c0, 2), wall=round(time.time() - t0, 2))
    if nfail:
        rec['ok'] = False; return False, rec, None
    cert = {'d1_leaf': FMT, 'node_id': nid, 'binding_sha256': tg10.binding_sha256(classes), 'classes': tg10.canon_tied(classes),
            'keep': lf.keep, 'g10_skip': [], 'L_min': str(SB.LMIN), 'target': str(tg10.U_HI), 'anchor_slot': lf.anchor,
            'images': {str(k): [[[str(v) for v in b], [str(iv[0]), str(iv[1])], list(sg)] for (b, iv, sg) in lf.imgs[k]]
                       for k in lf.kept},
            'nogoods': [dict(members=g['members'], tree=g['tree']) for g in lf.nogoods],
            'survivors': sv}
    rec['ok'] = True
    return True, rec, tg10.dumps(cert)


def g10_tree(nid, un, outdir, j, depth):
    os.makedirs(os.path.join(outdir, 'chains'), exist_ok=True)
    tmpd = os.path.join(outdir, 'tmp'); os.makedirs(tmpd, exist_ok=True)

    def store(r):
        raw = open(r['chain_file'], 'rb').read(); h = hashlib.sha256(raw).hexdigest()
        dest = os.path.join(outdir, 'chains', '%s.json' % h[:32])
        if not os.path.exists(dest):
            open(dest, 'wb').write(raw)
        os.remove(r['chain_file'])
        return dict(chain='chains/%s.json' % h[:32], chain_sha256=h)
    return tg10.piece_tree(un, tmpd, '%s_%d' % (hashlib.sha1(nid.encode()).hexdigest()[:10], j), depth, 10, 150, store)


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('sibcls'); ap.add_argument('ids', nargs='*'); ap.add_argument('--out', required=True)
    ap.add_argument('--max-surv', type=int, default=3000); ap.add_argument('--time-limit', type=float, default=300)
    ap.add_argument('--all-fail', action='store_true'); ap.add_argument('--certdir', default=None)
    a = ap.parse_args()
    d = json.load(open(a.sibcls))
    ids = a.ids or list(d.keys())
    fo = open(a.out, 'a')
    for nid in ids:
        ok, rec, txt = produce(nid, d[nid], max_surv=a.max_surv, time_limit=a.time_limit, stop_on_fail=not a.all_fail)
        if ok and a.certdir:
            os.makedirs(a.certdir, exist_ok=True)
            fn = os.path.join(a.certdir, 'tsb_%s.json' % hashlib.sha1(nid.encode()).hexdigest()[:16])
            open(fn, 'w').write(txt); rec['cert'] = fn
            json.dump(dict(classes=d[nid]), open(fn.replace('.json', '.node.json'), 'w'))
        fo.write(json.dumps(rec) + '\n'); fo.flush()
        print(json.dumps({k: rec.get(k) for k in ('node_id', 'ok', 'reason', 'nsurv', 'nsemi', 'nfail', 'cpu')}), flush=True)


# ---------------------------------------------------------------------------------------------------------------
# core-first enumeration with PARTIAL survivors (sb3 extension): the slots of the classes in `core` (the SEMI-Burns
# pocket candidates) are assigned first; as soon as all core slots carry an image, the untied node of the core slots
# alone (>= 8 squares; sub-packing lemma for the others) is tested by SEMI-Burns.  PASS closes the whole subtree
# (every completion by the free squares); FAIL continues the search into the free slots (full survivors must then be
# closed by a full-node witness, or the leaf fails).
def core_untied(classes, lf, core_slots, key):
    asg = {s: a for s, a in zip(core_slots, key)}
    return tg10.untied_node(classes, lf.kept, [lf.slots[s] for s in core_slots], [asg[s] for s in core_slots], lf.imgs)


def enumerate_core(lf, classes, core, t_end, max_surv):
    n = lf.n; slots = lf.slots
    S = [s for s in range(n) if slots[s] in core]
    assert len(S) >= 8
    sa = max(S, key=lambda s: (len(lf.imgs[slots[s]]), -lf.keep[slots[s]], -slots[s]))
    sa = slots.index(slots[sa]); lf.anchor = sa
    partial = {}; full = []; asg = {}; counts = {}; cache = {}

    def dfs(dom, sdone):
        if time.time() > t_end:
            raise TimeoutError
        lf.st['dfs_nodes'] += 1
        free = [s for s in range(n) if s not in asg]
        freeS = [s for s in free if s in S]
        if not freeS and not sdone:
            key = tuple(asg[s] for s in S)
            if key not in cache:
                un = core_untied(classes, lf, S, key)
                w = SB.search(un, max_split=2)
                if w is not None:
                    w['binding_sha256'] = SB.binding_sha256(un)
                cache[key] = (w, un)
            if cache[key][0] is not None:
                partial[key] = cache[key]; return
            sdone = True
        if not free:
            full.append(tuple(asg[s] for s in range(n)))
            if len(full) > max_surv:
                raise OverflowError
            return
        s = min(free, key=lambda q: (len(dom[q]), q)); k = slots[s]
        for a in dom[s]:
            if any(slots[t] == k and ((t < s and b > a) or (t > s and b < a)) for t, b in asg.items()):
                continue
            if (((k, a), (k, a)) in lf.pair) and counts.get((k, a), 0) >= 1:
                continue
            asg[s] = a; counts[(k, a)] = counts.get((k, a), 0) + 1
            dead = lf.hits_big(counts, k, a)
            if not dead and lf.partial and len(asg) >= 3:
                dead = lf.partial_check(asg, s)
            nd = {}
            if not dead:
                for t in free:
                    if t == s:
                        continue
                    nd[t] = [b for b in dom[t] if ((k, a), (slots[t], b)) not in lf.pair]
                    if not nd[t]:
                        dead = True; break
            if not dead:
                dfs(nd, sdone)
            counts[(k, a)] -= 1
            if not counts[(k, a)]:
                del counts[(k, a)]
            del asg[s]
    dom0 = {s: ([0] if s == sa else list(range(len(lf.imgs[slots[s]])))) for s in range(n)}
    dfs(dom0, False)
    lf.st['survivors'] = len(full); lf.st['partial'] = len(partial)
    return S, partial, full


def produce_core(nid, classes, core, max_surv=3000, time_limit=600.0, node_limit=1500, partial=True, keep=None):
    """tied SEMI leaf with core-first partial survivors; returns (ok, rec, cert text)"""
    c0 = cpu(); t0 = time.time(); rec = dict(node_id=nid, mode='core')
    lf = tg10.Leaf(classes, (), node_limit=node_limit, max_surv=max_surv, time_limit=time_limit, partial=partial, keep=keep)
    core = sorted(set(int(k) for k in core))
    lf.layer1(); rec['layer1_cpu'] = round(cpu() - c0, 2)
    try:
        S, part, full = enumerate_core(lf, classes, core, time.time() + time_limit, max_surv)
    except OverflowError:
        rec.update(ok=False, reason='full survivors > %d' % max_surv, st=lf.st, cpu=round(cpu() - c0, 2)); return False, rec, None
    except TimeoutError:
        rec.update(ok=False, reason='enumeration timeout', st=lf.st, cpu=round(cpu() - c0, 2)); return False, rec, None
    sv = []; nfail = 0
    for j, asg in enumerate(full):
        un = tg10.untied_node(classes, lf.kept, lf.slots, asg, lf.imgs)
        w = SB.search(un, max_split=2) if len(un) >= 8 else None
        if w is None:
            nfail += 1
            if nfail == 1:
                rec['first_fail'] = dict(survivor=j, asg=list(asg), diag=diagnose(un) if len(un) >= 8 else None)
            break
        w['binding_sha256'] = SB.binding_sha256(un)
        sv.append(dict(asg=list(asg), untied=un, semi=w))
    rec.update(npartial=len(part), nfull=len(full), nfail=nfail, st=lf.st, cpu=round(cpu() - c0, 2), wall=round(time.time() - t0, 2))
    if nfail:
        rec['ok'] = False; return False, rec, None
    cert = {'d1_leaf': FMT, 'node_id': nid, 'binding_sha256': tg10.binding_sha256(classes), 'classes': tg10.canon_tied(classes),
            'keep': lf.keep, 'g10_skip': [], 'L_min': str(SB.LMIN), 'target': str(tg10.U_HI), 'anchor_slot': lf.anchor,
            'core_classes': core,
            'images': {str(k): [[[str(v) for v in b], [str(iv[0]), str(iv[1])], list(sg)] for (b, iv, sg) in lf.imgs[k]]
                       for k in lf.kept},
            'nogoods': [dict(members=g['members'], tree=g['tree']) for g in lf.nogoods],
            'partial_survivors': [dict(key=list(key), untied=un, semi=w) for key, (w, un) in sorted(part.items())],
            'survivors': sv}
    rec['ok'] = True
    return True, rec, tg10.dumps(cert)
