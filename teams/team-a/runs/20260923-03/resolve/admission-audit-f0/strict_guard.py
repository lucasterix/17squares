"""Repaired input guard (proposal) for the exact admission format, item A7.

Own code, standard library only, no assert statements (safe under python -O,
although python -O is never used). It is a drop-in replacement for the parse
and guard part of the master prototype `verify_rational_packing.py`
(00050cf, lines 18-23, 111-123 and the json.loads call on line 168).

Canonical input language C (what `load_candidate` accepts):
  C1  bytes decode as strict UTF-8; no byte order mark;
  C2  the text is JSON; every object (at every depth) has pairwise distinct
      member names, compared AFTER unescaping (so "x" and "\\u0078" collide);
  C3  no JSON non-integer number (fraction/exponent) and no NaN/Infinity;
  C4  top level is an object with members "L" and "squares"; other top-level
      members are allowed and REPORTED (the master control has "note");
  C5  "squares" is an array of exactly 17 objects, each with members
      x, y, cos, sin; other per-square members are REJECTED by default
      (policy 'reject') or reported (policy 'report');
  C6  each of L, x, y, cos, sin is a JSON integer, or a string whose decoded
      content fully matches the ASCII grammar
          -?(0|[1-9][0-9]*)(/[1-9][0-9]*)?
      (leading zeros additionally allowed with leading_zeros=True);
  C7  L > 0 and cos^2 + sin^2 = 1 exactly for every square.

Denotation: [[F]] = (L, ((x_i, y_i, cos_i, sin_i))_{i=0..16}) in array order,
numerals read in base 10.
"""
import json
import re
from fractions import Fraction

SQUARE_KEYS = ('x', 'y', 'cos', 'sin')
_NUM_CANON = re.compile(r'(-?)(0|[1-9][0-9]*)(?:/([1-9][0-9]*))?', re.ASCII)
_NUM_LZ = re.compile(r'(-?)([0-9]+)(?:/([1-9][0-9]*))?', re.ASCII)


class InputError(ValueError):
    """The file is outside the canonical language C (exit code 2)."""


def _no_duplicate_names(pairs):
    seen = set()
    for name, _ in pairs:
        if name in seen:
            raise InputError('duplicate member name %r in one JSON object' % (name,))
        seen.add(name)
    return dict(pairs)


def _reject_nonint_number(token):
    raise InputError('JSON non-integer number %r is not admitted' % (token,))


def _reject_constant(token):
    raise InputError('JSON constant %r is not admitted' % (token,))


def load_json_strict(raw):
    """C1-C3. Returns the JSON value; raises InputError otherwise."""
    if not isinstance(raw, (bytes, bytearray)):
        raise InputError('input must be bytes')
    try:
        text = bytes(raw).decode('utf-8', errors='strict')
    except UnicodeDecodeError as exc:
        raise InputError('not UTF-8: %s' % exc) from None
    if text.startswith('﻿'):
        raise InputError('byte order mark not admitted')
    try:
        return json.loads(text, object_pairs_hook=_no_duplicate_names,
                          parse_float=_reject_nonint_number,
                          parse_constant=_reject_constant)
    except InputError:
        raise
    except (ValueError, RecursionError) as exc:
        # ValueError covers JSONDecodeError and the int-digit limit.
        raise InputError('malformed JSON: %s' % type(exc).__name__) from None


def rational_strict(value, leading_zeros=False):
    """C6. Exact value of an admitted numeral; InputError otherwise."""
    if type(value) is int:          # bool is excluded: type(True) is bool
        return Fraction(value)
    if not isinstance(value, str):
        raise InputError('numeral must be a JSON integer or a string, got %s'
                         % type(value).__name__)
    m = (_NUM_LZ if leading_zeros else _NUM_CANON).fullmatch(value)
    if m is None:
        raise InputError('numeral %r outside the ASCII grammar' % (value,))
    sign, num, den = m.group(1), m.group(2), m.group(3)
    try:
        n = int(num, 10)
        d = int(den, 10) if den is not None else 1
    except ValueError as exc:       # the int-digit limit
        raise InputError('numeral too long: %s' % exc) from None
    if d <= 0:                      # unreachable by the grammar; kept as a guard
        raise InputError('denominator must be positive')
    return Fraction(-n if sign else n, d)


def load_candidate(raw, unknown_square_keys='reject', leading_zeros=False):
    """C1-C7. Returns (L, squares, report) with exact Fractions."""
    if unknown_square_keys not in ('reject', 'report'):
        raise InputError('unknown policy')
    data = load_json_strict(raw)
    if type(data) is not dict:
        raise InputError('top level must be an object')
    for key in ('L', 'squares'):
        if key not in data:
            raise InputError('missing top-level member %r' % key)
    L = rational_strict(data['L'], leading_zeros)
    if L <= 0:
        raise InputError('L must be positive')
    rows = data['squares']
    if type(rows) is not list or len(rows) != 17:
        raise InputError('squares must be an array of exactly 17 objects')
    report = {'unknown_top_level_members': sorted(k for k in data if k not in ('L', 'squares')),
              'unknown_square_members': {}}
    squares = []
    for i, row in enumerate(rows):
        if type(row) is not dict:
            raise InputError('square %d is not an object' % i)
        missing = [k for k in SQUARE_KEYS if k not in row]
        if missing:
            raise InputError('square %d misses %s' % (i, missing))
        extra = sorted(k for k in row if k not in SQUARE_KEYS)
        if extra:
            if unknown_square_keys == 'reject':
                raise InputError('square %d has undocumented members %s' % (i, extra))
            report['unknown_square_members'][str(i)] = extra
        q = tuple(rational_strict(row[k], leading_zeros) for k in SQUARE_KEYS)
        if q[2] * q[2] + q[3] * q[3] != 1:
            raise InputError('square %d: cos^2+sin^2 != 1' % i)
        squares.append(q)
    return L, squares, report
