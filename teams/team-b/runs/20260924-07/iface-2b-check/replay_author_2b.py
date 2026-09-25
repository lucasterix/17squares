"""Author replay of iface/check_2b.py without writing into the producer directory.

Checker iface-2b-check.  Replay from the repository root (stdlib only, never -O):

    python teams/team-b/runs/20260924-07/iface-2b-check/replay_author_2b.py

Loads the producer script as a module (no bytecode written), redirects only its
output path to replay_out/ inside this checker directory, runs main(), and compares
the produced CHECKS_2b.json byte-for-byte with the producer's file (sha256 pinned).
"""
import hashlib
import importlib.util
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
IFACE = ROOT / 'teams/team-b/runs/20260924-07/iface'
OUT = HERE / 'replay_out'
PIN_SCRIPT = '38c4726ba7d7659e8262d79204d4c4b73c29c5fe8d070bae55646631b0a878d7'
PIN_CHECKS = '3cbe310a6adb1585bd7c367e2aec0d7b9005c54dcf90038daa19480a90e309ff'


def need(cond, msg):
    if not cond:
        raise RuntimeError('CHECK FAILED: ' + msg)


def main():
    src = IFACE / 'check_2b.py'
    need(hashlib.sha256(src.read_bytes()).hexdigest() == PIN_SCRIPT, 'sha256 of check_2b.py')
    need(hashlib.sha256((IFACE / 'CHECKS_2b.json').read_bytes()).hexdigest() == PIN_CHECKS,
         'sha256 of producer CHECKS_2b.json')
    OUT.mkdir(exist_ok=True)
    spec = importlib.util.spec_from_file_location('iface_check_2b', str(src))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    orig_raw2 = mod.raw2

    def raw2(rel, base):
        return orig_raw2(rel, IFACE if base == OUT else base)
    mod.raw2 = raw2
    mod.HERE = OUT          # only the output file and the CHECKS_STAGE2 read use HERE
    mod.main()
    got = (OUT / 'CHECKS_2b.json').read_bytes()
    need(got == (IFACE / 'CHECKS_2b.json').read_bytes(), 'replayed CHECKS_2b.json byte-identical')
    print('PASS: author replay byte-identical (sha256 %s)' % hashlib.sha256(got).hexdigest())


if __name__ == '__main__':
    main()
