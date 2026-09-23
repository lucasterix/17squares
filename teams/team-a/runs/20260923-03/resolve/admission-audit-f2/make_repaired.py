"""Build the proposed A9 repair of the master prototype as an explicit minimal patch.

Reads the producer program as TEXT from the immutable master commit 00050cf (git show,
read-only), applies two literal replacements, and writes
    repaired/verify_rational_packing_repaired.py   (the patched copy, a proposal for master)
    repair.patch                                   (unified diff against the verbatim program)
Nothing is imported from or executed in the producer program here.  Deterministic.

Replay (from the worktree root):
    /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/resolve/admission-audit-f2/make_repaired.py
"""
import difflib
import hashlib
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
SRC = '00050cf:research/master/open-search-20260923/verify_rational_packing.py'

OLD_REF = """@lru_cache(maxsize=1)
def reference():
    data = json.loads((HERE/'reference_U.json').read_text())
    p = list(reversed([rational(x) for x in data['coefficients_descending']]))
    lo, hi = map(rational, data['isolating_interval'])
    seq = sturm(p)
"""

NEW_REF = """# Repair A9 (Team A resolver, run 20260923-03): the reference is EMBEDDED, never taken
# from whatever file sits beside the program.  U is the unique root, in the open interval
# below, of the archived degree-18 polynomial PL_c of archive/legacy_workspace/root_exact3.py
# (sha256 e09308b6...); these are the exact contents of master reference_U.json at 00050cf.
PINNED_COEFFICIENTS_DESC = (
    4775, -190430, 3501307, -39318012, 300416928, -1640654808, 6502333062,
    -18310153596, 32970034584, -18522084588, -93528282146, 350268230564,
    -662986732745, 808819596154, -660388959899, 358189195800, -126167814419,
    26662976550, -2631254953)
PINNED_INTERVAL = ('9351/2000', '11689/2500')
PINNED_REFERENCE_FILE_SHA256 = '5442c89227944035f707f2ef763840ab898d64401289fade4b9397d4d817fa47'


def reference_identity():
    \"\"\"Printed with every verdict, so the output itself names the reference used.\"\"\"
    canonical = json.dumps({'coefficients_descending': list(PINNED_COEFFICIENTS_DESC),
                            'isolating_interval': list(PINNED_INTERVAL)}, separators=(',', ':'))
    return {'name': 'U (E1 side): unique root of the embedded degree-18 polynomial in the open interval',
            'coefficients_descending': list(PINNED_COEFFICIENTS_DESC),
            'isolating_interval': list(PINNED_INTERVAL),
            'canonical_sha256': hashlib.sha256(canonical.encode()).hexdigest(),
            'pinned_reference_file_sha256': PINNED_REFERENCE_FILE_SHA256,
            'sibling_reference_file': ('checked identical' if (HERE/'reference_U.json').exists()
                                       else 'absent (embedded reference used)')}


@lru_cache(maxsize=1)
def reference():
    p = list(reversed([F(c) for c in PINNED_COEFFICIENTS_DESC]))
    lo, hi = map(rational, PINNED_INTERVAL)
    sibling = HERE/'reference_U.json'
    if sibling.exists():
        # Optional sibling file: accepted only if it is byte-identical by hash AND equal to the
        # embedded constants exactly; the verdict never uses its contents.
        raw = sibling.read_bytes()
        if hashlib.sha256(raw).hexdigest() != PINNED_REFERENCE_FILE_SHA256:
            raise ValueError('reference_U.json beside the program is not the pinned reference U.')
        data = json.loads(raw)
        if ([rational(x) for x in data['coefficients_descending']] != p[::-1]
                or [rational(x) for x in data['isolating_interval']] != [lo, hi]):
            raise ValueError('reference_U.json beside the program is not the pinned reference U.')
    seq = sturm(p)
"""

OLD_MAIN = """    try:
        raw = args.candidate.read_bytes()
        out = verify(json.loads(raw))
        out['input_sha256'] = hashlib.sha256(raw).hexdigest()
"""

NEW_MAIN = """    try:
        reference()  # Repair A9: a wrong reference configuration is exit 2 before any verdict.
        raw = args.candidate.read_bytes()
        out = verify(json.loads(raw))
        out['input_sha256'] = hashlib.sha256(raw).hexdigest()
        out['reference_U'] = reference_identity()
        out['program_sha256'] = hashlib.sha256(Path(__file__).resolve().read_bytes()).hexdigest()
"""


def main():
    src = subprocess.run([GIT, '-C', str(ROOT), 'show', SRC], check=True,
                         capture_output=True).stdout.decode()
    if src.count(OLD_REF) != 1 or src.count(OLD_MAIN) != 1:
        print('patch anchors not found exactly once')
        return 1
    new = src.replace(OLD_REF, NEW_REF).replace(OLD_MAIN, NEW_MAIN)
    out_dir = HERE/'repaired'
    out_dir.mkdir(exist_ok=True)
    target = out_dir/'verify_rational_packing_repaired.py'
    target.write_text(new)
    diff = ''.join(difflib.unified_diff(
        src.splitlines(True), new.splitlines(True),
        fromfile='a/research/master/open-search-20260923/verify_rational_packing.py',
        tofile='b/research/master/open-search-20260923/verify_rational_packing.py'))
    (HERE/'repair.patch').write_text(diff)
    print('repaired program sha256', hashlib.sha256(new.encode()).hexdigest())
    print('repair.patch sha256', hashlib.sha256(diff.encode()).hexdigest(),
          'lines', diff.count('\n'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
