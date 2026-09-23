"""Probe (standard library only; imports nothing from the producer).

Facts established here, for the A8 resolution:
  P1  RecursionError and MemoryError are not subclasses of any class in the producer's
      except tuple (ValueError, KeyError, TypeError, OSError, ZeroDivisionError).
  P2  json.loads on the I32 bytes (sha256-pinned) raises RecursionError on this interpreter.
  P3  An unclosed '[' * n can never parse (no matching ']'), so json.loads raises for every n.
  P4  Depth thresholds (C scanner and pure-Python scanner) for unclosed and balanced nesting.
      These are platform facts, reported as COMPUTED, not as theorems.
Each json.loads probe runs in a fresh subprocess so that a near-limit stack state cannot leak.
Usage: /opt/homebrew/bin/python3 probe_json_depth.py [--no-bisect]
Exit 0 iff every check that is decided here behaves as stated.
"""
import hashlib
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
I32 = HERE.parent.parent / 'admission-audit' / 'controls' / 'I32_deep_nesting.json'
I32_SHA = '7725b1ee1e05d1581ed8d02dbe86c73ef63af947beb84bfd7fa74966643c8e3d'
CAUGHT = (ValueError, KeyError, TypeError, OSError, ZeroDivisionError)  # producer line 170, verbatim

CHILD = r'''
import json, sys
mode, n, scanner = sys.argv[1], int(sys.argv[2]), sys.argv[3]
if mode == "file":
    doc = open(sys.argv[4], "rb").read()
elif mode == "open":
    doc = b"[" * n
else:
    doc = b"[" * n + b"]" * n
if scanner == "py":
    import json.decoder, json.scanner
    dec = json.decoder.JSONDecoder()
    dec.scan_once = json.scanner.py_make_scanner(dec)
    doc = doc.decode("utf-8")
    load = dec.decode
else:
    load = json.loads
try:
    load(doc)
    print("RETURNED")
except BaseException as e:
    print(type(e).__name__)
'''


def child(mode, n, scanner='c', path=''):
    r = subprocess.run([sys.executable, '-c', CHILD, mode, str(n), scanner, path],
                       capture_output=True, text=True)
    out = r.stdout.strip() or ('CRASH rc=%d' % r.returncode)
    return out


def first_recursion(mode, scanner, hi):
    """Smallest n in [1, hi] with child(...) == 'RecursionError', assuming monotonicity
    (the monotonicity is an empirical assumption; both endpoints are checked)."""
    if child(mode, hi, scanner) != 'RecursionError':
        return None
    lo = 1
    if child(mode, lo, scanner) == 'RecursionError':
        return 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if child(mode, mid, scanner) == 'RecursionError':
            hi = mid
        else:
            lo = mid
    return hi, child(mode, lo, scanner)


def main():
    ok = True
    print('python', sys.version.split()[0])
    # P1
    for exc in (RecursionError, MemoryError):
        hits = [c.__name__ for c in CAUGHT if issubclass(exc, c)]
        print('P1', exc.__name__, 'mro', [c.__name__ for c in exc.__mro__], 'caught_by', hits)
        ok &= (hits == []) and issubclass(exc, Exception)
    # P2
    raw = I32.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    shape = (len(raw), set(raw) == {ord('[')})
    print('P2 I32 sha256 ok', sha == I32_SHA, 'length/all-[', shape)
    got = child('file', 0, 'c', str(I32))
    print('P2 json.loads(I32) ->', got)
    ok &= sha == I32_SHA and shape == (200000, True) and got == 'RecursionError'
    # P3 (sample of small n; the general statement is proved in REPORT.txt)
    small = {n: child('open', n, 'c') for n in (1, 2, 3, 100, 5000)}
    print('P3 unclosed small n ->', small)
    ok &= all(v == 'JSONDecodeError' for v in small.values())
    if '--no-bisect' not in sys.argv:
        for mode in ('open', 'bal'):
            for scanner, hi in (('c', 200000), ('py', 5000)):
                print('P4', mode, scanner, 'first RecursionError depth, and class just below:',
                      first_recursion(mode, scanner, hi))
    print('PROBE', 'OK' if ok else 'MISMATCH')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
