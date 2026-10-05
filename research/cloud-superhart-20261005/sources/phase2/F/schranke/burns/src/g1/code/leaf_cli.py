"""leaf_cli.py NODE.json CERT_OUT.json NODE_ID OUTDIR -- g1-burns-pilot tied leaf producer (Route T hook).
Tied image enumeration (tg10.Leaf, n2 nogoods) -> each survivor: SEMI-Burns witness (sbh_core) or SEMI-first g10
piece tree (e3sb.piece_tree_sb); stops at the first failing survivor or at G1L_TOTAL_T seconds.
Limits: G1L_MAX_SURV (300), G1L_ENUM_T (20 s), SB_MAXPIECES (piece budget per survivor, set by the caller), SB_DEPTH.
Prints one JSON line {ok, reason, nsurv, done, cpu, cert_sha256, binding_sha256}; exit 0 iff a certificate was written.
Certificate format: sb3 'excluded_semiburns_tied/1' (checker check_tsb.py)."""
import os, sys, json, time, hashlib, resource
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(G, 'sb3', 'code'))
import tg10, tsb, e3sb
import sbh_core as SB
e3sb.install()
OC = dict(n_in=0, n_out=0)
_mp = e3sb.member_pocket


def _member_pocket(mem):
    r = _mp(mem)
    OC['n_in' if r else 'n_out'] += 1
    return r


e3sb.member_pocket = _member_pocket


def cpu():
    a = resource.getrusage(resource.RUSAGE_SELF); b = resource.getrusage(resource.RUSAGE_CHILDREN)
    return a.ru_utime + a.ru_stime + b.ru_utime + b.ru_stime


def main():
    nf, cf, nid, outdir = sys.argv[1:5]
    nd = json.load(open(nf)); classes = nd['classes'] if isinstance(nd, dict) else nd
    os.makedirs(outdir, exist_ok=True)
    c0 = cpu(); t0 = time.time(); tot = float(os.environ.get('G1L_TOTAL_T', '240'))
    out = dict(ok=False)
    lf = tg10.Leaf(classes, (), node_limit=1500, max_surv=int(os.environ.get('G1L_MAX_SURV', '300')),
                   time_limit=float(os.environ.get('G1L_ENUM_T', '20')), partial=True)
    if lf.n < 8:
        out.update(reason='fewer than 8 kept squares'); print(json.dumps(out)); sys.exit(1)
    lf.layer1()
    try:
        surv = lf.enumerate()
    except (OverflowError, TimeoutError) as e:
        out.update(reason='enum ' + type(e).__name__, cpu=round(cpu() - c0, 1)); print(json.dumps(out)); sys.exit(1)
    out['nsurv'] = len(surv)
    sv = []; cache = {}; done = 0
    depth = int(os.environ.get('SB_DEPTH', '16'))
    for j, asg in enumerate(surv):
        if time.time() - t0 > tot:
            out.update(reason='time', done=done, cpu=round(cpu() - c0, 1), members_in_chart=OC['n_in'], members_out_of_chart=OC['n_out'])
            print(json.dumps(out)); sys.exit(1)
        un = tg10.untied_node(classes, lf.kept, lf.slots, asg, lf.imgs)
        key = json.dumps(un, sort_keys=True)
        if key not in cache:
            w = SB.search(un, max_split=2)
            if w is not None:
                w['binding_sha256'] = SB.binding_sha256(un); cache[key] = dict(semi=w)
            else:
                tree = tsb.g10_tree(nid, un, outdir, j, depth)
                cache[key] = dict(tree=tree) if tree is not None else None
        ent = cache[key]
        if ent is None:
            out.update(reason='survivor %d fails' % j, done=done, cpu=round(cpu() - c0, 1), members_in_chart=OC['n_in'],
                       members_out_of_chart=OC['n_out'])
            print(json.dumps(out)); sys.exit(1)
        done += 1
        sv.append(dict(asg=list(asg), untied=un, **ent))
    cert = {'d1_leaf': tsb.FMT, 'node_id': nid, 'binding_sha256': tg10.binding_sha256(classes), 'classes': tg10.canon_tied(classes),
            'keep': lf.keep, 'g10_skip': [], 'L_min': str(SB.LMIN), 'target': str(tg10.U_HI), 'anchor_slot': lf.anchor,
            'images': {str(k): [[[str(v) for v in b], [str(iv[0]), str(iv[1])], list(sg)] for (b, iv, sg) in lf.imgs[k]]
                       for k in lf.kept},
            'nogoods': [dict(members=g['members'], tree=g['tree']) for g in lf.nogoods],
            'survivors': sv}
    txt = tg10.dumps(cert)
    open(cf, 'w').write(txt)
    out.update(ok=True, done=done, cpu=round(cpu() - c0, 1), cert_sha256=hashlib.sha256(txt.encode()).hexdigest(),
               binding_sha256=cert['binding_sha256'], members_in_chart=OC['n_in'], members_out_of_chart=OC['n_out'],
               nsemi=sum(1 for x in sv if 'semi' in x), ng10=sum(1 for x in sv if 'tree' in x))
    print(json.dumps(out)); sys.exit(0)


if __name__ == '__main__':
    main()
