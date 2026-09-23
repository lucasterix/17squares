"""Build verifier variants from the immutable producer source by exact-once patches.

Usage: /opt/homebrew/bin/python3 make_variants.py
Writes variants/<NAME>/{verify_rational_packing.py, reference_U.json,
control_packing_at_V.json, test_verifier.py} and variants/<NAME>.diff.
Exit 0 on success, 2 if any patch does not match its anchor exactly once or a
source hash differs from the pinned producer hash.

Variants
  O          producer verify_rational_packing.py verbatim (00050cf, sha f81c4eab...).
  R          minimal repair of A7-A9 (the target the repaired test must PASS):
             A7a duplicate JSON keys rejected (object_pairs_hook);
             A7b per-square keys must be exactly x, y, cos, sin; extra top-level keys listed;
             A7c ASCII canonical integers: -?(0|[1-9][0-9]*)(/[1-9][0-9]*)?;
             A8  RecursionError (and any other exception) while reading gives exit 2;
             A9  reference_U.json pinned by sha256 and its hash printed.
  <B>_M1float   projections on a rotated owner's axes use float axis components.
  <B>_M2limden  rotated squares' data rounded by limit_denominator(10**12).
  <B>_M3owner_i only the axes of the first square of each pair are tried.
  <B>_M4owner_j only the axes of the second square of each pair are tried.
  <B>_M5axis_sc second axis (s, c) instead of (-s, c).
  for B in {O, R}. The mutants are deliberately wrong; they are test targets only.

The producer's test_verifier.py is copied verbatim into every variant directory so
that it can be run against that variant (for information; it is the object of audit).
"""
import difflib
import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.join(HERE, 'object_00050cf')
OUT = os.path.join(HERE, 'variants')
PINNED = {
    'verify_rational_packing.py': 'f81c4eabb5a64bf99849250db3e05117586bf17b873157c4ab4af9edc6c4904a',
    'test_verifier.py': 'cbed0ec5bc4db13bbbe3f63ee2adf310a79800d6ee28826bdd93088c055cd9ab',
    'reference_U.json': '5442c89227944035f707f2ef763840ab898d64401289fade4b9397d4d817fa47',
    'control_packing_at_V.json': '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70',
}

REPAIR = [
    # A7c: ASCII canonical integers only.
    ("re.fullmatch(r'-?\\d+(?:/[1-9]\\d*)?', value)",
     "re.fullmatch(r'-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?', value)"),
    # A9: pinned reference hash.
    ("HERE = Path(__file__).resolve().parent\n",
     "HERE = Path(__file__).resolve().parent\n"
     "REFERENCE_SHA256 = '5442c89227944035f707f2ef763840ab898d64401289fade4b9397d4d817fa47'\n"
     "SQUARE_KEYS = ('x', 'y', 'cos', 'sin')\n\n\n"
     "def no_duplicate_keys(pairs):\n"
     "    keys = [k for k, _ in pairs]\n"
     "    if len(set(keys)) != len(keys):\n"
     "        raise ValueError('Duplicate JSON object key.')\n"
     "    return dict(pairs)\n"),
    ("    data = json.loads((HERE/'reference_U.json').read_text())\n",
     "    raw = (HERE/'reference_U.json').read_bytes()\n"
     "    if hashlib.sha256(raw).hexdigest() != REFERENCE_SHA256:\n"
     "        raise ValueError('reference_U.json does not match the pinned sha256.')\n"
     "    data = json.loads(raw)\n"),
    # A7b: exact per-square key set.
    ("    for row in squares:\n",
     "    for row in squares:\n"
     "        if not isinstance(row, dict) or set(row) != set(SQUARE_KEYS):\n"
     "            raise ValueError('Each square must have exactly the keys x, y, cos, sin.')\n"),
    ("            'pair_witnesses':witnesses,\n",
     "            'pair_witnesses':witnesses,\n"
     "            'reference_sha256':REFERENCE_SHA256,\n"
     "            'extra_top_level_keys':sorted(k for k in data if k not in ('L', 'squares')),\n"),
    # A7a and A8.
    ("        out = verify(json.loads(raw))\n",
     "        out = verify(json.loads(raw, object_pairs_hook=no_duplicate_keys))\n"),
    ("    except (ValueError, KeyError, TypeError, OSError, ZeroDivisionError) as exc:\n"
     "        print(json.dumps({'geometry':'INPUT_REJECTED', 'error':str(exc)}, indent=2))\n"
     "        return 2\n",
     "    except (ValueError, KeyError, TypeError, OSError, ZeroDivisionError,\n"
     "            RecursionError) as exc:\n"
     "        print(json.dumps({'geometry':'INPUT_REJECTED', 'error':str(exc)[:500]}, indent=2))\n"
     "        return 2\n"
     "    except Exception as exc:  # never a verdict\n"
     "        print(json.dumps({'geometry':'INTERNAL_ERROR', 'error':repr(exc)[:500]}, indent=2))\n"
     "        return 2\n"),
]

MUTANTS = {
    'M1float': [
        ("                c, s = qs[owner][2:]\n",
         "                c, s = qs[owner][2:]\n"
         "                if c*s != 0:  # MUTANT M1: float axis components for rotated owners\n"
         "                    c, s = float(c), float(s)\n")],
    'M2limden': [
        ("        qs.append(q)\n",
         "        if q[2]*q[3] != 0:  # MUTANT M2: bounded denominators for rotated squares\n"
         "            q = tuple(t.limit_denominator(10**12) for t in q)\n"
         "        qs.append(q)\n")],
    'M3owner_i': [("            for owner in (i, j):\n", "            for owner in (i,):  # MUTANT M3\n")],
    'M4owner_j': [("            for owner in (i, j):\n", "            for owner in (j,):  # MUTANT M4\n")],
    'M5axis_sc': [("((c, s), (-s, c))", "((c, s), (s, c))")],
}


def sha(path):
    with open(path, 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def apply(src, patches, label):
    for old, new in patches:
        n = src.count(old)
        if n != 1:
            print('PATCH ERROR in %s: anchor found %d times: %r' % (label, n, old[:60]))
            sys.exit(2)
        src = src.replace(old, new)
    return src


def write_variant(name, src, base_src):
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'verify_rational_packing.py'), 'w') as fh:
        fh.write(src)
    for f in ('reference_U.json', 'control_packing_at_V.json', 'test_verifier.py'):
        shutil.copyfile(os.path.join(OBJ, f), os.path.join(d, f))
    diff = difflib.unified_diff(base_src.splitlines(True), src.splitlines(True),
                                'base/verify_rational_packing.py', name + '/verify_rational_packing.py')
    with open(os.path.join(OUT, name + '.diff'), 'w') as fh:
        fh.writelines(diff)
    return sha(os.path.join(d, 'verify_rational_packing.py'))


def main():
    for f, h in PINNED.items():
        if sha(os.path.join(OBJ, f)) != h:
            print('HASH MISMATCH', f)
            return 2
    with open(os.path.join(OBJ, 'verify_rational_packing.py')) as fh:
        orig = fh.read()
    rep = apply(orig, REPAIR, 'R')
    made = {'O': write_variant('O', orig, orig), 'R': write_variant('R', rep, orig)}
    for base_name, base_src in (('O', orig), ('R', rep)):
        for mname, patches in MUTANTS.items():
            name = base_name + '_' + mname
            made[name] = write_variant(name, apply(base_src, patches, name), base_src)
    for k in sorted(made):
        print('%-14s %s' % (k, made[k]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
