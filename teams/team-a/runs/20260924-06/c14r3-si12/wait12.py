"""wait12.py (helper, no computation): wait up to SECS seconds or until a queue log line appears; then print progress."""
import os, subprocess, sys, time
secs = float(sys.argv[1]) if len(sys.argv) > 1 else 540
logs = [f"out/jobq_{t}.log" for t in sys.argv[2:]] or ["out/jobq_pairs1.log", "out/jobq_pairs2.log", "out/jobq_pairs3.log"]
size = {p: (os.path.getsize(p) if os.path.exists(p) else 0) for p in logs}
t0 = time.time()
while time.time() - t0 < secs:
    if any((os.path.getsize(p) if os.path.exists(p) else 0) != size[p] for p in logs):
        break
    time.sleep(5)
for p in logs:
    if os.path.exists(p):
        print(p, "|", (open(p).read().strip().splitlines() or [""])[-1])
print(subprocess.run([sys.executable, "progress12.py"], capture_output=True, text=True).stdout)
