"""Ergebnisse von F/schranke im Format der Familien-UI (http://127.0.0.1:8817, F/v4/ui/server.py) ablegen.

usage: source env.sh; python3 tools/ui_export.py            (idempotent; schreibt nur unter $S/ui_runs/)
Ausgabe je Familie: $S/ui_runs/schranke/tbnb_<fam>/{root.json, events.jsonl} im tbnb-Laufformat
  node r / result r (status 'cases') wie in den Produktionsdaten;
  node r.k (Klassen) + result r.k:
    status 'excluded_lp' (an der Wurzel ausgeschlossen) | 'split' (nicht ausgeschlossen; Kinder als Knoten r.k.j, offen
    oder mit eigenem Ergebnis aus dem Tiefen-Test), M, need, cg_gaps (Produktions-Folge der Punkt-CG, danach die Lücken
    nach jeder Regel-CG-Runde), cg_limit/cg_q (v4rules.extrapolate auf der ganzen Folge), cg_rounds, lp_status, cpu (CPU
    dieser Arbeit), secs, width, split, dazu method='schranke Regel-CG' und die Einzelwerte je Runde (schranke_rounds).
  Kinder r.k.j: node + result excluded_lp, sonst nur node (offen) mit Zwischenstand im Feld 'schranke'.
Zertifikate: $S/ui_runs/schranke/ledger.jsonl mit Einträgen kind 'cert' (Python exakt) und 'js' (JS exakt), src =
  realpath des Laufverzeichnisses, root = Wurzelfall, wie v4/ledger.jsonl.
"""
import os, sys, json, glob, pickle, time, hashlib
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))
from fractions import Fraction as F

OUT = os.path.join(SDIR, 'ui_runs', 'schranke')
SPLIT = [0, 'a', '3/2']


def extrapolate(gaps, qmax=0.8):
    """wie v4rules.extrapolate"""
    if not gaps:
        return None, None
    g = [gaps[i - 1] - gaps[i] for i in range(1, len(gaps))]
    if len(g) < 2:
        return gaps[-1], None
    gl, gp = g[-1], g[-2]
    if gl <= 0:
        return gaps[-1], 0.0
    if gp <= 0:
        return None, None
    q = gl / gp
    if q > qmax:
        return None, q
    return gaps[-1] - gl * q / (1 - q), q


def prod_gaps(r):
    """Produktions-Lückenfolge einer Wurzel (wie ui/server.root_gaps)"""
    if not r:
        return []
    if r.get('cg_gaps'):
        return [float(x) for x in r['cg_gaps']]
    if r.get('cg_M0') is None or r.get('need') is None:
        return []
    need = float(r['need']); g = [float(r['cg_M0']) - need]
    for h in r.get('cg_hist') or []:
        if isinstance(h, dict) and 'round' in h and h.get('M') is not None and h.get('status') in ('not_excluded', 'excluded'):
            g.append(float(h['M']) - need)
    return g


def load_state(p):
    try:
        return pickle.load(open(p, 'rb'))
    except Exception:
        return None


def chain(fam, nid):
    """Zustände einer Wurzel bzw. eines Kindes in Rundenreihenfolge: s0|I0, PR1, PR2, ..."""
    out = []
    for tag in ('s0', 'I0', 'N0'):          # N0 = umnormierter Zustand (SAT_FIX, tools/renorm.py)
        p = os.path.join(SDIR, 'state', '%s_%s_%s.pkl' % (fam, nid, tag))
        if os.path.exists(p):
            out.append((tag, p))
    k = 1
    while True:
        p = os.path.join(SDIR, 'state', '%s_%s_PR%d.pkl' % (fam, nid, k))
        if not os.path.exists(p):
            break
        out.append(('PR%d' % k, p)); k += 1
    return out


def rcpu(rec, st, tag):
    """CPU-Sekunden eines Schritts: 'cpu' im Verlauf, sonst t_price + t_first + t_lp (Regel-CG-Runde), bei I0 aus der
    RESULT-Zeile des Kind-Logs (logs/ oder logs_s17/)."""
    if rec.get('cpu'):
        return rec['cpu']
    if tag.startswith('PR') or tag.startswith('P'):      # Prozess-CPU aus der RESULT-Zeile des Runden-Logs (genauer als Wandzeit)
        fam, nid = (st.get('meta') or {}).get('fam'), rec.get('id') or (st.get('meta') or {}).get('id')
        if rec.get('fam') and rec.get('id'):
            fam, nid = rec['fam'], rec['id']
        for d in ('logs_s17', 'logs_s18', 'logs'):
            lp = os.path.join(SDIR, d, 'round_%s_%s_%s.log' % (fam, nid, tag))
            try:
                for line in open(lp):
                    if line.startswith('RESULT '):
                        c = json.loads(line[7:]).get('cpu')
                        if c:
                            return c
            except (OSError, ValueError):
                pass
    t = sum(rec.get(k) or 0 for k in ('t_price', 't_first', 't_lp'))
    if t:
        return t
    if tag == 'I0' and rec.get('fam') and rec.get('id'):
        for d in ('logs', 'logs_s17', 'logs_s18'):
            lp = os.path.join(SDIR, d, 'child_%s_%s_I0.log' % (rec['fam'], rec['id']))
            try:
                for line in open(lp):
                    if line.startswith('RESULT '):
                        return json.loads(line[7:]).get('cpu')
            except (OSError, ValueError):
                pass
    return None


def summarize(fam, nid, need_hint=None):
    """(rec, classes) einer Kette: Lücken je Schritt, Endstatus, CPU, Regeln/Punkte."""
    ch = chain(fam, nid)
    if not ch:
        return None, None
    rounds = []; cpu = 0.0; classes = None; status = None; M = None; need = None; extra = {}
    for tag, p in ch:
        st = load_state(p)
        if st is None:
            continue
        classes = st['classes']
        need = st['meta'].get('need', need) or need
        h = (st.get('hist') or [])
        if tag in ('s0',) and not h:          # restore_root: meta trägt M, gap, cpu
            m = st['meta']
            rounds.append(dict(step='s0', M=m.get('M'), gap=m.get('gap'), status='not_excluded', cpu=m.get('cpu', 0.0)))
            cpu += float(m.get('cpu') or 0.0); M = m.get('M'); need = m.get('need'); status = 'not_excluded'
            continue
        rec = h[-1] if h else {}
        step = tag
        g = rec.get('gap'); Mv = rec.get('M')
        stv = 'excluded' if rec.get('status') == 'excluded' else 'not_excluded'
        rounds.append(dict(step=step, M=Mv, gap=g, status=stv, cpu=rcpu(rec, st, tag), M_first=rec.get('M_first'), UB=rec.get('UB'),
                           surplus=rec.get('surplus'), n_new_rules=rec.get('n_new_rules'), n_new_points=rec.get('n_new_points'),
                           active_rules=rec.get('active_rules'), inherited_rules=rec.get('inherited_rules'),
                           inherited_points=rec.get('inherited_points')))
        cpu += float(rcpu(rec, st, tag) or 0.0); M = Mv; status = stv
        if need is None and rec.get('need') is not None:
            need = rec['need']
    return dict(rounds=rounds, cpu=cpu, status=status, M=M, need=need if need is not None else need_hint), classes


def certs_for(fam, nid):
    """exakte Prüfungen eines ausschließenden Zustands (certs/<fam>_<nid>_<tag>_verify.json, _js_out.json)"""
    out = None
    for vf in sorted(glob.glob(os.path.join(SDIR, 'certs', '%s_%s_*_verify.json' % (fam, nid)))):
        b = os.path.basename(vf)[:-len('_verify.json')]
        if b.endswith('_s17'):
            continue
        try:
            v = json.load(open(vf))
        except Exception:
            continue
        js = None
        jf = os.path.join(SDIR, 'certs', b + '_js_out.json')
        if os.path.exists(jf):
            try:
                j = json.load(open(jf))
                js = dict(status=j['status'], surplus=int(j['surplus']), match=(j['status'] == v['status'] and int(j['surplus']) == v['surplus']
                                                                                  and [int(x) for x in j['class_minima']] == [c['gamma'] for c in v['classes']]))
            except Exception:
                js = None
        out = dict(base=b, py=v['status'], surplus=v['surplus'], js=js, sha=v.get('certificate_sha256'), seconds=v.get('seconds'),
                   mtime=time.strftime('%Y-%m-%dT%H:%M:%S%z', time.localtime(os.path.getmtime(vf))))
    return out


def tree_path(fam, rid):
    return os.path.join(SDIR, 'state', 'tree_%s_%s.json' % (fam, rid))


def emit_tree(fam, rid, rnode, lines, ledger, rd):
    """Alle Knoten eines Baums (tools/tree_driver.py) im Produktionsformat; offene Knoten ohne Ergebniszeile (zählen in der
    UI als offen) mit Zwischenstand im Feld 'schranke'.  Ledger: Baumzertifikat (tools/tree_certify.py), nur wenn PASS
    oder FAIL."""
    try:
        tree = json.load(open(tree_path(fam, rid)))
    except (OSError, ValueError):
        return
    tn = tree['nodes']
    for nid in sorted(tn, key=lambda n: tuple(int(x) for x in n.split('.')[1:])):
        nd = tn[nid]; stt = nd['status']
        node = dict(rnode) if nid == rid else dict(id=nid, parent=nd['parent'], depth=nd['depth'], classes=nd['classes'], libs=[], warm=None)
        summ = summarize(fam, nid)[0] if nd.get('kind') == 'eval' else None
        if nd.get('kind') == 'root_chain':       # an der Wurzel geschlossen (tools/root_tree.py): Runden stehen im Knoten
            summ = dict(rounds=nd['rounds'], cpu=sum(r_.get('cpu') or 0.0 for r_ in nd['rounds']), status=stt, M=nd.get('M'), need=nd.get('need'))
        rounds = summ['rounds'] if summ else []
        gaps = [round(float(r_['gap']), 7) for r_ in rounds if r_.get('gap') is not None]
        cpu = round(summ['cpu'], 1) if summ else 0.0
        need = (summ or {}).get('need') or nd.get('need')
        if stt in ('pending', 'running', 'error', 'open_budget'):
            node['schranke'] = dict(status=stt, M=(summ or {}).get('M'), need=need, gap=gaps[-1] if gaps else None, cg_gaps=gaps,
                                    steps=[r_['step'] for r_ in rounds], cpu=cpu, err=nd.get('err'),
                                    note='Zwischenstand Regel-CG-Baum (F/schranke): %s' % stt)
            lines.append(dict(kind='node', node=node))
            continue
        lines.append(dict(kind='node', node=node))
        base = dict(id=nid, M=(summ or {}).get('M'), need=need, cg_gaps=gaps, cg_rounds=max(0, len(gaps) - 1), cpu=cpu, secs=cpu,
                    width='1/1500', method='schranke Regel-CG-Baum', schranke_rounds=rounds)
        if nd.get('renorm'):
            base['renorm'] = nd['renorm']        # SAT_FIX: beide Normierungen (Klasse, M, need vorher und nachher)
        if stt == 'excluded':
            r = dict(base, status='excluded_lp', lp_status='excluded', final_tag=nd.get('final_tag'))
        elif stt == 'split':
            r = dict(base, status='split', split=nd['split'], lp_status=None if nd.get('kind') == 'reduce' else 'not_excluded', why=nd.get('why'))
            if nd.get('kind') == 'reduce':
                r['op'] = 'reduce'
        elif stt == 'empty':
            r = dict(id=nid, status='empty', secs=0.0, cpu=0.0)
        elif stt == 'excluded_semiburns_tied':
            bl = nd.get('burns') or {}
            r = dict(id=nid, status='excluded_semiburns_tied', cert=bl.get('cert'), cert_sha256=bl.get('cert_sha256'),
                     binding_sha256=bl.get('binding_sha256'), check=bl.get('check'), cpu=bl.get('cpu') or 0.0, secs=bl.get('cpu') or 0.0,
                     method='SEMI-Burns/g10 (burns_leaf.py, check_tsb Pfad A+B)')
        elif stt == 'excluded_physical':      # 05.10.: physisches Blatt (PHYSISCHES_BLATT_BEWEIS.md), Pfade relativ zum Baumverzeichnis
            r = dict(base, status='excluded_physical', physical=nd.get('physical'),
                     method='physisches Blatt (Wandzahl-Profile; verify_physical_profile.py + verify_physical.js + Blattprüfer)')
        else:
            r = dict(base, status=stt)
        lines.append(dict(kind='result', res=r))
    cf = os.path.join(SDIR, 'certs', 'tree_%s_%s_cert.json' % (fam, rid))
    try:
        tc = json.load(open(cf))
    except (OSError, ValueError):
        return
    if tc.get('status') in ('PASS', 'FAIL'):
        t_end = time.strftime('%Y-%m-%dT%H:%M:%S%z', time.localtime(os.path.getmtime(cf)))
        ledger.append(dict(kind='cert', src=os.path.realpath(rd), root=rid, status=tc['status'], js=tc['status'] == 'PASS',
                           min_surplus=tc.get('min_surplus'), leaves=tc.get('leaves'), excluded=tc.get('excluded_exact'),
                           empty=tc.get('empty'), tag='schranke Baum %s %s' % (fam, rid), certifier_code='tools/tree_certify.py', t_end=t_end))
        if tc['status'] == 'PASS':
            ledger.append(dict(kind='js', src=os.path.realpath(rd), root=rid, status='PASS', surplus=tc.get('min_surplus'), match=True,
                               tag='schranke Baum %s %s (alle Blätter JS PASS)' % (fam, rid), t_end=t_end))


def main():
    import tbnb
    os.makedirs(OUT, exist_ok=True)
    ledger = []
    for dd in sorted(glob.glob(os.path.join(SDIR, 'data', 'tbnb_*'))):
        fam = os.path.basename(dd)[5:]
        evf = os.path.join(dd, 'events_roots.jsonl'); rjf = os.path.join(dd, 'root.json')
        if not (os.path.exists(evf) and os.path.exists(rjf)):
            continue
        nodes = {}; res = {}
        for line in open(evf):
            e = json.loads(line)
            if e['kind'] == 'node':
                nodes[e['node']['id']] = e['node']
            else:
                res[e['res']['id']] = e['res']
        troots = {i for i in nodes if i.count('.') == 1 and os.path.exists(tree_path(fam, i))}
        roots = sorted([i for i in nodes if i.count('.') == 1 and (i in troots or chain(fam, i))], key=lambda s: int(s.split('.')[1]))
        if not roots:
            continue
        rd = os.path.join(OUT, 'tbnb_' + fam); os.makedirs(rd, exist_ok=True)
        rj = json.load(open(rjf))
        rj['description'] = (rj.get('description', '') + ' | F/schranke: Regel-CG (2-aus-3-Regeln + exakte Punkte), Stand %s'
                             % time.strftime('%Y-%m-%d %H:%M'))
        json.dump(rj, open(os.path.join(rd, 'root.json'), 'w'), indent=1)
        lines = []
        if 'r' in nodes:
            lines.append(dict(kind='node', node=nodes['r']))
        if 'r' in res:
            lines.append(dict(kind='result', res=res['r']))
        for rid in roots:
            if rid in troots:
                emit_tree(fam, rid, nodes[rid], lines, ledger, rd)
                continue
            nd = dict(nodes[rid]); lines.append(dict(kind='node', node=nd))
            summ, cls = summarize(fam, rid)
            pr = res.get(rid)
            pg = prod_gaps(pr)
            need = summ['need'] if summ['need'] is not None else (pr or {}).get('need')
            my = [r_['gap'] for r_ in summ['rounds'] if r_['step'].startswith('PR') and r_.get('gap') is not None]
            base = [summ['rounds'][0]['gap']] if summ['rounds'] and summ['rounds'][0]['step'] == 's0' and not pg else []
            gaps = [round(float(x), 7) for x in (pg + base + my)]
            if pg and summ['rounds'] and summ['rounds'][0]['step'] == 's0':
                pass   # die Produktionsfolge endet mit dem rekonstruierten Wert
            lim, q = extrapolate(gaps)
            excluded = summ['status'] == 'excluded'
            kids = sorted([i for i in set(os.path.basename(p)[len(fam) + 1:].rsplit('_', 1)[0] for p in glob.glob(os.path.join(SDIR, 'state', '%s_%s.*_*.pkl' % (fam, rid))))
                           if i.count('.') == 2], key=lambda s: int(s.rsplit('.', 1)[1]))
            r = dict(id=rid, status='excluded_lp' if excluded else 'split', M=summ['M'], need=need, lp_status='excluded' if excluded else 'not_excluded',
                     cg_gaps=gaps, cg_limit=None if excluded else (round(lim, 6) if lim is not None else None), cg_q=q,
                     cg_rounds=len(gaps) - 1 if gaps else 0, cpu=round(summ['cpu'], 1), secs=round(summ['cpu'], 1), width='1/1500',
                     method='schranke Regel-CG (2-aus-3 + exakte Punkte)', pr_rounds=len(my), prod_gaps=pg, schranke_rounds=summ['rounds'])
            if not excluded:
                r['split'] = SPLIT
                r['split_note'] = 'Produktionsteilung Ring/Kern; Kinder siehe Tiefen-Test' if kids else 'nächster Schritt: Teilung (noch nicht gerechnet)'
            lines.append(dict(kind='result', res=r))
            cinfo = certs_for(fam, rid)
            if excluded and cinfo:
                ledger.append(dict(kind='cert', src=os.path.realpath(rd), root=rid, status=cinfo['py'], js=bool(cinfo['js'] and cinfo['js']['match']),
                                   min_surplus=cinfo['surplus'], leaves=1, excluded=1, tag='schranke %s %s (%s)' % (fam, rid, cinfo['base']),
                                   certifier_code='tools/verify_classprofile_rules.py', certificate_sha256=cinfo['sha'], t_end=cinfo['mtime']))
                if cinfo['js']:
                    ledger.append(dict(kind='js', src=os.path.realpath(rd), root=rid, status=cinfo['js']['status'], surplus=cinfo['js']['surplus'],
                                       match=cinfo['js']['match'], tag='schranke %s %s' % (fam, rid), t_end=cinfo['mtime']))
            if excluded:
                continue
            # Kinder: berechnete (Zustände) oder offen (nur Knoten)
            pcls = cls or nodes[rid]['classes']
            ch_classes = tbnb.split_children_tied(pcls, tuple(SPLIT))
            for j, ccls in enumerate(ch_classes):
                cid = '%s.%d' % (rid, j)
                cnode = dict(id=cid, parent=rid, depth=2, classes=ccls, libs=[], warm=None)
                cs, _ = summarize(fam, cid)
                if cs is None or cs['status'] is None:
                    lines.append(dict(kind='node', node=cnode))
                    continue
                cg = [round(float(r_['gap']), 7) for r_ in cs['rounds'] if r_.get('gap') is not None]
                if cs['status'] != 'excluded':
                    # nicht ausgeschlossen: KEINE Ergebniszeile, damit der Knoten in der UI offen zählt (eine Teilung ist
                    # noch nicht gerechnet); der Zwischenstand der Regel-CG steht im Knoten (Feld 'schranke').
                    cnode['schranke'] = dict(status='not_excluded', M=cs['M'], need=cs['need'], gap=cg[-1] if cg else None, cg_gaps=cg,
                                             steps=[r_['step'] for r_ in cs['rounds']], cpu=round(cs['cpu'], 1),
                                             note='Zwischenstand Regel-CG (F/schranke): nicht ausgeschlossen, Teilung noch nicht gerechnet')
                    lines.append(dict(kind='node', node=cnode))
                    continue
                lines.append(dict(kind='node', node=cnode))
                cr = dict(id=cid, status='excluded_lp', M=cs['M'], need=cs['need'], lp_status='excluded',
                          cg_gaps=cg, cg_rounds=max(0, len(cg) - 1), cpu=round(cs['cpu'], 1), secs=round(cs['cpu'], 1), width='1/1500',
                          method='schranke Kind mit vererbten Bahnen (I0) + Regel-CG', schranke_rounds=cs['rounds'])
                lines.append(dict(kind='result', res=cr))
        with open(os.path.join(rd, 'events.jsonl'), 'w') as fh:
            for l in lines:
                fh.write(json.dumps(l, default=str) + '\n')
        print(fam, 'Wurzelfälle', roots)
    with open(os.path.join(OUT, 'ledger.jsonl'), 'w') as fh:
        for l in ledger:
            fh.write(json.dumps(l, default=str) + '\n')
    # driver.log im Format der UI (Zeitstempel 25 Zeichen, dann ' RES ' / ' CERT '): je abgeschlossene Runde und Zertifikat
    import datetime
    ts = lambda t: datetime.datetime.fromtimestamp(t).astimezone().isoformat(timespec='seconds')
    ev = []
    for p in glob.glob(os.path.join(SDIR, 'state', '*.pkl')):
        b = os.path.basename(p)[:-4]
        import re
        m = re.match(r'(f\d+_c\d)_(r(?:\.\d+)+)_(\w+)$', b)
        if not m or m.group(3) in ('s0_mac',):
            continue
        st = load_state(p)
        if st is None:
            continue
        h = st.get('hist') or []
        rec = h[-1] if h else st.get('meta', {})
        stv = rec.get('status', 'not_excluded'); g = rec.get('gap'); cpu = rcpu(rec, st, m.group(3))
        txt = 'RES tbnb_%s %s %s %s M=%s gap=%s cpu=%ss' % (m.group(1), m.group(2), m.group(3), stv,
                                                            ('%.5f' % rec['M']) if rec.get('M') is not None else '?',
                                                            ('%+.4f' % g) if g is not None else '?', int(cpu) if cpu else '?')
        ev.append((os.path.getmtime(p), txt))
    for vf in glob.glob(os.path.join(SDIR, 'certs', '*_verify.json')):
        b = os.path.basename(vf)[:-len('_verify.json')]
        if b.endswith('_s17'):
            continue
        try:
            v = json.load(open(vf))
        except Exception:
            continue
        jf = os.path.join(SDIR, 'certs', b + '_js_out.json'); js = '?'
        if os.path.exists(jf):
            try:
                js = json.load(open(jf))['status']
            except Exception:
                pass
        ev.append((os.path.getmtime(vf), 'CERT %s Python %s Überschuss %d, JS %s' % (b, v.get('status'), v.get('surplus', 0), js)))
    ev.sort()
    with open(os.path.join(OUT, 'driver.log'), 'w') as fh:
        for t, txt in ev:
            fh.write('%s %s\n' % (ts(t), txt))
    print('ledger', len(ledger), 'Einträge;', OUT)


if __name__ == '__main__':
    main()
