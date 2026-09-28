"""Beendet hoffnungslose run_untied_cert6-Kindprozesse nach der Regel aus dem Cloud-Chat:
obj seit >= 50 Iterationen flach (seit dem letzten 'relax') und obj >= 6.98 (dann gibt es keine check-Zeilen).
Muster mit obj < 6.98 (check-Zeilen, Überschuss nähert sich 0) laufen weiter."""
import subprocess, re, time, os, datetime
WIN, FLAT, THR = 50, 1e-3, 6.98
def log(msg): print(datetime.datetime.now().strftime('%F %T'), msg, flush=True)
def children():
    out = subprocess.run(['ps', '-Ao', 'pid=,command='], capture_output=True, text=True).stdout
    for line in out.splitlines():
        m = re.match(r'\s*(\d+) .*run_untied_cert6\.py (\d+) (\S+) (\S+)', line)
        if m:
            pid, f, cs, sd = m.groups()
            yield int(pid), 'u%s_%s_%s' % (f, 'none' if cs == '-' else cs.replace(',', ''), sd.replace(',', ''))
while subprocess.run(['pgrep', '-f', 'cover_driver4.py'], capture_output=True).returncode == 0:
    for pid, tag in children():
        try:
            lines = open('log_cd4_%s.txt' % tag).read().splitlines()
        except OSError:
            continue
        last_relax = max([i for i, l in enumerate(lines) if 'relax cap' in l], default=-1)
        pts = [(int(m.group(1)), float(m.group(2))) for l in lines[last_relax + 1:]
               for m in [re.match(r'\s*it (\d+) .*obj=([\d.]+)', l)] if m]
        if not pts or pts[-1][0] - pts[0][0] < WIN:
            continue
        itl, objl = pts[-1]
        win = [o for i, o in pts if i >= itl - WIN]
        if objl >= THR and max(win) - min(win) < FLAT:
            log(f'KILL {tag} pid {pid}: obj {objl:.5f} flach seit >= {WIN} it (it {itl})')
            os.kill(pid, 15)
    time.sleep(600)
log('driver beendet, auto_prune stoppt')
