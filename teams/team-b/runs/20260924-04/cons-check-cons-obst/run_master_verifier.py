"""Run the master verifier (inputs/verify_rational_packing.py = git show ba22bc4:..., sha256 f81c4eab...904a)
on every *_exact.json in the given directories, in-process via its verify() function, and derive the CLI
exit codes exactly as its main() does (0 PASS [and strict improvement if required], 1 otherwise, 2 input
rejected).  A subprocess sample (--cli N) additionally runs the real CLI to confirm the exit-code mapping.

Usage: python run_master_verifier.py OUT.jsonl [--cli N] DIR [DIR ...]
"""
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'inputs'))
import verify_rational_packing as V  # noqa: E402  (master code, not the producer's)


def one(path):
    raw = open(path, 'rb').read()
    row = {'file': path.replace('\\', '/'), 'sha256': hashlib.sha256(raw).hexdigest()}
    try:
        out = V.verify(json.loads(raw))
    except (ValueError, KeyError, TypeError, OSError, ZeroDivisionError) as e:
        row.update({'geometry': 'INPUT_REJECTED', 'error': str(e), 'exit': 2, 'exit_req': 2})
        return row
    g = out['geometry']
    row['geometry'] = g
    row['comparison'] = out.get('comparison_to_reference_U')
    row['L'] = out.get('L')
    row['reason'] = out.get('reason')
    row['exit'] = 0 if g == 'PASS' else 1
    row['exit_req'] = 0 if (g == 'PASS' and out.get('strict_improvement_over_reference')) else 1
    return row


def main():
    args = sys.argv[1:]
    out = args.pop(0)
    ncli = 0
    if args and args[0] == '--cli':
        ncli = int(args[1])
        args = args[2:]
    files = []
    for d in args:
        for f in sorted(os.listdir(d)):
            if f.endswith('_exact.json'):
                files.append(os.path.join(d, f))
    rows = []
    with open(out, 'w', encoding='utf-8', newline='\n') as fo:
        for p in files:
            r = one(p)
            rows.append(r)
            fo.write(json.dumps(r) + '\n')
    # deterministic CLI sample: every (len/ncli)-th file
    mism = 0
    ncheck = 0
    if ncli:
        step = max(1, len(files) // ncli)
        for k in range(0, len(files), step):
            p = files[k]
            for req, key in ((False, 'exit'), (True, 'exit_req')):
                cmd = [sys.executable, os.path.join(HERE, 'inputs', 'verify_rational_packing.py'), p]
                if req:
                    cmd.append('--require-improvement')
                rc = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
                ncheck += 1
                if rc != rows[k][key]:
                    mism += 1
                    print('CLI exit mismatch', p, req, rc, rows[k][key])
    print('verified', len(files), 'files; CLI sample runs', ncheck, 'mismatches', mism)


if __name__ == '__main__':
    main()
