"""Befehl in einer eigenen Sitzung starten (überlebt das Ende der aufrufenden Shell).  usage: python3 tools/detach.py LOG cmd ...
Gibt die PID aus."""
import sys, subprocess
p = subprocess.Popen(sys.argv[2:], start_new_session=True, stdout=open(sys.argv[1], 'a'), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
print(p.pid)
