"""Kettenbeobachter: Ausschau nach Ketten, die wir nicht schließen können -- mögliche echte Packungen (F/schranke, 02.10.2026).

usage: source env.sh; python3 tools/chain_watch.py [--max 40] [--budget 25] [--par 2]
Durchsucht alle Bäume (state/tree_*.json, vom Mac-Abgleich) nach offenen Knoten in verdächtigen Ketten:
  S1  stagnierende Kette: mindestens 3 geteilte Vorfahren in Folge (ab der Baumwurzel abwärts bis zum Knoten), deren
      Lücke nach dem letzten LP-Schritt jeweils < 0,03 ist -- das LP trennt dort nicht mehr;
  S2  entartete Kette: mindestens 3 Vorfahren in Folge geometrisch wegen Entartung geteilt ('degenerate');
  S3  Familienmitglied im Knoten (Burns-Schritt 'near');
  S4  LP-Lücke <= 0, aber nicht ausgeschlossen (die Gegenprüfung über die vollen Ketten scheitert).
Für jeden neuen verdächtigen Knoten läuft der e3-Zensus (burns/src/e3/code/e3_minL.py, nur gelesen kopiert): FLOAT-
Suche nach der kleinsten Seite L einer Konfiguration im Knoten (nearpack, Saat = Burns-Schatten der Familie bzw. von
f11_c3), die beste Konfiguration wird exakt nachgeprüft (exact_ok).  exact_ok + L ist eine EXAKTE obere Schranke für das
kleinste L des Knotens; „nichts darunter gefunden“ ist nur FLOAT.
ALARM, wenn L <= T mit exact_ok: dann zusätzlich der unabhängige Prüfer e3_verify_conf.py; Datei burns/ALARM_<...>.json.
Ergebnis: burns/data/watch.jsonl (je Prüfung eine Zeile) und burns/data/watch_summary.json.
"""
import os, sys, json, glob, time, subprocess, argparse, hashlib
from concurrent.futures import ThreadPoolExecutor
SDIR = os.environ['S']; PY = os.environ['PY']
B = os.path.join(SDIR, 'burns'); E3 = os.path.join(B, 'src', 'e3')
T = 4.675530093604551
SHADOW = {'f10_c4': 'burns_f10c4_exact.json'}


def chain(tn, nid):
    out = []
    p = tn.get(nid, {}).get('parent')
    while p in tn:
        out.append(tn[p]); p = tn[p].get('parent')
    return out                      # Vorfahren, nächster zuerst


def suspicious(tn, n):
    why = []
    anc = chain(tn, n['id'])
    k = 0
    for a in anc:
        if a['status'] == 'split' and a.get('gap') is not None and a['gap'] < 0.03:
            k += 1
        else:
            break
    if k >= 3:
        why.append('S1:%d' % k)
    k = 0
    for a in anc:
        if a.get('why') == 'degenerate':
            k += 1
        else:
            break
    if k >= 3:
        why.append('S2:%d' % k)
    if (n.get('burns') or {}).get('status') in ('leaf_fail', 'check_fail') and ((n['burns'].get('leaf') or {}).get('members_in_chart') or 0) + \
            ((n['burns'].get('leaf') or {}).get('members_out_of_chart') or 0) > 0:
        why.append('S3')
    if n.get('gap') is not None and n['gap'] <= 0 and n['status'] not in ('excluded',):
        why.append('S4')
    return why


def census(fam, nid, classes, budget):
    key = hashlib.sha256(('%s %s' % (fam, nid)).encode()).hexdigest()[:16]
    wd = os.path.join(B, 'tmp', 'watch'); os.makedirs(wd, exist_ok=True)
    nf = os.path.join(wd, '%s.nodes.json' % key); of = os.path.join(wd, '%s.out.jsonl' % key)
    json.dump({nid: classes}, open(nf, 'w'))
    if os.path.exists(of):
        os.remove(of)
    sh = os.path.join(E3, 'data', SHADOW.get(fam, 'burns_f11c3_exact.json'))
    cmd = ['nice', '-n', '10', PY, os.path.join(E3, 'code', 'e3_minL.py'), nf, nid, sh, str(budget), of]
    try:
        subprocess.run(cmd, capture_output=True, text=True, timeout=budget * 6 + 120, cwd=os.path.join(E3, 'code'))
        rec = json.loads(open(of).read().strip().splitlines()[-1])
    except Exception as e:
        return dict(error=repr(e)[:200])
    return {k: rec.get(k) for k in ('best_L', 'L_minus_T', 'exact_ok', 'secs', 'nmbh')} | dict(conf_file=of)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--max', type=int, default=40); ap.add_argument('--budget', type=float, default=25); ap.add_argument('--par', type=int, default=2)
    a = ap.parse_args()
    wl = os.path.join(B, 'data', 'watch.jsonl')
    done = set()
    if os.path.exists(wl):
        for line in open(wl):
            try:
                d = json.loads(line); done.add((d['fam'], d['id']))
            except ValueError:
                pass
    cands = []
    for p in glob.glob(os.path.join(SDIR, 'state', 'tree_*.json')):
        try:
            t = json.load(open(p))
        except ValueError:
            continue
        tn = t['nodes']
        for n in tn.values():
            if n['status'] not in ('pending', 'running', 'error', 'open_budget', 'residual'):
                continue
            if (t['fam'], n['id']) in done:
                continue
            why = suspicious(tn, n)
            if why:
                cands.append((len(why), n.get('depth', 0), t['fam'], t['root'], n['id'], n['classes'], why))
    cands.sort(key=lambda x: (-x[0], -x[1]))
    todo = cands[:a.max]
    res = []

    def work(c):
        _, _, fam, root, nid, classes, why = c
        r = census(fam, nid, classes, a.budget)
        rec = dict(t=time.strftime('%Y-%m-%dT%H:%M:%S%z'), fam=fam, tree=root, id=nid, why=why, **r)
        if r.get('exact_ok') and r.get('best_L') is not None and r['best_L'] <= T:
            # ALARM: unabhängige exakte Prüfung der Konfiguration (Packung + Knotenzugehörigkeit)
            q = subprocess.run([PY, os.path.join(E3, 'code', 'e3_verify_conf.py'), r['conf_file'],
                                os.path.join(B, 'tmp', 'watch', os.path.basename(r['conf_file']).replace('.out.jsonl', '.nodes.json'))],
                               capture_output=True, text=True, timeout=600)
            rec['alarm'] = True; rec['verify_conf_exit'] = q.returncode; rec['verify_conf_tail'] = q.stdout[-400:]
            json.dump(rec, open(os.path.join(B, 'ALARM_%s_%s.json' % (fam, hashlib.sha256(nid.encode()).hexdigest()[:12])), 'w'), indent=1)
        return rec

    with ThreadPoolExecutor(max_workers=a.par) as ex:
        for rec in ex.map(work, todo):
            res.append(rec)
            with open(wl, 'a') as fh:
                fh.write(json.dumps(rec) + '\n')
    allr = [json.loads(l) for l in open(wl)] if os.path.exists(wl) else []
    ok = [r for r in allr if r.get('exact_ok') and r.get('best_L') is not None]
    summ = dict(t=time.strftime('%Y-%m-%dT%H:%M:%S%z'), geprueft=len(allr), kandidaten_offen=len(cands) - len(todo),
                alarme=sum(1 for r in allr if r.get('alarm')),
                unter_0_005=sum(1 for r in ok if r['L_minus_T'] < 0.005), unter_0_01=sum(1 for r in ok if r['L_minus_T'] < 0.01),
                unter_0_03=sum(1 for r in ok if r['L_minus_T'] < 0.03),
                min_L_minus_T=min((r['L_minus_T'] for r in ok), default=None))
    json.dump(summ, open(os.path.join(B, 'data', 'watch_summary.json'), 'w'), indent=1)
    print('WATCH %s neu geprüft %d, Kandidaten offen %d, Alarme %d, min L-T %s' % (summ['t'], len(res), summ['kandidaten_offen'], summ['alarme'],
                                                                                summ['min_L_minus_T']), flush=True)


if __name__ == '__main__':
    main()
