"""Gesamtübersicht aller Knoten von F/schranke als Markdown-Block in RESULT.md (F/schranke, 01.10.2026).

usage: source env.sh; python3 tools/result_tables.py        (ersetzt den Block zwischen den Markern in RESULT.md)
Quellen: state/<fam>_<id>_<tag>.pkl (Runden), certs/<b>_verify.json + _js_out.json (exakte Prüfung), certs/<b>.lock
(Prüfung läuft), data/tbnb_<fam>/events_roots.jsonl (Klassen, Produktionswerte), ui_runs/schranke/status.json (läuft).
Alle Lücken sind Float-LP-Werte (NUMERISCH); „exakt PASS/PASS“ = Python-Prüfer (geändert) und JS-Prüfer (unverändert)
bitgleich = VERIFIZIERT-EXAKT.
"""
import os, sys, re, json, glob, time
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'tools'))
import ui_export as ux

BEGIN = '<!-- AUTO-STAND:BEGIN (tools/result_tables.py, nicht von Hand ändern) -->'
END = '<!-- AUTO-STAND:END -->'


def de(x, nd=3, sign=True):
    if x is None:
        return '–'
    s = ('%+.*f' if sign else '%.*f') % (nd, x)
    return s.replace('-', '−').replace('.', ',')


def profile(classes):
    out = []
    for c in classes or []:
        name, n = (c['name'], c['n']) if isinstance(c, dict) else (c[0], c[1])
        out.append('%s %d' % (name, n))
    return ', '.join(out)


def node_key(nid):
    return tuple(int(x) for x in nid.split('.')[1:])


def running():
    try:
        st = json.load(open(os.path.join(SDIR, 'ui_runs', 'schranke', 'status.json')))
    except (OSError, ValueError):
        return {}
    if time.time() - st.get('epoch', 0) > 300:
        return {}
    return {(r['job'][5:], r['node']): r['what'] for r in st.get('running', [])}


def cert_text(fam, nid, tag):
    b = '%s_%s_%s' % (fam, nid, tag)
    vf = os.path.join(SDIR, 'certs', b + '_verify.json')
    if os.path.exists(vf):
        c = ux.certs_for(fam, nid)
        if c and c['base'] == b:
            js = c['js']
            if js and js['match'] and c['py'] == 'PASS':
                return 'PASS/PASS', c['surplus']
            return '%s/%s' % (c['py'], (js or {}).get('status', 'läuft')), c['surplus']
    if os.path.isdir(os.path.join(SDIR, 'certs', b + '.lock')):
        return 'läuft', None
    return 'ausstehend', None


def main():
    run = running()
    rows = []; nzu = nzu_exakt = nopen = 0; cpu_total = 0.0
    for dd in sorted(glob.glob(os.path.join(SDIR, 'data', 'tbnb_*')), key=lambda p: (len(p), p)):
        fam = os.path.basename(dd)[5:]
        evf = os.path.join(dd, 'events_roots.jsonl')
        if not os.path.exists(evf):
            continue
        nodes, res = {}, {}
        for line in open(evf):
            e = json.loads(line)
            if e['kind'] == 'node':
                nodes[e['node']['id']] = e['node']
            else:
                res[e['res']['id']] = e['res']
        ids = set()
        for p in glob.glob(os.path.join(SDIR, 'state', fam + '_r.*.pkl')):
            m = re.match(r'(r(?:\.\d+)+)_(s0|I0|PR\d+)$', os.path.basename(p)[len(fam) + 1:-4])
            if m:
                ids.add(m.group(1))
        ids |= {nid for (f, nid) in run if f == fam}
        troots = {os.path.basename(p)[len('tree_') + len(fam) + 1:-5] for p in glob.glob(os.path.join(SDIR, 'state', 'tree_%s_r.*.json' % fam))}
        ids = {i for i in ids if not any(i == t or i.startswith(t + '.') for t in troots)}
        for nid in sorted(ids, key=node_key):
            summ, cls = ux.summarize(fam, nid)
            what = run.get((fam, nid))
            if summ is None:
                if what:
                    rows.append((fam, nid, profile((nodes.get(nid) or {}).get('classes')), '–', '–', '–', 'läuft: ' + what, '–', '–'))
                continue
            rs = summ['rounds']
            start = '–'
            steps = []
            for r_ in rs:
                if r_['step'] == 's0':
                    st0 = ux.load_state(os.path.join(SDIR, 'state', '%s_%s_s0.pkl' % (fam, nid)))
                    fresh = st0 is not None and 'M' not in st0['meta']      # fresh_root: nur Basis-LP, keine Produktions-CG
                    g0 = r_.get('gap')
                    if g0 is None and r_.get('M') is not None and summ['need'] is not None:
                        g0 = r_['M'] - summ['need']
                    pg = ux.prod_gaps(res.get(nid) or {})
                    if fresh:
                        start = '%s (Basis-LP)' % de(g0)
                    else:
                        start = '%s (Prod.)' % de(pg[-1] if pg else g0)
                    continue
                steps.append('%s %s' % (r_['step'], de(r_['gap'])))
            last = rs[-1]
            excl = summ['status'] == 'excluded'
            if excl:
                nzu += 1
                stand = '**zu** (%s)' % last['step']
                ex, sur = cert_text(fam, nid, last['step'])
                if ex == 'PASS/PASS':
                    nzu_exakt += 1
                exakt = ex + ('' if sur is None else ' (%s)' % format(sur, ',').replace(',', ' '))
            else:
                nopen += 1
                stand = 'offen'
                exakt = '–'
            if what:
                stand += '; läuft: ' + what
            cls_txt = profile(cls if cls is not None else (nodes.get(nid) or {}).get('classes'))
            cpu_h = summ['cpu'] / 3600.0
            cpu_total += cpu_h
            rows.append((fam, nid, cls_txt, str(summ['need'] if summ['need'] is not None else '–'), start, ' · '.join(steps) or '–', stand, exakt,
                         de(cpu_h, 2, sign=False) + ' h'))
    t = time.strftime('%d.%m.%Y, %H:%M')
    out = [BEGIN, '', '### 7.7 Gesamtübersicht (automatisch erzeugt, Stand %s)' % t, '',
           'Erzeugt von `tools/result_tables.py` aus `state/`, `certs/` und dem Laufstatus. Lücke = M − need im Float-LP (NUMERISCH). '
           '„exakt PASS/PASS“: geänderter Python-Prüfer und unveränderter JS-Prüfer bitgleich (VERIFIZIERT-EXAKT), in Klammern der exakte '
           'Überschuss in Einheiten. CPU: Prozess-CPU aller Schritte am Knoten (Rekonstruktion bzw. Basis-LP und Runden, aus den RESULT-Zeilen der Logs, sonst Wandzeit), ohne Prüfungen.', '',
           '**Summe:** %d Knoten ausgeschlossen, davon %d exakt bestätigt; %d offen; %s CPU-h in den Knoten.' % (nzu, nzu_exakt, nopen, de(cpu_total, 1, sign=False)), '',
           '| Familie | Knoten | Klassen | need | Start | Runden (Lücke danach) | Stand | exakt | CPU |',
           '|---|---|---|---:|---:|---|---|---|---:|']
    for r in rows:
        out.append('| ' + ' | '.join(r) + ' |')
    out += ['', END]
    block = '\n'.join(out)
    blk2 = tree_block(None, run, t)            # erst alles berechnen, dann unter Sperre lesen, einsetzen, schreiben
    blk3 = burns_block(t)
    p = os.path.join(SDIR, 'RESULT.md')
    import fcntl
    with open(p + '.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)         # dieselbe Sperre nehmen Hand-Änderungen (Wettlauf vom 02.10. 10:28)
        s = open(p).read()
        if BEGIN in s and END in s:
            a = s.index(BEGIN); b = s.index(END) + len(END)
            s = s[:a] + block + s[b:]
        else:
            anchor = '## 8. Ablage der Ergebnisse'
            a = s.index(anchor)
            s = s[:a] + block + '\n\n' + s[a:]
        if blk2 is not None and TB in s and TE in s:
            a = s.index(TB); b = s.index(TE) + len(TE)
            s = s[:a] + blk2 + s[b:]
        if BB in s and BE in s:
            a = s.index(BB); b = s.index(BE) + len(BE)
            s = s[:a] + blk3 + s[b:]
        tmp = p + '.tmp'
        open(tmp, 'w').write(s)
        os.replace(tmp, p)
    print('%s: %d Zeilen, zu %d (exakt %d), offen %d' % (t, len(rows), nzu, nzu_exakt, nopen))


BB = '<!-- AUTO-BURNS:BEGIN (tools/result_tables.py, nicht von Hand ändern) -->'
BE = '<!-- AUTO-BURNS:END -->'


def burns_block(t):
    """§10.3: Hauptlauf der Burns-Randgeschwister je Kategorie (Bäume ab dem Geschwister, tools/tree_driver.py --burns)"""
    cat = {}
    try:
        for line in open(os.path.join(SDIR, 'burns', 'data', 'stage3_all.txt')):
            f, i, c = line.split(); cat[(f, i)] = c
    except OSError:
        return BB + '\n' + BE
    agg = {}
    for (f, i), c in cat.items():
        a = agg.setdefault(c, dict(n=0, started=0, closed=0, nodes=0, semi=0, empty=0, excl=0, carve=0, open=0))
        a['n'] += 1
        p = os.path.join(SDIR, 'state', 'tree_%s_%s.json' % (f, i))
        if not os.path.exists(p):
            continue
        try:
            tn = json.load(open(p))['nodes']
        except ValueError:
            continue
        a['started'] += 1; a['nodes'] += len(tn)
        st = [n['status'] for n in tn.values()]
        a['semi'] += st.count('excluded_semiburns_tied'); a['empty'] += st.count('empty'); a['excl'] += st.count('excluded') + st.count('excluded_physical')
        a['carve'] += sum(1 for n in tn.values() if n.get('why') == 'carve')
        op = sum(1 for x in st if x in ('pending', 'running', 'error', 'open_budget', 'residual'))
        a['open'] += op
        if op == 0 and tn:
            a['closed'] += 1
    rows = ['| %s | %d | %d | **%d** | %d | %d | %d | %d | %d | %d |' % (c, a['n'], a['started'], a['closed'], a['nodes'], a['excl'], a['empty'], a['semi'],
                                                                       a['carve'], a['open'])
            for c, a in sorted(agg.items(), key=lambda x: ['FAR', 'MID', 'BAND', 'OUT', 'NEAR'].index(x[0]) if x[0] in ['FAR', 'MID', 'BAND', 'OUT', 'NEAR'] else 9)]
    tot = [sum(a[k] for a in agg.values()) for k in ('n', 'started', 'closed', 'nodes', 'excl', 'empty', 'semi', 'carve', 'open')]
    rows.append('| **Summe** | %d | %d | **%d** | %d | %d | %d | %d | %d | %d |' % tuple(tot))
    out = [BB, '', '### 10.3 Hauptlauf Burns-Randgeschwister (automatisch erzeugt, Stand %s)' % t, '',
           'Je Kategorie: Geschwister, davon gestartet und im LP/SEMI vollständig geschlossen (alle Blätter zu; exakte Prüfung getrennt), Knoten, '
           'Blätter (LP ausgeschlossen, leer, SEMI/g10), Fenster-Schnitte, offene Knoten. NUMERISCH bis zur exakten Baumprüfung.', '',
           '| Kategorie | Geschwister | gestartet | geschlossen | Knoten | LP-Blätter | leer | SEMI/g10 | Fenster-Schnitte | offen |',
           '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|'] + rows + ['', BE]
    return '\n'.join(out)


TB = '<!-- AUTO-BAEUME:BEGIN (tools/result_tables.py, nicht von Hand ändern) -->'
TE = '<!-- AUTO-BAEUME:END -->'


def host_label(h):
    h = h or '?'
    if h.startswith('ubuntu-128gb'):
        return 's18'
    if 'Mac' in h or h.endswith('.local'):
        return 'Mac'
    return 's17' if h.startswith('ubuntu') else h[:8]


def tree_block(s, run, t):
    """§9: eine Zeile je Wurzelfall mit Baum (tools/tree_driver.py), Zertifikatsstatus aus tools/tree_certify.py.
    s = None: nur den Block (TB ... TE) zurückgeben."""
    if s is not None and (TB not in s or TE not in s):
        return s
    rows = []; tot = dict(PASS=0, INCOMPLETE=0, FAIL=0, none=0); cpu_all = 0.0; nodes_all = 0
    sat = dict(degen=0, lp=0, other=0, geo=0)          # SAT_FIX: entartete Knoten, umnormiert, danach geometrisch geteilt
    for tp in sorted(glob.glob(os.path.join(SDIR, 'state', 'tree_*.json')), key=lambda p: (int(re.match(r'tree_f(\d+)_c(\d)', os.path.basename(p)).group(1)),
                                                                                         os.path.basename(p)[:12], node_key(os.path.basename(p).split('_', 3)[3][:-5]))):
        try:
            tree = json.load(open(tp))
        except ValueError:
            continue
        fam, rid = tree['fam'], tree['root']; tn = tree['nodes']
        if rid.count('.') > 1:          # Teilbaum-Wurzeln (Burns-Geschwister, f10_c4-Teilbäume, Tests) -> eigener Block §10.3
            continue
        for n in tn.values():
            if n.get('renorm'):
                sat['degen'] += 1
                if n['renorm'].get('used') == 'lp':
                    sat['lp'] += 1
                    if n.get('why') == 'degenerate':
                        sat['geo'] += 1
                else:
                    sat['other'] += 1
        st = {}
        for n in tn.values():
            st[n['status']] = st.get(n['status'], 0) + 1
        cpu = 0.0
        for nid, n in tn.items():
            if n.get('kind') == 'eval' and n['status'] not in ('pending',):
                sm = ux.summarize(fam, nid)[0]
                if sm:
                    cpu += sm['cpu'] / 3600.0
            elif n.get('kind') == 'root_chain':      # an der Wurzel geschlossen (tools/root_tree.py): Runden-CPU im Knoten
                cpu += sum(r_.get('cpu') or 0.0 for r_ in n.get('rounds', [])) / 3600.0
        cpu_all += cpu; nodes_all += len(tn)
        rn = tn.get(rid, {})
        steps = ' · '.join('%s %s' % (x['tag'], de(x.get('gap'))) for x in rn.get('steps', []) if x.get('gap') is not None) or '–'
        try:
            tc = json.load(open(os.path.join(SDIR, 'certs', 'tree_%s_%s_cert.json' % (fam, rid))))
        except (OSError, ValueError):
            tc = {}
        cs = tc.get('status') or 'none'
        tot[cs] = tot.get(cs, 0) + 1
        leaves = st.get('excluded', 0) + st.get('empty', 0) + st.get('excluded_physical', 0)     # 05.10.: physische Blätter zählen als zu
        opn = st.get('pending', 0) + st.get('running', 0) + st.get('error', 0) + st.get('open_budget', 0) + st.get('residual', 0)
        what = sorted({w for (f, nid), w in run.items() if f == fam and (nid == rid or nid.startswith(rid + '.'))})
        if cs == 'PASS':
            stand = '**zu, exakt**'
        elif opn == 0 and leaves:
            stand = 'zu (LP); Prüfung %s' % ('läuft' if tc.get('excluded_waiting') else cs)
        else:
            stand = 'offen: %d Knoten' % opn + ('; läuft: ' + ', '.join(what[:3]) if what else '')
        if st.get('error'):
            stand += '; **Fehler %d**' % st['error']
        cls = profile(rn.get('classes'))
        ex = '%s/%s' % (tc.get('excluded_exact', 0), leaves) if tc else '–'
        rows.append('| %s | %s | %s | %s | %d (zu %d, leer %d, offen %d) | %s | %s | %s | %s h |' % (
            fam, rid, host_label(tree.get('host', '?')), cls, len(tn), st.get('excluded', 0) + st.get('excluded_physical', 0), st.get('empty', 0), opn, steps, stand,
            ('%s, Blätter exakt %s' % (cs, ex)) if cs != 'none' else '–', de(cpu, 2, sign=False)))
    out = [TB, '', '### 9.2 Stand je Wurzelfall (automatisch erzeugt, Stand %s)' % t, '',
           '**Summe:** %d Bäume, davon %d exakt geschlossen (PASS), %d unvollständig, %d FAIL, %d noch ohne Prüfung; %d Knoten; %s CPU-h in den Knoten.'
           % (len(rows), tot.get('PASS', 0), tot.get('INCOMPLETE', 0), tot.get('FAIL', 0), tot.get('none', 0), nodes_all, de(cpu_all, 1, sign=False)), '',
           '**Umnormierung (SAT_FIX, ab 22:45):** %d exakt entartete Knoten; davon %d umnormiert (LP übernommen), %d nicht '
           '(keine Zielklasse, Zeitlimit oder Fehler: altes Verhalten); nach der Umnormierung noch geometrisch geteilt: %d.'
           % (sat['degen'], sat['lp'], sat['other'], sat['geo']), '',
           '| Familie | Wurzel | Rechner | Klassen | Knoten | Wurzel: Runden (Lücke) | Stand | Baumzertifikat | CPU |',
           '|---|---|---|---|---|---|---|---|---:|'] + rows + ['', TE]
    if s is None:
        return '\n'.join(out)
    a = s.index(TB); b = s.index(TE) + len(TE)
    return s[:a] + '\n'.join(out) + s[b:]


if __name__ == '__main__':
    main()
