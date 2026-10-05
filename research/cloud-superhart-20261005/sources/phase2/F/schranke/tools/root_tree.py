"""Wurzelfall an der Wurzel ausgeschlossen -> Baumdatei mit genau einem Knoten (F/schranke, 03.10.2026).

usage: source env.sh; python3 tools/root_tree.py FAM RID TAG STATE.pkl [LOG1 LOG2 ...]
       (ohne LOGs: alle Runden-Logs des Wurzelfalls nach tools/root_logs.py, nach Änderungszeit)
Schreibt state/tree_<FAM>_<RID>.json mit dem einzigen Knoten RID: Klassen aus data/tbnb_<FAM>/root.json (Fall j von r.j),
status 'excluded', final_tag TAG (Zertifikat certs/<FAM>_<RID>_<TAG>_*), dazu die Rundenfolge mit CPU aus den RESULT-Zeilen
der Runden-Logs LOG1 ... in Kettenreihenfolge (abgebrochene Runden ohne RESULT: user+sys aus /usr/bin/time -l, Status
'abgebrochen') und s0 aus state/<FAM>_<RID>_s0.pkl.  Eine vorhandene Baumdatei (früherer Teilungsbaum) wird nach
state/tree_<FAM>_<RID>.json.vor_wurzelschluss_<HHMM> gesichert.  Prüfung danach unverändert: tools/tree_certify.py FAM RID.
"""
import os, sys, json, pickle, re, time, shutil
SDIR = os.environ['S']


def round_info(lp, fam, rid):
    res = None; ut = None
    for line in open(lp, errors='replace'):
        if line.startswith('RESULT '):
            res = json.loads(line[7:])
        m = re.match(r'\s*([\d.]+) real\s+([\d.]+) user\s+([\d.]+) sys', line)
        if m:
            ut = float(m.group(2)) + float(m.group(3))
        if line.startswith('CPU_SCHAETZUNG ') and ut is None:     # abgebrochene Läufe ohne time-Ausgabe: obere Schranke
            ut = float(line.split()[1])
    if res is not None:
        ftag = os.path.basename(lp)[len('round_%s_%s_' % (fam, rid)):-4]
        return dict(step=res['tag'] if ftag == res['tag'] else '%s (%s)' % (ftag, res['tag']), M=res['M'], gap=res['gap'], status=res['status'], cpu=res.get('cpu') or ut,
                    M_first=res.get('M_first'), surplus=res.get('surplus'), log=os.path.relpath(lp, SDIR))
    tag = os.path.basename(lp)[len('round_%s_%s_' % (fam, rid)):-4]
    return dict(step=tag, M=None, gap=None, status='abgebrochen', cpu=ut, log=os.path.relpath(lp, SDIR))


def main():
    fam, rid, tag, stp = sys.argv[1:5]; logs = sys.argv[5:]
    root = json.load(open(os.path.join(SDIR, 'data', 'tbnb_' + fam, 'root.json')))
    j = int(rid.split('.')[1]); cl = root['cases'][j]
    st = pickle.load(open(stp, 'rb')); h = st['hist'][-1]
    assert h.get('tag') == tag and h.get('status') == 'excluded', (h.get('tag'), h.get('status'))
    rounds = []
    s0 = os.path.join(SDIR, 'state', '%s_%s_s0.pkl' % (fam, rid))
    if os.path.exists(s0):
        m = pickle.load(open(s0, 'rb'))['meta']; h0 = st['hist'][0] if st['hist'] and 'tag' not in st['hist'][0] else {}
        rounds.append(dict(step='s0', M=m.get('M', h0.get('M')), gap=m.get('gap', h0.get('gap')), status='not_excluded',
                           cpu=m.get('cpu') or h0.get('cpu') or 0.0, log=None))
    if not logs:
        sys.path.insert(0, os.path.join(SDIR, 'tools'))
        from root_logs import root_logs
        logs = root_logs(fam, rid)
    rounds += [round_info(lp, fam, rid) for lp in logs]
    assert rounds[-1]['step'] == tag and rounds[-1]['status'] == 'excluded', rounds[-1]
    cpu = sum(r['cpu'] or 0.0 for r in rounds)
    need = st['meta'].get('need')
    now = time.strftime('%Y-%m-%dT%H:%M:%S%z')
    node = dict(id=rid, parent='r', depth=1, classes=cl, kind='root_chain', src_state=None, parent_M=None,
                steps=[dict(tag=r['step'], status=r['status'], M=r['M'], gap=r['gap']) for r in rounds], rounds=rounds,
                status='excluded', final_tag=tag, final_state=os.path.realpath(stp), M=h['M'], need=need, gap=h['gap'])
    tree = dict(fam=fam, root=rid, created=now, updated=now, host='mac', cpu_s=cpu, nodes={rid: node},
                params=dict(root_level=True, note='an der Wurzel ausgeschlossen (Regel-CG mit Spaltenbibliothek), kein Teilungsbaum'))
    out = os.path.join(SDIR, 'state', 'tree_%s_%s.json' % (fam, rid))
    if os.path.exists(out) and not json.load(open(out)).get('params', {}).get('root_level'):
        bak = out + '.vor_wurzelschluss_' + time.strftime('%H%M')
        shutil.copy2(out, bak)
        print('gesichert:', os.path.relpath(bak, SDIR))
    tmp = out + '.tmp'
    json.dump(tree, open(tmp, 'w'), indent=1)
    os.replace(tmp, out)
    for r in rounds:
        print('  %-6s %-13s M %-10s cpu %8.1f s  %s' % (r['step'], r['status'], '%.5f' % r['M'] if r['M'] is not None else '-', r['cpu'] or 0.0, r['log']))
    print('%s %s: Knoten %s ausgeschlossen in %s, Ketten-CPU %.1f s = %.2f CPU-h -> %s' % (fam, rid, rid, tag, cpu, cpu / 3600, os.path.relpath(out, SDIR)))


if __name__ == '__main__':
    main()
