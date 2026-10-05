"""Beendet hoffnungslose run_untied_cert6-Kindprozesse des Treibers nach CLOUD_DECISION.md (Abschnitt 3):
 (a) obj >= Bedarf und flach über >= 30 Iterationen, oder
 (b) Bedarf-0.02 <= obj < Bedarf über >= 50 Iterationen ohne positiven Check.
Fenster zählen jeweils ab der letzten Deckel-/Margin-Änderung. Bedarf = 17 - f.
Der 0334-Nachlauf (eigenes Log *_rerun.txt) wird nicht angefasst."""
import subprocess, re, time, os, datetime
def log(msg): print(datetime.datetime.now().strftime('%F %T'), msg, flush=True)
def children():
    out = subprocess.run(['ps', '-Ao', 'pid=,command='], capture_output=True, text=True).stdout
    for line in out.splitlines():
        m = re.match(r'\s*(\d+) .*run_untied_cert6\.py (\d+) (\S+) (\S+)', line)
        if m and 'caffeinate' not in line and '0,3,3,4' not in line:
            pid, f, cs, sd = m.groups()
            yield int(pid), int(f), 'u%s_%s_%s' % (f, 'none' if cs == '-' else cs.replace(',', ''), sd.replace(',', ''))
while subprocess.run(['pgrep', '-f', 'cover_driver4.py'], capture_output=True).returncode == 0:
    for pid, f, tag in children():
        need = 17 - f
        try:
            lines = open('log_cd4_%s.txt' % tag).read().splitlines()
        except OSError:
            continue
        start = max([i for i, l in enumerate(lines) if 'relax cap' in l or 'margin ->' in l], default=-1)
        seg = lines[start + 1:]
        pts = [(int(m.group(1)), float(m.group(2))) for l in seg for m in [re.match(r'\s*it (\d+) .*obj=([\d.]+)', l)] if m]
        if len(pts) < 2:
            continue
        itl, objl = pts[-1]
        def window(n): return [o for i, o in pts if i >= itl - n] if itl - pts[0][0] >= n else None
        w30, w50 = window(30), window(50)
        if objl >= need - 1e-6 and w30 and max(w30) - min(w30) < 1e-3:
            log(f'KILL {tag} pid {pid}: (a) obj {objl:.5f} >= {need}, flach 30 it (it {itl})'); os.kill(pid, 15)
        elif need - 0.02 <= objl < need and w50 and min(w50) >= need - 0.02:
            pos = any(re.search(r'check it (\d+): surplus \+', l) and int(re.search(r'check it (\d+)', l).group(1)) >= itl - 50 for l in seg)
            if not pos:
                log(f'KILL {tag} pid {pid}: (b) obj {objl:.5f} in [{need}-0.02,{need}) 50 it ohne positiven Check'); os.kill(pid, 15)
    time.sleep(600)
log('Treiber beendet, auto_prune stoppt')
