"""Wurzeldaten für eine Liste von Wurzelfällen vorbereiten (F/schranke, 01.10.2026).  Liest nur fremde Verzeichnisse.

usage: source env.sh; python3 tools/prep_list.py LISTE.json [--ui http://127.0.0.1:8818]
LISTE.json: {"roots": [{"fam": .., "root": ..}, ...]} (Format von v4/docs/verfuegbare_wurzelfaelle.json).
Je Wurzelfall wird die Quelle genommen, die die UI für ihn anzeigt (Feld 'src' von /api/overview = '<kind>:<Pfad
relativ zu F>'), und tools/make_fresh_data.py FAM ID QUELLE aufgerufen.  Fälle ohne Quelle werden gemeldet.
Ausgabe: Tabelle und $S/tmp/prep_list_result.json.
"""
import os, sys, json, subprocess, urllib.request, argparse
SDIR = os.environ['S']; PY = os.environ['PY']
F = os.path.dirname(SDIR)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('liste'); ap.add_argument('--ui', default='http://127.0.0.1:8818')
    a = ap.parse_args()
    lst = json.load(open(a.liste))['roots']
    ov = json.load(urllib.request.urlopen(a.ui + '/api/overview', timeout=120))
    src = {}
    for fam in ov['fams']:
        for r in fam['roots']:
            src[(fam['fam'], r['id'])] = r.get('src')
    out = []
    for e in lst:
        key = src.get((e['fam'], e['root']))
        if not key or ':' not in key:
            out.append(dict(fam=e['fam'], root=e['root'], ok=False, msg='keine Quelle in der UI'))
            print('%-7s %-5s KEINE QUELLE' % (e['fam'], e['root']), flush=True)
            continue
        d = os.path.normpath(os.path.join(F, key.split(':', 1)[1]))
        r = subprocess.run([PY, os.path.join(SDIR, 'tools', 'make_fresh_data.py'), e['fam'], e['root'], d], capture_output=True, text=True)
        ok = r.returncode == 0
        msg = (r.stdout.strip() or r.stderr.strip().splitlines()[-1] if (r.stdout.strip() or r.stderr.strip()) else '')[:300]
        out.append(dict(fam=e['fam'], root=e['root'], ok=ok, src=d, msg=msg))
        print('%-7s %-5s %s %s' % (e['fam'], e['root'], 'ok ' if ok else 'FEHLER', msg[:160]), flush=True)
    json.dump(out, open(os.path.join(SDIR, 'tmp', 'prep_list_result.json'), 'w'), indent=1)
    print('fertig: %d ok, %d ohne Daten/Fehler' % (sum(o['ok'] for o in out), sum(not o['ok'] for o in out)))


if __name__ == '__main__':
    main()
