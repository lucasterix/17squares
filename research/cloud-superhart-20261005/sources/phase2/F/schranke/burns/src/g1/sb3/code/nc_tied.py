"""Negative / positive controls for the tied checker check_tsb.py (run as a subprocess, exit codes).
Base certificates: (P1) a triage certificate (full survivors with SEMI witnesses), (P2) a core-first certificate with
partial survivors built here for the same member kid.  Each tampering must make check_tsb.py exit 1.
usage: nc_tied.py CERT.json NODE.json BRANCH SIB_ID   (writes runs/nc_tied/*, runs/nc_tied.json)"""
import os, sys, json, copy, subprocess, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
from fractions import Fraction as F
PY = sys.executable
OUT = os.path.join(ROOT, 'runs', 'nc_tied'); os.makedirs(OUT, exist_ok=True)
E3 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E2/e3-burns-rim/runs'


def check(cert, node, tag):
    cf = os.path.join(OUT, tag + '.json'); nf = os.path.join(OUT, tag + '.node.json')
    open(cf, 'w').write(json.dumps(cert, indent=1, sort_keys=True) + '\n'); json.dump(dict(classes=node), open(nf, 'w'))
    p = subprocess.run([PY, os.path.join(HERE, 'check_tsb.py'), cf, nf], capture_output=True, text=True, timeout=900)
    v = {}
    for line in reversed(p.stdout.strip().splitlines()):
        if line.startswith('{'):
            v = json.loads(line); break
    return p.returncode, v


def main():
    cfile, nfile, br, sid = sys.argv[1:5]
    base = json.load(open(cfile)); node = json.load(open(nfile))['classes']
    res = []

    def run(tag, cert, nd, expect):
        rc, v = check(cert, nd, tag)
        ok = (rc == 0) == (expect == 'PASS')
        res.append(dict(test=tag, expect=expect, exit=rc, status=v.get('status'), error=(v.get('error') or '')[:160], ok=ok))
        print(json.dumps(res[-1]), flush=True)

    run('P1_positive', base, node, 'PASS')
    c = copy.deepcopy(base); c['survivors'] = c['survivors'][1:]; run('N1_drop_survivor', c, node, 'FAIL')
    c = copy.deepcopy(base); w = c['survivors'][0]['semi']; w['pieces'][0]['g'] = (w['pieces'][0]['g'] + 1) % 8
    run('N2_witness_g', c, node, 'FAIL')
    c = copy.deepcopy(base); w = c['survivors'][0]['semi']; w['pieces'][0]['layer'] = 'Z'; run('N3_witness_layer', c, node, 'FAIL')
    c = copy.deepcopy(base); w = c['survivors'][0]['semi']; pi = w['pieces'][0]['pi']; pi['14'], pi['4'] = pi['4'], pi['14']
    run('N4_witness_pi_swap', c, node, 'FAIL')
    nd = copy.deepcopy(node); nd[0]['box'][1] = str(F(nd[0]['box'][1]) + F(1, 10 ** 6)); run('N5_node_changed', base, nd, 'FAIL')
    c = copy.deepcopy(base); c['nogoods'] = [g for g in c['nogoods'] if len(g['members']) != 2]; run('N6_drop_pair_nogoods', c, node, 'FAIL')
    c = copy.deepcopy(base)
    k = next(k for k, v in c['images'].items() if len(v) >= 2); c['images'][k] = c['images'][k][:-1]
    run('N7_drop_image', c, node, 'FAIL')
    c = copy.deepcopy(base); c['target'] = '4675530093604551/1000000000000000'; run('N8_target', c, node, 'FAIL')
    c = copy.deepcopy(base); c['L_min'] = '4661/1000'; run('N9_Lmin_above_Kleddamag', c, node, 'FAIL')
    # N10: anchor on a slot that is NOT the first slot of its class (WLOG only for first slots) -> must fail
    keep = [int(v) for v in base['keep']]; firsts = []; pos = 0
    for kk_ in keep:
        firsts.append(pos); pos += kk_
    nonfirst = [f + 1 for f, kk_ in zip(firsts, keep) if kk_ >= 2]
    if nonfirst:
        c = copy.deepcopy(base); c['anchor_slot'] = nonfirst[0]; run('N10_anchor_not_first_slot', c, node, 'FAIL')
    # I10b (INFO): anchor moved to the first slot of another class: a valid WLOG too; accepted iff coverage holds
    c = copy.deepcopy(base); c['anchor_slot'] = [f for f in firsts if f != int(base['anchor_slot'])][0]
    rc, v = check(c, node, 'I10b_anchor_other_first_slot')
    res.append(dict(test='I10b_anchor_other_first_slot', expect='INFO', exit=rc, status=v.get('status'), error=(v.get('error') or '')[:160], ok=True))
    print(json.dumps(res[-1]), flush=True)
    # N11: a nogood re-targeted to a compatible (far apart) image pair: its proof cannot verify -> must fail
    c = copy.deepcopy(base)
    imgs = {int(k): v for k, v in c['images'].items()}

    def cen(b_):
        return ((F(b_[0][0]) + F(b_[0][1])) / 2, (F(b_[0][2]) + F(b_[0][3])) / 2)
    ng = c['nogoods'][0]; (k1, a1), (k2, a2) = ng['members'][0], ng['members'][1]
    best = None
    for bb in range(len(imgs[k2])):
        p, q = cen(imgs[k1][a1]), cen(imgs[k2][bb])
        dd = (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2
        if best is None or dd > best[0]:
            best = (dd, bb)
    ng['members'] = sorted([[k1, a1], [k2, best[1]]])
    run('N11_nogood_retargeted_far_pair', c, node, 'FAIL')
    c = copy.deepcopy(base); t = c['nogoods'][0]['tree']
    if 'leaf' in t and isinstance(t['leaf'], list) and len(t['leaf']) >= 3:
        t['leaf'][2] = []
    else:
        c['nogoods'][0]['tree'] = dict(S=[0, 1], leaf=['E', 0, []])
    run('N11b_nogood_proof_emptied', c, node, 'FAIL')
    if len(base['survivors']) >= 2:
        c = copy.deepcopy(base); c['survivors'][0]['semi'], c['survivors'][1]['semi'] = c['survivors'][1]['semi'], c['survivors'][0]['semi']
        same = c['survivors'][0]['semi'] == base['survivors'][0]['semi']
        run('N12_witness_swap' + ('_identical' if same else ''), c, node, 'PASS' if same else 'FAIL')
    c = copy.deepcopy(base); u = c['survivors'][0]['untied']; u[0]['box'][0] = str(F(u[0]['box'][0]) - F(1, 10 ** 6))
    run('N13_stored_untied_changed', c, node, 'FAIL')
    # core-first certificate with partial survivors for the same member kid (P2 + its NCs)
    import subnode, tsb
    import sbh_core as SB
    confs = {json.loads(l)['id']: json.loads(l) for l in open(os.path.join(E3, 'conf_%s.jsonl' % br))}
    cf = subnode.load_conf(confs[sid])
    w = SB.search(subnode.point_node(cf), max_split=0); pocket = set(int(v) for v in w['pieces'][0]['pi'].values())
    sib = json.load(open(os.path.join(ROOT, 'data', 'sibcls_%s.json' % br)))[sid]
    wn, keep, cuts, core = subnode.window_sep(sib, cf, pocket, F(1, 100), 12, which='all', angles=True)
    ok, rr, txt = tsb.produce_core(sid + '#core', wn, core, max_surv=500, time_limit=60, keep=keep)
    res.append(dict(test='P2_core_first_produce', ok=ok, npartial=rr.get('npartial'), nfull=rr.get('nfull'), reason=rr.get('reason')))
    print(json.dumps(res[-1]), flush=True)
    if ok:
        cc = json.loads(txt)
        run('P2_core_first_positive', cc, wn, 'PASS')
        if cc['partial_survivors']:
            c = copy.deepcopy(cc); c['partial_survivors'] = c['partial_survivors'][1:]; run('N14_drop_partial', c, wn, 'FAIL')
            c = copy.deepcopy(cc); pw = c['partial_survivors'][0]['semi']; pw['pieces'][0]['g'] = (pw['pieces'][0]['g'] + 1) % 8
            run('N15_partial_witness_g', c, wn, 'FAIL')
            c = copy.deepcopy(cc); c['core_classes'] = c['core_classes'][:-1]; run('N16_core_classes_changed', c, wn, 'FAIL')
    bad = [r for r in res if not r.get('ok')]
    json.dump(res, open(os.path.join(ROOT, 'runs', 'nc_tied.json'), 'w'), indent=1)
    print(json.dumps(dict(n=len(res), as_expected=len(res) - len(bad), bad=[r['test'] for r in bad])))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
