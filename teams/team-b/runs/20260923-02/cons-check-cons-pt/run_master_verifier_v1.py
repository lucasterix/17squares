"""cons-check-cons-pt: run the master verifier copy (git show ba22bc4:research/master/open-search-20260923/
verify_rational_packing.py, sha256 f81c4eab...904a, in ./inputs/) on a list of exact candidate files,
geometry-only and with --require-improvement; one JSON line per file (pair witnesses dropped).

usage: python run_master_verifier_v1.py OUT.jsonl LIST.txt
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
NL = chr(10)
VER = HERE / 'inputs' / 'verify_rational_packing.py'


def main():
    out, lst = sys.argv[1], sys.argv[2]
    files = [l.strip() for l in open(lst, encoding='utf-8') if l.strip()]
    vsha = hashlib.sha256(VER.read_bytes()).hexdigest()
    with open(out, 'a', encoding='utf-8', newline=NL) as fo:
        for f in files:
            rec = {'file': f, 'verifier_sha256': vsha}
            for flag in ([], ['--require-improvement']):
                pr = subprocess.run([sys.executable, str(VER), f] + flag, capture_output=True, text=True)
                try:
                    o = json.loads(pr.stdout)
                    o.pop('pair_witnesses', None)
                    o.pop('scope', None)
                except ValueError:
                    o = {'raw': pr.stdout[:500], 'stderr': pr.stderr[:500]}
                key = 'req' if flag else 'geo'
                rec[key + '_exit'] = pr.returncode
                rec[key + '_out'] = o
            fo.write(json.dumps(rec) + NL)
            fo.flush()


if __name__ == '__main__':
    main()
