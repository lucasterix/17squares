"""kc_poll.py -- bounded poller: every PERIOD seconds, verify the coupled certificates that exist in every
round-2 shard's certs/ (kc_replay.py, ONE process, resumable, re-checks changed files), then rebuild
VERDICTS.json.  Stops after MAXH hours or when the file kc_out/STOP exists.  Log: logs/poll.log.
Usage: python3 kc_poll.py [PERIOD_SECONDS] [MAX_HOURS]
"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PY = "/opt/homebrew/bin/python3"
SH = os.path.normpath(os.path.join(HERE, "..", "c14r2-shards"))


def main():
    period = int(sys.argv[1]) if len(sys.argv) > 1 else 1200
    maxh = float(sys.argv[2]) if len(sys.argv) > 2 else 5.5
    t_end = time.time() + maxh * 3600
    log = open(os.path.join(HERE, "logs", "poll.log"), "a")
    while True:
        log.write(time.strftime("[%H:%M:%S] pass\n"))
        log.flush()
        for d in sorted(os.listdir(SH)):
            cd = os.path.join(SH, d, "certs")
            if not os.path.isdir(cd):
                continue
            if not any(os.path.exists(os.path.join(cd, lv + "_summary.json"))
                       for lv in ("cpairs", "ctriples", "mcpairs", "mctriples")):
                continue
            try:
                r = subprocess.run([PY, os.path.join(HERE, "kc_replay.py"), cd, "r2_" + d, "1"],
                                   capture_output=True, text=True, timeout=1500)
                tail = (r.stdout.strip().splitlines() or [""])[-1]
                log.write(f"  {d}: rc={r.returncode} {tail}\n")
                if r.returncode != 0:
                    log.write("  stderr: " + r.stderr[-500:] + "\n")
            except subprocess.TimeoutExpired:
                log.write(f"  {d}: timeout (will resume next pass)\n")
            log.flush()
        subprocess.run([PY, os.path.join(HERE, "kc_verdicts.py")], capture_output=True, text=True)
        if time.time() > t_end or os.path.exists(os.path.join(HERE, "kc_out", "STOP")):
            log.write(time.strftime("[%H:%M:%S] poller stops\n"))
            break
        time.sleep(period)


if __name__ == "__main__":
    main()
