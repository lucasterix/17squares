"""Live-Status des lokalen Laufs (Mac oder Workstation). Nur lesend – beendet nichts.
Aufruf: python status.py [f,...]   (Standard: aus dem neuesten cover4_state_*.json)"""
import glob, json, os, re, subprocess, sys, time, datetime
from frame_patterns import patterns

REFRESH = 30
R, G, Y, B, D, X = '\033[31m', '\033[32m', '\033[33m', '\033[1m', '\033[2m', '\033[0m'

def procs():
    out = subprocess.run(['ps', '-Ao', 'pid=,pcpu=,etime=,command='], capture_output=True, text=True).stdout
    drv, kids, exact = None, {}, []
    for l in out.splitlines():
        m = re.match(r'\s*(\d+)\s+([\d.]+)\s+(\S+)\s+(.*)', l)
        if not m or 'caffeinate' in m.group(4):
            continue
        pid, cpu, et, cmd = m.groups()
        if 'cover_driver4.py' in cmd:
            drv = (pid, et, cmd.split('cover_driver4.py', 1)[1].strip())
        m2 = re.search(r'run_untied_cert6\.py (\d+) (\S+) (\S+)', cmd)
        if m2:
            f, cs, sd = m2.groups()
            tag = 'u%s_%s_%s' % (f, 'none' if cs == '-' else cs.replace(',', ''), sd.replace(',', ''))
            kids[tag] = (cpu, et)
        m3 = re.search(r'exact_pool\.py (\S+)', cmd)
        if m3:
            exact.append((m3.group(1), et))
    return drv, kids, exact

def last(log):
    try:
        lines = open(log).read().splitlines()
    except OSError:
        return {}
    info = {}
    for l in lines:
        m = re.match(r'\s*it (\d+) s(\d+) (\S+) obj=([\d.]+) cost=([\d.]+) rows=(\d+) viol=(\d+) t=([\d.]+)', l)
        if m:
            info.update(it=int(m.group(1)), s=m.group(2), st=m.group(3), obj=float(m.group(4)),
                        cost=float(m.group(5)), viol=int(m.group(7)), t=float(m.group(8)))
        m = re.search(r'check it (\d+): surplus ([-+][\d.]+)', l)
        if m:
            info['chk'] = float(m.group(2))
        if 'relax cap' in l:
            info['cap'] = l.split('->')[1].split()[0]
        if 'margin ->' in l:
            info['margin'] = l.split('->')[1].split()[0]
        if l.startswith('RESULT') or l.startswith('EXACT'):
            info['res'] = l.strip()
    return info

def tail(fn, n):
    try:
        return open(fn).read().splitlines()[-n:]
    except OSError:
        return []

def main():
    st_files = sorted(glob.glob('cover4_state_*.json'), key=os.path.getmtime)
    fs = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else \
         [int(x) for x in st_files[-1][len('cover4_state_'):-5].split('_')] if st_files else [8]
    stf = 'cover4_state_%s.json' % '_'.join(map(str, fs))
    if not os.path.exists(stf) and st_files:
        stf = st_files[-1]   # z. B. Mac: cover4_state_10_8.json, Anzeige nur f=10
    key = lambda p: json.dumps([list(p[0]), list(p[1])])
    allp = {f: [p for p in patterns(f) if len(p[0]) >= 1] for f in fs}
    while True:
        drv, kids, exact = procs()
        try:
            st = json.load(open(stf))
        except Exception:
            st = dict(covered={}, failed={}, running={})
        skip = set(open('skip_tags.txt').read().split()) if os.path.exists('skip_tags.txt') else set()
        out = ['\033[2J\033[H' + B + '17squares – lokaler Lauf' + X + '   ' + datetime.datetime.now().strftime('%d.%m. %H:%M:%S')]
        if drv:
            out.append(f'Treiber: {G}{B}LÄUFT{X}  (pid {drv[0]}, seit {drv[1]}, args {drv[2]})')
        else:
            out.append(f'Treiber: {R}{B}GESTOPPT{X}  (kein cover_driver4.py-Prozess)')
        out.append('')
        for f in fs:
            P = [p for p in allp[f]]
            cov = sum(key(p) in st['covered'] for p in P)
            fail = sum(key(p) in st['failed'] and key(p) not in st['covered'] for p in P)
            skp = sum(('u%d_%s_%s' % (f, ''.join(p[0]) or 'none', ''.join(map(str, p[1])))) in skip for p in P)
            run = sum(1 for t in st['running'].values() if t.startswith('u%d_' % f))
            rest = len(P) - cov - fail - run
            bar = int(30 * (cov + fail) / max(1, len(P)))
            out.append(f'f={f:<2} (mit Ecken, {len(P)}):  {G}abgedeckt {cov}{X}  {R}gescheitert {fail}{X}  {Y}läuft {run}{X}  offen {rest}'
                       + (f'  {D}(davon übersprungen/andere Maschine {skp}){X}' if skp else ''))
            out.append('   [' + G + '#' * bar + X + '.' * (30 - bar) + ']')
        certs = sorted(glob.glob('u*_ucert.json'), key=os.path.getmtime)
        mine = [c for c in certs if any(c.startswith('u%d_' % f) for f in fs)]
        out.append(f'Eigene Zertifikate: {B}{len(mine)}{X}  ' + ', '.join(c[:-11] for c in mine[-4:]))
        for e, et in exact:
            out.append(f'  {Y}exakte Prüfung läuft{X}: {e} (seit {et})')
        out.append('')
        out.append(B + f'{"Muster":<16}{"CPU%":>6}{"Laufzeit":>11}{"it":>5}{"Stride":>7}{"obj":>10}{"Bedarf":>7}{"Deckel":>8}{"viol":>7}{"Check":>10}{"s/it":>7}' + X)
        for tag, (cpu, et) in sorted(kids.items()):
            i = last('log_cd4_%s.txt' % tag)
            need = 17 - int(tag[1:].split('_')[0])
            obj = i.get('obj')
            col = G if obj is not None and obj < need - 0.02 else (Y if obj is not None and obj < need else R)
            chk = i.get('chk')
            out.append(f'{tag:<16}{cpu:>6}{et:>11}{i.get("it", "-"):>5}{i.get("s", "-"):>7}'
                       + col + f'{(f"{obj:.5f}" if obj is not None else "-"):>10}' + X + f'{need:>7}{i.get("cap", "120"):>8}{i.get("viol", "-"):>7}'
                       + f'{(f"{chk:+.4f}" if chk is not None else "-"):>10}{(f"{i["t"]:.0f}" if "t" in i else "-"):>7}')
        if not kids:
            out.append(D + '  (keine Muster-Prozesse)' + X)
        out.append(D + '  obj grün = unter Bedarf-0,02 (Chance), gelb = knapp darunter, rot = ≥ Bedarf (wird abgebrochen)' + X)
        fams = sorted(glob.glob('tbnb_f*_c*'))
        if fams:
            out.append('')
            out.append(B + 'Gebundene Familien (B&B)' + X)
            out.append(B + f'{"Familie":<14}{"Status":<10}{"Knoten":>7}{"fertig":>7}{"offen":>6}{"ausgeschl.":>11}{"geteilt":>8}{"Rest":>6}  letzte Zeile' + X)
            ps_out = subprocess.run(['ps', '-Ao', 'command='], capture_output=True, text=True).stdout
            for d in fams:
                nodes, res = set(), {}
                try:
                    for line in open(os.path.join(d, 'events.jsonl')):
                        e = json.loads(line)
                        if e['kind'] == 'node':
                            nodes.add(e['node']['id'])
                        elif e['kind'] == 'result':
                            res[e['res']['id']] = e['res']['status']
                except OSError:
                    pass
                exc = sum(1 for v in res.values() if v.startswith('excluded') or v.startswith('thm_') or v == 'empty')
                spl = sum(1 for v in res.values() if v in ('split', 'cases'))
                rest = len(res) - exc - spl
                running = ('tbnb.py ' + d + ' ') in ps_out or ps_out.count('tbnb.py ' + d + '\n')
                ended = any((' END ' + d + ' ') in l for l in tail('log_tbnb_queue_local.txt', 50))
                stt = (G + 'läuft    ' + X) if running else ((B + 'fertig   ' + X) if ended else (D + 'wartet   ' + X))
                open_n = len(nodes) - len(res)
                lt = (tail('log_' + d + '.txt', 1) or [''])[0][:70]
                out.append(f'{d:<14}{stt} {len(nodes):>6}{len(res):>7}{open_n:>6}{exc:>11}{spl:>8}' + (R if rest else '') + f'{rest:>6}' + X + '  ' + D + lt + X)
            out.append(D + '  offen = noch zu rechnende Knoten; Rest = weder ausgeschlossen noch geteilt (Problemfälle). Fertig ohne Rest = Familie ausgeschlossen.' + X)
        out.append('')
        for name, fn in (('Abbrüche', 'auto_prune_ws.log' if os.path.exists('auto_prune_ws.log') else 'auto_prune.log'),
                         ('Pushes', 'push_watch_ws.log' if os.path.exists('push_watch_ws.log') else 'push_watch.log')):
            out.append(B + name + ':' + X)
            out += ['  ' + l for l in tail(fn, 3)] or ['  -']
        out.append('')
        out.append(D + f'Aktualisierung alle {REFRESH} s – Strg+C beendet nur diese Anzeige, nicht die Rechnung.' + X)
        print('\n'.join(out), flush=True)
        time.sleep(REFRESH)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nAnzeige beendet – die Rechnung läuft weiter.')
