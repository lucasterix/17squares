"""Build the repaired variants of the producer's main() from a sha-pinned verbatim copy.

Inputs (written by replay.sh with `git show 00050cf:...`, read-only extraction):
  producer_copy/verify_rational_packing.py  sha256 f81c4eab...c4904a
  producer_copy/reference_U.json            sha256 5442c892...d817fa47
Outputs:
  patched_r1/   repair R1 only (every Exception in read/parse/verify/compare/serialize -> exit 2)
  patched_r12/  R1 plus R2 (argparse without the help action and without prefix abbreviation)
Only main() is replaced; every other byte of the producer is kept. The old block must
occur exactly once. Exit 0 on success, 1 on any mismatch. No assert statements.
"""
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / 'producer_copy' / 'verify_rational_packing.py'
REF = HERE / 'producer_copy' / 'reference_U.json'
SRC_SHA = 'f81c4eabb5a64bf99849250db3e05117586bf17b873157c4ab4af9edc6c4904a'
REF_SHA = '5442c89227944035f707f2ef763840ab898d64401289fade4b9397d4d817fa47'

OLD = '''    args = parser.parse_args()
    try:
        raw = args.candidate.read_bytes()
        out = verify(json.loads(raw))
        out['input_sha256'] = hashlib.sha256(raw).hexdigest()
    except (ValueError, KeyError, TypeError, OSError, ZeroDivisionError) as exc:
        print(json.dumps({'geometry':'INPUT_REJECTED', 'error':str(exc)}, indent=2))
        return 2
    print(json.dumps(out, indent=2))
    return 0 if (out['geometry'] == 'PASS' and
                 (not args.require_improvement or out['strict_improvement_over_reference'])) else 1
'''

NEW = '''    args = parser.parse_args()
    try:
        raw = args.candidate.read_bytes()
        out = verify(json.loads(raw))
        out['input_sha256'] = hashlib.sha256(raw).hexdigest()
        text = json.dumps(out, indent=2)
        code = 0 if (out['geometry'] == 'PASS' and
                     (not args.require_improvement or out['strict_improvement_over_reference'])) else 1
    except Exception as exc:
        # R1: RecursionError (deep JSON nesting, candidate or reference), MemoryError,
        # JSONDecodeError, UnicodeDecodeError, ...: no verdict was reached, so exit 2.
        try:
            print(json.dumps({'geometry':'INPUT_REJECTED', 'error_type':type(exc).__name__,
                              'error':str(exc)[:1000]}, indent=2))
        except Exception:
            pass
        return 2
    try:
        print(text)
    except Exception:
        return 2
    return code
'''

OLD_PARSER = "    parser = argparse.ArgumentParser(description=__doc__)\n"
NEW_PARSER = "    parser = argparse.ArgumentParser(description=__doc__, add_help=False, allow_abbrev=False)\n"


def main():
    src = SRC.read_bytes()
    ref = REF.read_bytes()
    if hashlib.sha256(src).hexdigest() != SRC_SHA or hashlib.sha256(ref).hexdigest() != REF_SHA:
        print('MISMATCH: producer copy hash')
        return 1
    text = src.decode('utf-8')
    if text.count(OLD) != 1 or text.count(OLD_PARSER) != 1:
        print('MISMATCH: patch anchor count', text.count(OLD), text.count(OLD_PARSER))
        return 1
    r1 = text.replace(OLD, NEW)
    r12 = r1.replace(OLD_PARSER, NEW_PARSER)
    for name, body in (('patched_r1', r1), ('patched_r12', r12)):
        d = HERE / name
        d.mkdir(exist_ok=True)
        (d / 'verify_rational_packing.py').write_text(body, encoding='utf-8')
        (d / 'reference_U.json').write_bytes(ref)
        compile(body, str(d / 'verify_rational_packing.py'), 'exec')
        print(name, hashlib.sha256(body.encode('utf-8')).hexdigest())
    # The diff must be confined to main(): everything before 'def main' is byte-identical.
    head = text.split('def main():')[0]
    same = r1.startswith(head) and r12.startswith(head)
    print('prefix before def main() unchanged:', same)
    return 0 if same else 1


if __name__ == '__main__':
    sys.exit(main())
