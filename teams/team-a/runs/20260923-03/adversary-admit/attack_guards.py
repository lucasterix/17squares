#!/usr/bin/env python3
"""attack_guards.py -- adversary-admit, item 2: guards and exit codes of admit_indep.py.

Runs the verbatim copy object_copy/admit_indep.py (sha256 004215ae..., extracted with
`git show 8cff644:...`) as a SUBPROCESS on adversarial byte strings written to mut/guards/.
Each case states the exit code a strict reading of the documented contract requires
(0 feasible, 1 violation / not-improvement, 2 invalid).  A case is a FINDING when the
observed code differs.  The attempt to obtain a false 0 is the point of the exercise.
Replay (from this directory):  /opt/homebrew/bin/python3 attack_guards.py
"""
import json
import os
import subprocess
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.join(HERE, "object_copy", "admit_indep.py")
OUT = os.path.join(HERE, "mut", "guards")
PY = "/opt/homebrew/bin/python3"
os.makedirs(OUT, exist_ok=True)


def s(x):
    return str(F(x))


def grid_rows(n=17, spacing=1):
    return [{"x": s(F(2 * (k % 5) + 1, 2) * spacing), "y": s(F(2 * (k // 5) + 1, 2) * spacing),
             "cos": "1", "sin": "0"} for k in range(n)]


def dump(obj):
    return json.dumps(obj, indent=0).encode()


GRID = {"L": "5", "squares": grid_rows()}
cases = []   # (name, bytes, extra_args, expected_exit, note)


def add(name, raw, expected, note, args=()):
    cases.append((name, raw, list(args), expected, note))


add("G00_grid_valid", dump(GRID), 0, "valid 5x5 grid, exact contacts")
add("G00r_grid_valid_req", dump(GRID), 1, "feasible, L=5>U, --require-improvement", ["--require-improvement"])
add("G01_bom", b"\xef\xbb\xbf" + dump(GRID), 2, "UTF-8 BOM (strict: invalid JSON text)")
# JSON escapes decode to the same ASCII string: a compliant JSON reader sees "1/2"
g = dump(GRID).replace(b'"x": "1/2"', b'"x": "\\u0031/2"', 1)
add("G02_escaped_ascii_digit", g, 0, "escaped ASCII digit is the same JSON string; value 1/2 exactly")
g = dump(GRID).replace(b'"x": "1/2"', '"x": "\u0661/2"'.encode(), 1)
add("G03_arabic_indic_digit_string", g, 2, "Unicode digit in rational string")
g = dump(GRID).replace(b'"x": "1/2"', '"x": "\uff11/2"'.encode(), 1)
add("G04_fullwidth_digit_string", g, 2, "fullwidth digit")
g = dump(GRID).replace(b'"cos": "1"', '"cos": \u0661'.encode(), 1)
add("G05_unicode_digit_json_number", g, 2, "Unicode digit as bare JSON number")
g = dump(GRID).replace(b'"cos": "1"', b'"cos": "1", "\\u0063os": "0"', 1)
add("G06_escaped_duplicate_key", g, 2, "key cos duplicated through a JSON escape")
g = dump(GRID).replace(b'"sin": "0"', b'"sin": "0", "X": "7"', 1)
add("G07_uppercase_key", g, 2, "unknown key X")
g = dump(GRID).replace(b'"sin": "0"', b'"sin": "0", "x ": "7"', 1)
add("G08_key_trailing_space", g, 2, "unknown key 'x '")
g = dump(GRID).replace(b'"sin": "0"', b'"sin": "0", "x\\u0000": "7"', 1)
add("G09_key_nul", g, 2, "unknown key with NUL")
add("G10_L_int", dump({"L": 5, "squares": grid_rows()}), 0, "L as JSON integer")
add("G11_L_nonreduced", dump({"L": "10/2", "squares": grid_rows()}), 0, "L = 10/2 = 5 (exact value)")
add("G12_L_huge_denominator_below", dump({"L": "4" + "9" * 50 + "/" + "1" + "0" * 50, "squares": grid_rows()}), 1,
    "L = 4.99..9 (50 nines) < 5: wall violations")
rows = grid_rows(); rows[0] = dict(rows[0], x="-0/7")
add("G13_minus_zero_x", dump({"L": "5", "squares": rows}), 1, "x=-0 -> 0: square pokes out of left wall")
for nm, v in (("G14_den_zero", "1/0"), ("G15_den_negative", "1/-2"), ("G16_den_leading_zero", "1/02"),
              ("G17_num_leading_zero", "01/2"), ("G18_plus", "+1/2"), ("G19_space_inside", "1 /2"),
              ("G20_trailing_newline", "1/2\n"), ("G21_decimal", "0.5"), ("G22_exp_string", "5e-1"),
              ("G23_hex", "0x1"), ("G24_underscore", "1_0/20"), ("G25_empty_string", ""),
              ("G26_double_minus", "--1/2"), ("G27_minus_den", "-1/-2")):
    rows = grid_rows(); rows[0] = dict(rows[0], x=v)
    add(nm, dump({"L": "5", "squares": rows}), 2, "rational string %r" % v)
for nm, lit in (("G28_float", b"0.5"), ("G29_neg_zero_float", b"-0.0"), ("G30_exp_int", b"1E0"),
                ("G31_huge_exp", b"1e999999"), ("G32_nan", b"NaN"), ("G33_inf", b"-Infinity"),
                ("G34_true", b"true"), ("G35_null", b"null"), ("G36_list", b"[1,2]"), ("G37_obj", b'{"n":1}')):
    raw = dump(GRID).replace(b'"cos": "1"', b'"cos": ' + lit, 1)
    add(nm, raw, 2, "cos = %s" % lit.decode())
rows = grid_rows(); rows[0] = dict(rows[0], cos="6/10", sin="8/10")
add("G38_nonreduced_pythagorean", dump({"L": "5", "squares": rows}), 1,
    "cos,sin = 6/10, 8/10 (exact unit) in a tight grid: overlaps/walls")
rows = grid_rows(); rows[0] = dict(rows[0], cos="0", sin="-1")
add("G39_quarter_turn", dump({"L": "5", "squares": rows}), 0, "cos,sin=(0,-1): same square")
rows = grid_rows(); rows[0] = dict(rows[0], cos="-1", sin="0")
add("G40_half_turn", dump({"L": "5", "squares": rows}), 0, "cos,sin=(-1,0): same square")
rows = grid_rows(); rows[0] = dict(rows[0], cos="3/5", sin="3/5")
add("G41_nonunit", dump({"L": "5", "squares": rows}), 2, "cos^2+sin^2=18/25")
rows = grid_rows(); rows[0] = dict(rows[0], cos="1", sin="1/" + "1" + "0" * 40)
add("G42_nonunit_tiny", dump({"L": "5", "squares": rows}), 2, "sin=1e-40, cos=1 (norm 1+1e-80)")
add("G43_16", dump({"L": "5", "squares": grid_rows(16)}), 2, "16 squares")
add("G44_18", dump({"L": "5", "squares": grid_rows(18)}), 2, "18 squares (18th overlaps nothing? cell 17)")
add("G45_0", dump({"L": "5", "squares": []}), 2, "0 squares")
add("G46_17_with_null", dump({"L": "5", "squares": grid_rows(16) + [None]}), 2, "16 + null")
add("G47_trailing_garbage", dump(GRID) + b"x", 2, "trailing garbage")
add("G48_two_objects", dump(GRID) + dump(GRID), 2, "two concatenated objects")
add("G49_utf16", json.dumps(GRID).encode("utf-16"), 2, "UTF-16 bytes")
deep = b"[" * 50000 + b"]" * 50000
add("G50_deep_in_metadata", dump(GRID)[:-1].rstrip() + b', "note": ' + deep + b"}", 2, "deeply nested metadata")
rows = grid_rows(); rows[3] = dict(rows[3], note=[[[1]]], id={"a": [1, {"b": "c"}]})
add("G51_metadata_structured", dump({"L": "5", "squares": rows}), 0, "metadata keys note/id with nested values")
rows = grid_rows(); rows[3] = dict(rows[3], note=0.5)
add("G52_float_in_metadata", dump({"L": "5", "squares": rows}), 2, "float anywhere is rejected")
add("G53_extra_top_keys", dump(dict(GRID, U="4", claimed="improvement", l="4")), 0,
    "extra top-level keys are listed, L=5 used")
add("G54_squares_twice_top", dump(GRID)[:-1] + b', "squares": []}', 2, "duplicate top-level key squares")
add("G55_L_twice", dump(GRID)[:-1] + b', "L": "4"}', 2, "duplicate top-level key L")
num = "1" + "0" * 3999
rows = grid_rows(); rows[0] = dict(rows[0], x=num + "1/" + "2" + "0" * 3999)
add("G56_4001_digit_numerator", dump({"L": "5", "squares": rows}), 2, "4001-digit numerator")
add("G57_L_4400_digit_int", dump(GRID).replace(b'"L": "5"', b'"L": 1' + b"0" * 4400, 1), 2, "4401-digit JSON int")
add("G58_theta_key_allowed", dump({"L": "5", "squares": [dict(r, theta="0.3") for r in grid_rows()]}), 0,
    "--allow-extra-keys ignores theta (opt-in)", ["--allow-extra-keys"])
add("G59_theta_key_default", dump({"L": "5", "squares": [dict(r, theta="0.3") for r in grid_rows()]}), 2,
    "theta rejected by default")
add("G60_top_array", dump([GRID]), 2, "top-level array")
add("G61_squares_string", dump({"L": "5", "squares": "17"}), 2, "squares is a string")
add("G62_L_missing", dump({"squares": grid_rows()}), 2, "no L")
add("G63_L_zero", dump({"L": "0/3", "squares": grid_rows()}), 2, "L = 0")
add("G64_surrogate_digit", dump(GRID).replace(b'"x": "1/2"', b'"x": "\\ud835\\udfcf/2"', 1), 2,
    "math-bold digit one via surrogate escapes")
add("G65_lone_surrogate_key", dump(GRID).replace(b'"sin": "0"', b'"sin": "0", "\\ud800": 1', 1), 2,
    "unknown lone-surrogate key")
add("G66_lone_surrogate_top", dump(GRID)[:-1] + b', "\\udfff": 1}', 0, "lone-surrogate top-level key listed")


def run_case(name, raw, args):
    path = os.path.join(OUT, name + ".json")
    with open(path, "wb") as fh:
        fh.write(raw)
    r = subprocess.run([PY, OBJ, path] + args, capture_output=True, timeout=600,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    try:
        out = json.loads(r.stdout.decode())
        st = out.get("status", "?")
        err = out.get("error", "")
    except Exception:
        st, err = "NON-JSON", r.stderr.decode(errors="replace").strip().splitlines()[-1:] or ""
    return r.returncode, st, str(err)[:90]


def main():
    bad = 0
    for name, raw, args, exp, note in cases:
        code, st, err = run_case(name, raw, args)
        flag = "OK " if code == exp else "FINDING"
        bad += code != exp
        print("%s %-34s exit=%d exp=%d %-26s %s | %s" % (flag, name, code, exp, st, note[:52], err[:70]))
    # missing file and directory
    for nm, p in (("G67_missing_file", os.path.join(OUT, "does_not_exist.json")), ("G68_directory", OUT)):
        r = subprocess.run([PY, OBJ, p], capture_output=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        flag = "OK " if r.returncode == 2 else "FINDING"
        bad += r.returncode != 2
        print("%s %-34s exit=%d exp=2" % (flag, nm, r.returncode))
    # argparse misuse must not give 0
    for nm, extra in (("G69_typo_flag", ["--require-improvment"]), ("G70_flag_with_value", ["--require-improvement=1"])):
        r = subprocess.run([PY, OBJ, os.path.join(OUT, "G00_grid_valid.json")] + extra, capture_output=True,
                           env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        flag = "OK " if r.returncode == 2 else "FINDING"
        bad += r.returncode != 2
        print("%s %-34s exit=%d exp=2" % (flag, nm, r.returncode))
    print("guards: %d cases, %d findings" % (len(cases) + 4, bad))


if __name__ == "__main__":
    main()
