"""Laufende Jobs von F/schranke auf allen Rechnern für die UI-Kopie (Port 8818) erfassen (F/schranke, 01.10.2026).

usage: { echo HOST s17; ssh s17 'ps -eo etimes,args; echo MEMFREE ..'; echo HOST mac; ps -Ao etime,args; ... } | python3 tools/ui_status.py
Eingabe: Blöcke, jeder beginnt mit 'HOST <name>'; darin Prozesszeilen '<Laufzeit> <args>' (Laufzeit in Sekunden oder im
ps-Format [[dd-]hh:]mm:ss) und optional 'MEMFREE <GB>'.
Ausgabe je Rechner: $S/ui_runs/schranke/status_<name>.json
  {t, epoch, host, alive: true, running: [{job: 'tbnb_<fam>', node, what, since}], certifying: [...], npar, mem_gb}
Zuordnung: rulecg.py state/<fam>_<id>_<tag>.pkl <neu>         -> Knoten <id>, 'Regel-CG <neu>'
           child_init.py state/<fam>_<pid>_<tag>.pkl ... --k K -> Knoten <pid>.K, 'Kind I0 (vererbte Bahnen)'
           node_init.py --fam F --id NID                      -> Knoten NID, 'Knoten I0 (vererbte Bahnen)'
           restore_root.py / fresh_root.py <fam> <id>          -> 'Rekonstruktion' / 'Basis-LP (frisch)'
           export_rules / verify_classprofile_rules / verify_box.js certs/<fam>_<id>_<tag>... -> Zertifizierung
Nur Prozesse der eigenen Werkzeuge (tools/...) zählen; Produktionsprozesse auf dem Mac haben andere Pfade.
"""
import os, sys, re, json, time
SDIR = os.environ['S']
OUTD = os.path.join(SDIR, 'ui_runs', 'schranke')
ST = re.compile(r'state/(f\d+_c\d)_(r(?:\.\d+)+)_(\w+)\.pkl')
CE = re.compile(r'certs/(f\d+_c\d)_(r(?:\.\d+)+)_(\w+?)_cert')


def secs(tok):
    if tok.isdigit():
        return int(tok)
    d = 0
    if '-' in tok:
        dd, tok = tok.split('-', 1); d = int(dd)
    parts = [int(x) for x in tok.split(':')]
    while len(parts) < 3:
        parts.insert(0, 0)
    return d * 86400 + parts[0] * 3600 + parts[1] * 60 + parts[2]


def parse(lines):
    run = []; cert = []; mem = None
    for line in lines:
        line = line.strip()
        if line.startswith('MEMFREE '):
            try:
                mem = float(line.split()[1])
            except (ValueError, IndexError):
                pass
            continue
        parts = line.split(None, 1)
        if len(parts) < 2:
            continue
        try:
            et = secs(parts[0])
        except ValueError:
            continue
        args = parts[1]
        a0 = args.split()[0]
        if '/usr/bin/time' in a0 or a0.endswith('bash') or a0.endswith('zsh') or 'tools/' not in args:
            continue
        if 'tools/rulecg.py' in args:
            m = ST.search(args)
            if m:
                toks = args.split()
                tag = toks[toks.index(m.group(0)) + 1] if m.group(0) in toks and toks.index(m.group(0)) + 1 < len(toks) else '?'
                run.append(dict(job='tbnb_' + m.group(1), node=m.group(2), what='Regel-CG ' + tag, since=et))
        elif 'tools/child_init.py' in args:
            m = ST.search(args); k = re.search(r'--k (\d+)', args)
            if m and k:
                run.append(dict(job='tbnb_' + m.group(1), node='%s.%s' % (m.group(2), k.group(1)), what='Kind I0 (vererbte Bahnen)', since=et))
        elif 'tools/node_init.py' in args:
            f = re.search(r'--fam (f\d+_c\d)', args); n = re.search(r'--id (r(?:\.\d+)+)', args)
            if f and n:
                run.append(dict(job='tbnb_' + f.group(1), node=n.group(1), what='Knoten I0 (vererbte Bahnen)', since=et))
        elif 'tools/restore_root.py' in args or 'tools/fresh_root.py' in args:
            m = re.search(r'(restore_root|fresh_root)\.py (f\d+_c\d) (r(?:\.\d+)+)', args)
            if m:
                run.append(dict(job='tbnb_' + m.group(2), node=m.group(3),
                                what='Rekonstruktion' if m.group(1) == 'restore_root' else 'Basis-LP (frisch)', since=et))
        elif 'export_rules.py' in args or 'verify_classprofile_rules.py' in args or 'verify_box.js' in args:
            m = CE.search(args)
            if m:
                cert.append('%s %s (%s)' % (m.group(1), m.group(2), 'JS' if 'verify_box' in args else ('Python' if 'verify_' in args else 'Export')))
    return run, sorted(set(cert)), mem


def main():
    blocks = {}; cur = None
    for line in sys.stdin:
        if line.startswith('HOST '):
            cur = line.split()[1]; blocks[cur] = []
        elif cur is not None:
            blocks[cur].append(line)
    os.makedirs(OUTD, exist_ok=True)
    msg = []
    for host, lines in blocks.items():
        run, cert, mem = parse(lines)
        for x in run:
            x['what'] = '[%s] %s' % (host, x['what'])
        st = dict(t=time.strftime('%Y-%m-%dT%H:%M:%S'), epoch=time.time(), host=host, alive=True, running=run, certifying=cert,
                  npar=len(run), mem_gb=mem)
        out = os.path.join(OUTD, 'status_%s.json' % host)
        tmp = out + '.tmp'
        json.dump(st, open(tmp, 'w'), indent=1)
        os.replace(tmp, out)
        msg.append('%s %d/%d' % (host, len(run), len(cert)))
    print('%s laufend/Zertifizierung: %s' % (time.strftime('%Y-%m-%dT%H:%M:%S'), ', '.join(msg)))


if __name__ == '__main__':
    main()
