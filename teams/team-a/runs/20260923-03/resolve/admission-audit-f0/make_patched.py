"""Apply the proposed A7 repair to a COPY of the producer program (for information).

Reads inputs/producer_00050cf/verify_rational_packing.py (git show 00050cf,
sha256 f81c4eab...), applies three exact textual replacements, writes
patched/verify_rational_packing.py (+ a copy of reference_U.json, sha-checked)
and the unified diff repair.patch. Disclosure: this touches producer code only
to express the repair as a patch; no producer code is imported here.
"""
import difflib
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / 'inputs' / 'producer_00050cf' / 'verify_rational_packing.py'
REF = HERE / 'inputs' / 'producer_00050cf' / 'reference_U.json'
SRC_SHA = 'f81c4eabb5a64bf99849250db3e05117586bf17b873157c4ab4af9edc6c4904a'
REF_SHA = '5442c89227944035f707f2ef763840ab898d64401289fade4b9397d4d817fa47'

REPLACEMENTS = [
    # R2 (required): ASCII digits only; leading zeros keep their unique base-10 value.
    ("    if not isinstance(value, str) or not re.fullmatch(r'-?\\d+(?:/[1-9]\\d*)?', value):\n",
     "    if not isinstance(value, str) or not re.fullmatch(r'-?\\d+(?:/[1-9]\\d*)?', value, re.ASCII):\n"),
    # R1 (required) and R3 (report) helpers.
    ("def trim(p):\n",
     "def unique_pairs(pairs):\n"
     "    names = [name for name, _ in pairs]\n"
     "    if len(set(names)) != len(names):\n"
     "        raise ValueError('Repeated member names in one JSON object are rejected.')\n"
     "    return dict(pairs)\n"
     "\n"
     "\n"
     "def undocumented_members(data):\n"
     "    known = {'x', 'y', 'cos', 'sin'}\n"
     "    rows = {str(i): sorted(set(row) - known) for i, row in enumerate(data['squares'])}\n"
     "    return {'top_level': sorted(set(data) - {'L', 'squares'}),\n"
     "            'squares': {i: extra for i, extra in rows.items() if extra}}\n"
     "\n"
     "\n"
     "def trim(p):\n"),
    # R1: repeated names rejected at every depth (names compared after unescaping); R3: report.
    ("        out = verify(json.loads(raw))\n",
     "        data = json.loads(raw, object_pairs_hook=unique_pairs)\n"
     "        out = verify(data)\n"
     "        out['undocumented_members'] = undocumented_members(data)\n"),
]


def main():
    src = SRC.read_bytes()
    if hashlib.sha256(src).hexdigest() != SRC_SHA:
        raise SystemExit('producer hash mismatch')
    if hashlib.sha256(REF.read_bytes()).hexdigest() != REF_SHA:
        raise SystemExit('reference hash mismatch')
    text = src.decode('utf-8')
    new = text
    for old, rep in REPLACEMENTS:
        if new.count(old) != 1:
            raise SystemExit('replacement anchor not unique: %r' % old[:60])
        new = new.replace(old, rep)
    out = HERE / 'patched'
    out.mkdir(exist_ok=True)
    (out / 'verify_rational_packing.py').write_text(new, encoding='utf-8')
    (out / 'reference_U.json').write_bytes(REF.read_bytes())
    diff = difflib.unified_diff(text.splitlines(True), new.splitlines(True),
                                'a/research/master/open-search-20260923/verify_rational_packing.py',
                                'b/research/master/open-search-20260923/verify_rational_packing.py')
    (HERE / 'repair.patch').write_text(''.join(diff), encoding='utf-8')
    for p in (out / 'verify_rational_packing.py', HERE / 'repair.patch'):
        print(p.relative_to(HERE), hashlib.sha256(p.read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
