"""Build the resolver's own duplicate-name and encoding test files (deterministic).

Inputs: inputs/producer_00050cf/control_packing_at_V.json (git show 00050cf,
sha256 80517f41...). Outputs in files/. Own code, standard library only.
"""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / 'files'
VCTRL = HERE / 'inputs' / 'producer_00050cf' / 'control_packing_at_V.json'
VCTRL_SHA = '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70'


def dump_pairs(obj):
    """Serialise nested ('PAIRS', [(k, v), ...]) / list / str / int, allowing repeated names."""
    if isinstance(obj, tuple) and obj and obj[0] == 'PAIRS':
        return '{' + ', '.join(json.dumps(k) + ': ' + dump_pairs(v) for k, v in obj[1]) + '}'
    if isinstance(obj, tuple) and obj and obj[0] == 'RAWKEY_PAIRS':
        # keys are written verbatim (already JSON string literals, e.g. "\\u0078")
        return '{' + ', '.join(k + ': ' + dump_pairs(v) for k, v in obj[1]) + '}'
    if isinstance(obj, list):
        return '[' + ', '.join(dump_pairs(v) for v in obj) + ']'
    return json.dumps(obj)


def square_pairs(sq):
    return ('PAIRS', [(k, sq[k]) for k in ('x', 'y', 'cos', 'sin')])


def main():
    raw = VCTRL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != VCTRL_SHA:
        raise SystemExit('V-control hash mismatch')
    ctrl = json.loads(raw)
    OUT.mkdir(exist_ok=True)
    sq = ctrl['squares']
    written = {}

    # D1: duplicated top-level L; first occurrence 23/5 (< U), last occurrence V.
    d1 = ('PAIRS', [('note', 'resolver test: duplicated L'), ('L', '23/5'), ('L', ctrl['L']),
                    ('squares', [square_pairs(s) for s in sq])])
    written['D1_dup_L_on_Vcontrol.json'] = dump_pairs(d1)

    # D2: square 0 lists square 5's four values first, then its own four values.
    j = 5
    s0 = ('PAIRS', [(k, sq[j][k]) for k in ('x', 'y', 'cos', 'sin')] +
                   [(k, sq[0][k]) for k in ('x', 'y', 'cos', 'sin')])
    d2 = ('PAIRS', [('note', ctrl['note']), ('L', ctrl['L']),
                    ('squares', [s0] + [square_pairs(s) for s in sq[1:]])])
    written['D2_dup_square_members_on_Vcontrol.json'] = dump_pairs(d2)

    # D3: 5x5-grid prefix; square 0 has "x": "9/2" and then "x": "1/2" (same decoded name).
    grid = [{'x': '%d/2' % (2 * (k % 5) + 1), 'y': '%d/2' % (2 * (k // 5) + 1),
             'cos': '1', 'sin': '0'} for k in range(17)]
    g0 = ('RAWKEY_PAIRS', [('"x"', '9/2'), ('"\\u0078"', '1/2'), ('"y"', '1/2'),
                           ('"cos"', '1'), ('"sin"', '0')])
    d3 = ('PAIRS', [('L', '5'), ('squares', [g0] + [square_pairs(s) for s in grid[1:]])])
    written['D3_escaped_duplicate_name_grid.json'] = dump_pairs(d3)

    # D4/D5: the V-control verbatim, re-encoded (UTF-16 with BOM; UTF-8 with BOM).
    text = raw.decode('utf-8')
    for name, data in sorted(written.items()):
        (OUT / name).write_text(data + '\n', encoding='utf-8')
    (OUT / 'D4_Vcontrol_utf16.json').write_bytes(text.encode('utf-16'))
    (OUT / 'D5_Vcontrol_utf8_bom.json').write_bytes(b'\xef\xbb\xbf' + raw)
    for p in sorted(OUT.glob('D*.json')):
        print(p.name, hashlib.sha256(p.read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
