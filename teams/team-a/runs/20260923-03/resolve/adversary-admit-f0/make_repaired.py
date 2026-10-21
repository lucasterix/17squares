#!/usr/bin/env python3
"""make_repaired.py -- resolve/adversary-admit-f0.

Builds two repaired copies of the object admit_indep.py (commit 8cff644, copied verbatim to
object_8cff644/admit_indep.py) by exact, uniquely anchored text substitutions:

  repaired/admit_indep_RA1.py  the adversary's one-line repair R-A only
                               (sys.set_int_max_str_digits(0) right after parsing), rebuilt here
                               from the object so that it can be compared with the adversary's file;
  repaired/admit_indep_R2.py   this resolver's repair of all four findings:
      R-A' parse under the interpreter's DEFAULT int<->str limit (4300 digits, independent of
           PYTHONINTMAXSTRDIGITS and of earlier calls), lift the limit (0) for everything after
           parsing, and restore the caller's limit on return (no process-global side effect);
      R-B  docstring: states exactly what is and is not rejected about nesting / ignored keys;
      R-C  every violation is printed (the [:40] slice is removed);
      R-D  new output field "improvement" = feasible AND L < U (the old field is kept).

Every anchor must occur exactly once in the object, otherwise the script aborts.
Replay:  /opt/homebrew/bin/python3 make_repaired.py
"""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.join(HERE, "object_8cff644", "admit_indep.py")
OBJ_SHA = "004215ae53fb1ee41023ba2277fece9e8053306c8a23d7dc8243692ed49f3848"


def sub(text, old, new):
    n = text.count(old)
    if n != 1:
        raise SystemExit("anchor occurs %d times: %r" % (n, old[:60]))
    return text.replace(old, new)


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def main():
    if sha(OBJ) != OBJ_SHA:
        raise SystemExit("object hash mismatch")
    src = open(OBJ, encoding="utf-8").read()
    os.makedirs(os.path.join(HERE, "repaired"), exist_ok=True)

    # ---- RA1: the adversary's one-line repair, rebuilt ----
    ra1 = sub(src, "    out.update(notes)\n",
              "    out.update(notes)\n"
              "    sys.set_int_max_str_digits(0)      # auditor's repair R-A: lift the int->str limit after parsing\n")
    p1 = os.path.join(HERE, "repaired", "admit_indep_RA1.py")
    with open(p1, "w", encoding="utf-8") as fh:
        fh.write(ra1)

    # ---- R2: this resolver's repair ----
    r2 = src
    # R-B: docstring on what is rejected
    r2 = sub(r2,
             "  --allow-extra-keys).  Every numeric value is a JSON integer or an ASCII\n"
             "  string  -?(0|[1-9][0-9]*)(/[1-9][0-9]*)?  (at most 4000 digits per part).\n",
             "  --allow-extra-keys).  Each required value (L, x, y, cos, sin) is a JSON\n"
             "  integer or an ASCII string  -?(0|[1-9][0-9]*)(/[1-9][0-9]*)?  (at most\n"
             "  4000 digits per part).\n")
    r2 = sub(r2,
             "  JSON floats, exponents, NaN/Infinity, booleans, null, decimal strings,\n"
             "  duplicated keys, non-UTF-8 bytes and malformed/deeply nested JSON are\n"
             "  rejected.  Each (cos, sin) must satisfy cos^2 + sin^2 = 1 exactly; L > 0.\n",
             "  Rejected anywhere in the file: JSON floats, exponents, NaN/Infinity,\n"
             "  duplicated keys, non-UTF-8 bytes, malformed JSON, and JSON the parser\n"
             "  cannot read (nesting beyond its recursion limit; a JSON integer longer\n"
             "  than the interpreter's default 4300-digit limit).  Rejected wherever a\n"
             "  number is required: booleans, null, lists, objects, decimal strings and\n"
             "  parts longer than 4000 digits.  Values under ignored keys are not\n"
             "  inspected further (e.g. deep nesting there is accepted and cannot affect\n"
             "  the verdict).  Each (cos, sin) must satisfy cos^2 + sin^2 = 1 exactly;\n"
             "  L > 0.\n")
    # R-A': exit-2 semantics in the docstring
    r2 = sub(r2,
             "  2  invalid or unsupported input, or an internal inconsistency between the\n"
             "     redundant exact computations (never a pass).\n",
             "  2  invalid input; an internal inconsistency between the redundant exact\n"
             "     computations; or an environmental failure such as memory exhaustion\n"
             "     (status INTERNAL_ERROR).  Never a pass.  A valid input never gets\n"
             "     exit 2 from Python's int<->str digit limit: parsing runs under the\n"
             "     default limit, everything after parsing with the limit lifted.\n")
    # R-A': wrapper with parse-time default limit, restore on return
    r2 = sub(r2,
             "def run(raw, require_improvement=False, want_witnesses=False, allow_extra_keys=False, reference=None):\n"
             "    \"\"\"Return (exit_code, report_dict).  Never raises.\"\"\"\n",
             "def run(*args, **kwargs):\n"
             "    \"\"\"Return (exit_code, report_dict).  Never raises.\n"
             "\n"
             "    Repair R-A' (resolve/adversary-admit-f0): parsing always runs under the\n"
             "    interpreter's DEFAULT int<->str digit limit (4300 >= MAX_DIGITS), whatever\n"
             "    the environment or an earlier call set; _run lifts the limit (0) after\n"
             "    parsing; the caller's limit is restored on return.\"\"\"\n"
             "    saved = sys.get_int_max_str_digits()\n"
             "    sys.set_int_max_str_digits(sys.int_info.default_max_str_digits)\n"
             "    try:\n"
             "        return _run(*args, **kwargs)\n"
             "    except Exception as exc:           # hardening: run() never raises\n"
             "        return 2, {\"status\": \"INTERNAL_ERROR\", \"error\": type(exc).__name__}\n"
             "    finally:\n"
             "        sys.set_int_max_str_digits(saved)\n"
             "\n"
             "\n"
             "def _run(raw, require_improvement=False, want_witnesses=False, allow_extra_keys=False, reference=None):\n")
    r2 = sub(r2, "    out.update(notes)\n",
             "    out.update(notes)\n"
             "    sys.set_int_max_str_digits(0)      # R-A: no int->str limit after parsing (restored by run)\n")
    # R-D
    r2 = sub(r2, "    out[\"strictly_below_reference\"] = (cmp == \"less\")\n",
             "    out[\"strictly_below_reference\"] = (cmp == \"less\")      # L < U only; says nothing on feasibility\n"
             "    out[\"improvement\"] = (cmp == \"less\") and not geo[\"violations\"]   # R-D: feasible AND L < U\n")
    # R-C
    r2 = sub(r2, "    out[\"violations\"] = geo[\"violations\"][:40]\n",
             "    out[\"violations\"] = geo[\"violations\"]      # R-C: every violation is listed\n")
    r2 = sub(r2, "\"admit_indep.py (Team A 20260923-03)\"",
             "\"admit_indep.py (Team A 20260923-03; repair R2 of resolve/adversary-admit-f0)\"")
    p2 = os.path.join(HERE, "repaired", "admit_indep_R2.py")
    with open(p2, "w", encoding="utf-8") as fh:
        fh.write(r2)
    for p in (OBJ, p1, p2):
        print(sha(p), os.path.relpath(p, HERE))


if __name__ == "__main__":
    main()
