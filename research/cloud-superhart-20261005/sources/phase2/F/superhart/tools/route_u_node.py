"""route_u_node.py NODE.json NODE_ID OUTDIR CPU_BUDGET_S -- Route U für einen beliebigen gebundenen Knoten
(F/schranke/burns, 02.10.2026: Kopie von g1 route_u.py; nur die Eingabe ist ein Knoten-JSON statt eines Pilot-Tags).

Original: route_u.py TAG OUTDIR CPU_BUDGET_S -- Route U (untie at the sibling root) for a g1 pilot sibling.

Tied node -> tg10.Leaf image enumeration (D4 image cover, WLOG anchor, n2 pair/partial nogoods with exact proofs)
-> every surviving image assignment is an UNTIED node (17 classes, n = 1) -> SEMI-Burns handover (sbh_core.search,
pocket only) -> else the SEMI-first g10 piece tree of sb3 (e3sb.piece_tree_sb: SEMI, g10 chain with strategies
sym0/plain, member-guided pocket trims, bisection incl. angle cuts).  Per-survivor records; if ALL survivors close,
the certificate is written in sb3's tied format (excluded_semiburns_tied/1, same dict as tsb.produce) for check_tsb.py.
Env: SB_MAXPIECES (piece budget per survivor), SB_DEPTH, MAX_SURV, ENUM_T, ORDER (enum|rev)."""
import os, sys, json, time, hashlib, resource
G = os.path.join(os.environ['S'], 'burns', 'src', 'g1')
sys.path.insert(0, os.path.join(G, 'sb3', 'code'))
import tg10, tsb, e3sb
import sbh_core as SB
e3sb.install()

OUT_OF_CHART = dict(n_in=0, n_out=0)
_mp = e3sb.member_pocket


def _member_pocket(mem):
    r = _mp(mem)
    OUT_OF_CHART['n_in' if r else 'n_out'] += 1
    return r


e3sb.member_pocket = _member_pocket


def cpu():
    a = resource.getrusage(resource.RUSAGE_SELF); b = resource.getrusage(resource.RUSAGE_CHILDREN)
    return a.ru_utime + a.ru_stime + b.ru_utime + b.ru_stime


def main():
    nf, nid, outdir, budget = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
    d = json.load(open(nf)); classes = d['classes'] if isinstance(d, dict) else d
    tag = nid
    os.makedirs(outdir, exist_ok=True)
    json.dump(dict(classes=classes), open(os.path.join(outdir, 'node.json'), 'w'))
    fo = open(os.path.join(outdir, 'survivors.jsonl'), 'a')
    c0 = cpu(); t0 = time.time()
    lf = tg10.Leaf(classes, (), node_limit=1500, max_surv=int(os.environ.get('MAX_SURV', '5000')),
                   time_limit=float(os.environ.get('ENUM_T', '600')), partial=True)
    summ = dict(tag=tag, id=nid, kept=lf.n)
    lf.layer1()
    try:
        surv = lf.enumerate()
    except (OverflowError, TimeoutError) as e:
        summ.update(ok=False, reason='enumeration ' + type(e).__name__, st=lf.st, cpu=round(cpu() - c0, 1), wall=round(time.time() - t0, 1))
        json.dump(summ, open(os.path.join(outdir, 'summary.json'), 'w')); print(json.dumps(summ)); return
    summ.update(nsurv=len(surv), enum_cpu=round(cpu() - c0, 1), nogoods=len(lf.nogoods), st=lf.st)
    print(json.dumps(summ), flush=True)
    order = list(range(len(surv)))
    if os.environ.get('ORDER') == 'rev':
        order = order[::-1]
    sv = {}; cache = {}; nfail = 0; nsemi = 0; ng10 = 0; done = 0
    depth = int(os.environ.get('SB_DEPTH', '16'))
    for j in order:
        if cpu() - c0 > budget:
            break
        asg = surv[j]
        un = tg10.untied_node(classes, lf.kept, lf.slots, asg, lf.imgs)
        key = json.dumps(un, sort_keys=True)
        cs = cpu(); st0 = dict(e3sb.STATS); oc0 = dict(OUT_OF_CHART)
        if key in cache:
            ent = cache[key]; how = 'cache'
        else:
            w = SB.search(un, max_split=2)
            if w is not None:
                w['binding_sha256'] = SB.binding_sha256(un)
                ent = dict(semi=w); how = 'semi'
            else:
                tree = tsb.g10_tree(nid, un, outdir, j, depth)
                ent = dict(tree=tree) if tree is not None else None; how = 'g10tree' if tree is not None else 'fail'
            cache[key] = ent
        done += 1
        if ent is None:
            nfail += 1
        elif 'semi' in ent:
            nsemi += 1; sv[j] = dict(asg=list(asg), untied=un, semi=ent['semi'])
        else:
            ng10 += 1; sv[j] = dict(asg=list(asg), untied=un, tree=ent['tree'])
        d = {k: e3sb.STATS[k] - st0.get(k, 0) for k in e3sb.STATS}
        d.update(members_in_chart=OUT_OF_CHART['n_in'] - oc0['n_in'], members_out_of_chart=OUT_OF_CHART['n_out'] - oc0['n_out'])
        fo.write(json.dumps(dict(j=j, how=how, ok=ent is not None, cpu=round(cpu() - cs, 2), stats=d)) + '\n'); fo.flush()
    summ.update(done=done, nfail=nfail, nsemi=nsemi, ng10=ng10, open=len(surv) - done, stats=dict(e3sb.STATS),
                out_of_chart=dict(OUT_OF_CHART), cpu=round(cpu() - c0, 1), wall=round(time.time() - t0, 1))
    summ['ok'] = (nfail == 0 and done == len(surv))
    if summ['ok']:
        cert = {'d1_leaf': tsb.FMT, 'node_id': nid, 'binding_sha256': tg10.binding_sha256(classes), 'classes': tg10.canon_tied(classes),
                'keep': lf.keep, 'g10_skip': [], 'L_min': str(SB.LMIN), 'target': str(tg10.U_HI), 'anchor_slot': lf.anchor,
                'images': {str(k): [[[str(v) for v in b], [str(iv[0]), str(iv[1])], list(sg)] for (b, iv, sg) in lf.imgs[k]]
                           for k in lf.kept},
                'nogoods': [dict(members=g['members'], tree=g['tree']) for g in lf.nogoods],
                'survivors': [sv[j] for j in range(len(surv))]}
        txt = tg10.dumps(cert)
        open(os.path.join(outdir, 'tsb_cert.json'), 'w').write(txt)
        summ['cert_sha256'] = hashlib.sha256(txt.encode()).hexdigest()
    json.dump(summ, open(os.path.join(outdir, 'summary.json'), 'w')); print(json.dumps(summ), flush=True)


if __name__ == '__main__':
    main()
