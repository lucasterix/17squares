"""Exakte Prüfung eines Regel-CG-Baums (F/schranke, 01.10.2026).

usage: source env.sh; python3 tools/tree_certify.py FAM RID [FAM RID ...]      (oder --all: alle state/tree_*.json)
1. Baumstruktur: Knoten- und Ergebniszeilen im Produktionsformat aus state/tree_<FAM>_<RID>.json, dazu die Wurzelfälle
   r.j aus data/tbnb_<FAM>/root.json; tbnb_certify.replay (UNVERÄNDERT, exakt): Fallliste gegen die corner_zones-Regel,
   jede Teilung = split_children_tied (exakt), Kinder vollständig.  partial=True: offene Knoten werden gelistet.
2. Blätter unter RID:
   'empty'       : bnb_certify.empty_class mit der vollen Kette (wie tbnb_certify.build);
   'excluded_lp' : Regel-CG-Zertifikat certs/<FAM>_<NID>_<TAG>_cert.json des Endzustands: Python-Prüfer (geändert)
                   PASS, JS-Prüfer (unverändert) PASS, Überschuss und Klassenminima gleich, SHA-256 der JS-Eingabe gleich;
                   und die Klassen des Zertifikats stimmen EXAKT mit den Knotenklassen überein (Box, Kettenanfang und
                   -ende aus der vollen Kette, Anzahl).
   sonst (offen, residual, Fehler)  -> unvollständig.
Ergebnis: certs/tree_<FAM>_<RID>_cert.json mit status PASS (alles exakt geschlossen) | INCOMPLETE | FAIL, Zählern und
den Gründen; Zeile je Baum auf stdout.
"""
import os, sys, json, glob, hashlib, time
from fractions import Fraction as F
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code'))


def prod_lines(fam, tree):
    """nodes/results im Produktionsformat aus einem Baum (wie ui_export)"""
    nodes, results = {}, {}
    for nid, nd in tree['nodes'].items():
        nodes[nid] = dict(id=nid, parent=nd['parent'], depth=nd['depth'], classes=nd['classes'])
        stt = nd['status']
        if stt == 'excluded':
            results[nid] = dict(id=nid, status='excluded_lp', final_tag=nd.get('final_tag'))
        elif stt == 'split':
            results[nid] = dict(id=nid, status='split', split=nd['split'])
        elif stt == 'empty':
            results[nid] = dict(id=nid, status='empty')
        elif stt == 'excluded_semiburns_tied':
            results[nid] = dict(id=nid, status='excluded_semiburns_tied', burns=nd.get('burns'))
        elif stt == 'excluded_physical':
            results[nid] = dict(id=nid, status='excluded_physical', physical=nd.get('physical'))
        elif stt == 'residual':
            results[nid] = dict(id=nid, status='residual')
    return nodes, results


def cert_ok(fam, nid, tag, classes, chain):
    b = '%s_%s_%s' % (fam, nid, tag)
    cf = os.path.join(SDIR, 'certs', b + '_cert.json'); vf = os.path.join(SDIR, 'certs', b + '_verify.json')
    jf = os.path.join(SDIR, 'certs', b + '_js_out.json'); jin = os.path.join(SDIR, 'certs', b + '_cert_js.json')
    if not (os.path.exists(cf) and os.path.exists(vf) and os.path.exists(jf) and os.path.exists(jin)):
        return None, 'Zertifikat fehlt oder Prüfung läuft'
    try:
        v = json.load(open(vf)); j = json.load(open(jf)); c = json.load(open(cf))
    except ValueError:
        return None, 'Prüfergebnis unvollständig'
    if v.get('status') != 'PASS' or j.get('status') != 'PASS':
        return False, 'Prüfer: Python %s, JS %s' % (v.get('status'), j.get('status'))
    if int(j['surplus']) != int(v['surplus']) or [int(x) for x in j['class_minima']] != [x['gamma'] for x in v['classes']]:
        return False, 'Python und JS weichen ab'
    if j.get('certificate_sha256') != hashlib.sha256(open(jin, 'rb').read()).hexdigest():
        return False, 'SHA-256 der JS-Eingabe weicht ab'
    if F(c['target']) != F(4675530093604551, 10**15):
        return False, 'falsches Ziel T'
    # Klassen des Zertifikats = Knotenklassen (n >= 1), exakt
    want = sorted((tuple(str(F(x)) for x in k['box']), str(chain[k['k0']][0]), str(chain[k['k1'] - 1][1]), k['n'])
                  for k in classes if k['n'] >= 1)
    got = sorted((tuple(str(F(x)) for x in k['box']), str(F(k['chain_start'])), str(F(k['chain_end'])), int(n))
                 for k, n in zip(c['classes'], c['profile']))
    if want != got:
        return False, 'Zertifikatsklassen passen nicht zum Knoten'
    return True, int(v['surplus'])


def semi_ok(b, classes):
    """SEMI-Burns/g10-Blatt (tools/burns_leaf.py): Zertifikat vorhanden und SHA-256 gleich dem Protokoll; Bindung =
    sha256(canon(Knotenklassen)) wie check_tsb (name, n, box als Bruch-Strings, k0, k1; signs muss [1] sein); die
    unabhängige Prüfung check_tsb (Pfad A + B) endete mit Exit 0 und PASS für genau dieses Zertifikat."""
    try:
        cf = os.path.join(SDIR, b['cert']); txt = open(cf, 'rb').read()
        if hashlib.sha256(txt).hexdigest() != b.get('cert_sha256'):
            return False, 'SEMI: Zertifikat-SHA weicht ab'
        for c in classes:
            if c.get('signs', [1]) != [1]:
                return False, 'SEMI: Vorzeichenstück'
        can = [dict(name=str(c.get('name', 'c')), n=int(c['n']), box=[str(F(str(v))) for v in c['box']], k0=int(c['k0']), k1=int(c['k1']))
               for c in classes]
        bind = hashlib.sha256(json.dumps(can, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        cert = json.loads(txt)
        if cert.get('binding_sha256') != bind or b.get('binding_sha256') != bind:
            return False, 'SEMI: Bindung passt nicht zum nachgespielten Knoten'
        co = json.load(open(os.path.join(os.path.dirname(cf), 'check_out.json')))
        if co.get('exit') != 0 or co['check'].get('status') != 'PASS' or co['check'].get('cert_sha256', b['cert_sha256']) != b['cert_sha256']:
            return False, 'SEMI: Prüfer nicht PASS'
        return True, None
    except (OSError, ValueError, KeyError, TypeError) as e:
        return None if isinstance(e, OSError) else False, 'SEMI: %r' % e


def phys_ok(p, classes, chain):
    """Physisches Blatt (PHYSISCHES_BLATT_BEWEIS.md, 05.10.2026): die Knotenklassen der Blattprüfung sind genau die Klassen
    des nachgespielten Knotens (Vorzeichen [1]), die Kette ist die Baumkette, beide Blattprüfer (tools/verify_physical_leaf.py,
    code/verify_physical_leaf.js) melden PASS für dieselben drei Zertifikate, deren SHA-256 die Dateien bestätigen.  Die
    Blattprüfer selbst haben die Profilherleitung, die Wandzahl-Vertreter und die Profilprüfer-Berichte (Python, JS) geprüft."""
    try:
        for c in classes:
            if c.get('signs', [1]) != [1]:
                return False, 'PHYS: Vorzeichenstück'
        can = lambda cl: sorted(json.dumps(dict(name=str(c.get('name')), n=int(c['n']), box=[str(F(str(v))) for v in c['box']], k0=int(c['k0']),
                                                 k1=int(c['k1'])), sort_keys=True) for c in cl)
        if can(json.load(open(os.path.join(SDIR, p['node_classes'])))) != can(classes):
            return False, 'PHYS: Knotenklassen der Blattprüfung weichen ab'
        ch = json.load(open(os.path.join(SDIR, p['chain'])))['full']
        if len(ch) != len(chain) or any(F(a) != F(str(e[0])) or F(b) != F(str(e[1])) for (a, b), e in zip(ch, chain)):
            return False, 'PHYS: Kette weicht ab'
        lp = json.load(open(os.path.join(SDIR, p['leaf_py']))); lj = json.load(open(os.path.join(SDIR, p['leaf_js'])))
        if lp.get('status') != 'PASS' or lj.get('status') != 'PASS':
            return False, 'PHYS: Blattprüfer nicht PASS'
        sp = [c['sha256'] for c in lp['certificates']]; sj = [c['sha256'] for c in lj['certificates']]
        if sp != sj or len(sp) != 3:
            return False, 'PHYS: Zertifikate der beiden Blattprüfer verschieden'
        for c in lp['certificates']:
            if hashlib.sha256(open(os.path.join(SDIR, c['certificate']), 'rb').read()).hexdigest() != c['sha256']:
                return False, 'PHYS: Zertifikat-SHA weicht ab'
        return True, None
    except (OSError, ValueError, KeyError, TypeError) as e:
        return None if isinstance(e, OSError) else False, 'PHYS: %r' % e


def certify(fam, rid, chain, chs):
    import tbnb_certify as tc, bnb_certify as bc
    tree = json.load(open(os.path.join(SDIR, 'state', 'tree_%s_%s.json' % (fam, rid))))
    root = json.load(open(os.path.join(SDIR, 'data', 'tbnb_' + fam, 'root.json')))
    nodes, results = prod_lines(fam, tree)
    nodes['r'] = dict(id='r', parent=None, depth=0, classes=None)
    for j, cl in enumerate(root['cases']):
        nodes.setdefault('r.%d' % j, dict(id='r.%d' % j, parent='r', depth=1, classes=cl))
    results['r'] = dict(id='r', status='cases', n=len(root['cases']), rule=root.get('case_rule'))
    rep = dict(fam=fam, root=rid, t=time.strftime('%Y-%m-%dT%H:%M:%S%z'), root_sha256=hashlib.sha256(
        open(os.path.join(SDIR, 'data', 'tbnb_' + fam, 'root.json'), 'rb').read()).hexdigest())
    try:
        leaves, openn = tc.replay(root, nodes, results, partial=True)
    except AssertionError as e:
        rep.update(status='FAIL', reason='replay: %s' % e)
        return rep
    pre = rid + '.'
    leaves = [x for x in leaves if x == rid or x.startswith(pre)]
    openn = [x for x in openn if x == rid or x.startswith(pre)]
    ex_ok, ex_wait, empty, bad, other, semi, phys = [], [], [], [], [], [], []
    surpl = []
    for nid in sorted(leaves):
        r = results[nid]; cl = nodes[nid]['classes']
        if r['status'] == 'empty':
            if any(c['n'] >= 1 and bc.empty_class(c, chs) for c in cl):
                empty.append(nid)
            else:
                bad.append([nid, 'empty nicht bestätigt'])
            continue
        if r['status'] == 'excluded_semiburns_tied':
            ok, info = semi_ok(r.get('burns') or {}, cl)
            if ok:
                ex_ok.append(nid); semi.append(nid)
            else:
                bad.append([nid, info])
            continue
        if r['status'] == 'excluded_physical':
            ok, info = phys_ok(r.get('physical') or {}, cl, chain)
            if ok is True:
                ex_ok.append(nid); phys.append(nid)
            elif ok is None:
                ex_wait.append([nid, info])
            else:
                bad.append([nid, info])
            continue
        if r['status'] == 'excluded_lp':
            ok, info = cert_ok(fam, nid, r['final_tag'], cl, chain)
            if ok is True:
                ex_ok.append(nid); surpl.append(info)
            elif ok is None:
                ex_wait.append([nid, info])
            else:
                bad.append([nid, info])
            continue
        other.append([nid, r['status']])
    orig = 0                      # Blätter, die zusätzlich der UNVERÄNDERTE Produktionsprüfer bestätigt (ohne Zusatz-Regeln)
    for nid in ex_ok:
        try:
            if json.load(open(os.path.join(SDIR, 'certs', '%s_%s_%s_verify_orig.json' % (fam, nid, results[nid]['final_tag']))))['status'] == 'PASS':
                orig += 1
        except (OSError, ValueError, KeyError):
            pass
    nodes_t = len(tree['nodes'])
    if bad:
        status = 'FAIL'
    elif not openn and not ex_wait and not other:
        status = 'PASS'
    else:
        status = 'INCOMPLETE'
    rep.update(status=status, nodes=nodes_t, leaves=len(leaves), open=len(openn), excluded_exact=len(ex_ok), excluded_waiting=len(ex_wait), orig_python_pass=orig, semiburns_tied=len(semi), physical=len(phys),
               empty=len(empty), other=other, bad=bad, min_surplus=min(surpl) if surpl else None, open_nodes=openn[:50],
               waiting=ex_wait[:50], checker='tools/tree_certify.py + code/tbnb_certify.replay (unverändert)')
    return rep


def main():
    import tbnb_certify as tc
    chain = tc.full_chain(); chs = [[str(v) for v in e] for e in chain]
    if sys.argv[1:] == ['--all']:
        pairs = []
        for p in sorted(glob.glob(os.path.join(SDIR, 'state', 'tree_*.json'))):
            b = os.path.basename(p)[5:-5]
            fam, rid = b.split('_r.', 1)[0], 'r.' + b.split('_r.', 1)[1]
            pairs.append((fam, rid))
    else:
        args = sys.argv[1:]; pairs = list(zip(args[0::2], args[1::2]))
    for fam, rid in pairs:
        rep = certify(fam, rid, chain, chs)
        out = os.path.join(SDIR, 'certs', 'tree_%s_%s_cert.json' % (fam, rid))
        tmp = out + '.tmp'
        json.dump(rep, open(tmp, 'w'), indent=1)
        os.replace(tmp, out)
        print('%-7s %-6s %-10s Knoten %s Blätter %s exakt %s wartend %s leer %s offen %s %s' % (
            fam, rid, rep['status'], rep.get('nodes'), rep.get('leaves'), rep.get('excluded_exact'), rep.get('excluded_waiting'),
            rep.get('empty'), rep.get('open'), rep.get('reason', '') or (rep.get('bad') or '')), flush=True)


if __name__ == '__main__':
    main()
