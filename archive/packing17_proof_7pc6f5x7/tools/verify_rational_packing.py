#!/usr/bin/env python3
"""Check rational packing witnesses using exact Fraction arithmetic.

Schema: {"L": "p/q", "squares": [{"x": ..., "y": ..., "c": ..., "s": ...}]}.
Integers and rational strings are allowed; floating-point inputs are rejected.
The command-line interface requires exactly 17 squares. The function's count
parameter exists for small tests. c and s may have either sign and must obey
c*c+s*s=1 exactly. Geometric soundness uses the separating-axis equivalence
proved in notes/SEED_DERIVATIONS.md, which still needs independent audit.

This verifies an upper-bound witness, never a universal lower bound. It does
not handle algebraic irrational coordinates or certify the candidate L_B.
"""

import argparse
from fractions import Fraction
import json
from pathlib import Path
import re
import sys


class InvalidWitness(ValueError):
    pass


RATIONAL = re.compile(r"[+-]?[0-9]+(?:/[1-9][0-9]*)?\Z")


def rational(value, label):
    if type(value) is int:
        return Fraction(value)
    if isinstance(value, str) and RATIONAL.fullmatch(value):
        return Fraction(value)
    raise InvalidWitness(f"{label}: expected an integer or exact rational string")


def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InvalidWitness(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def support(u, v, w):
    return (abs(dot(u, w)) + abs(dot(v, w))) / 2


def verify(data, expected_count=17):
    if type(expected_count) is not int or expected_count <= 0:
        raise InvalidWitness("expected_count must be a positive integer")
    if not isinstance(data, dict) or set(data) != {"L", "squares"}:
        raise InvalidWitness("top-level keys must be exactly L and squares")
    L = rational(data["L"], "L")
    if L <= 0:
        raise InvalidWitness("L must be positive")
    squares = data["squares"]
    if not isinstance(squares, list) or len(squares) != expected_count:
        raise InvalidWitness(f"expected exactly {expected_count} squares")

    parsed = []
    for i, item in enumerate(squares, start=1):
        if not isinstance(item, dict) or set(item) != {"x", "y", "c", "s"}:
            raise InvalidWitness(f"square {i}: keys must be exactly x, y, c, s")
        x, y, c, s = (
            rational(item[key], f"square {i}.{key}") for key in ("x", "y", "c", "s")
        )
        if c*c + s*s != 1:
            raise InvalidWitness(f"square {i}: c^2+s^2 is not 1")
        extent = (abs(c) + abs(s)) / 2
        if not (extent <= x <= L-extent and extent <= y <= L-extent):
            raise InvalidWitness(f"square {i}: not contained in the container")
        parsed.append(((x, y), (c, s), (-s, c)))

    separators = []
    for i in range(expected_count):
        ai, ui, vi = parsed[i]
        for j in range(i+1, expected_count):
            aj, uj, vj = parsed[j]
            delta = (aj[0]-ai[0], aj[1]-ai[1])
            for owner, axis_name, w in (
                (i, "u", ui), (i, "v", vi), (j, "u", uj), (j, "v", vj)
            ):
                distance = abs(dot(delta, w))
                threshold = support(ui, vi, w) + support(uj, vj, w)
                if distance >= threshold:
                    separators.append({
                        "i": i+1,
                        "j": j+1,
                        "axis_owner": owner+1,
                        "axis_name": axis_name,
                        "axis": [str(w[0]), str(w[1])],
                        "absolute_center_projection": str(distance),
                        "sum_support_radii": str(threshold),
                        "separation_margin": str(distance-threshold),
                    })
                    break
            else:
                raise InvalidWitness(f"squares {i+1} and {j+1}: interiors overlap")

    return {
        "valid_rational_witness": True,
        "scope": "construction only; no universal lower bound",
        "arithmetic": "exact fractions",
        "L": str(L),
        "square_count": expected_count,
        "pair_count": len(separators),
        "pair_separators": separators,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("witness", type=Path)
    args = parser.parse_args()
    try:
        with args.witness.open(encoding="utf-8") as stream:
            data = json.load(stream, object_pairs_hook=no_duplicate_keys)
        result = verify(data)
    except (InvalidWitness, OSError, json.JSONDecodeError) as error:
        print(json.dumps({"valid_rational_witness": False, "error": str(error)}))
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
