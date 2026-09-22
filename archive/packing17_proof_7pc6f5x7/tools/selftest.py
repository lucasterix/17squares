#!/usr/bin/env python3
"""Regression tests of the exact rational witness checker, not a math proof."""

from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import unittest

from verify_rational_packing import InvalidWitness, no_duplicate_keys, verify


def square(x, y, c="1", s="0"):
    return {"x": str(x), "y": str(y), "c": str(c), "s": str(s)}


def packing(L, *squares):
    return {"L": str(L), "squares": list(squares)}


class RationalPackingTests(unittest.TestCase):
    def test_grid17_and_all_pairs(self):
        path = Path(__file__).resolve().parents[1] / "certificates" / "grid17.json"
        data = json.loads(path.read_text(), object_pairs_hook=no_duplicate_keys)
        result = verify(data)
        self.assertEqual(result["pair_count"], 136)
        self.assertEqual(result["L"], "5")

    def test_edge_contact_is_permitted(self):
        result = verify(packing(2, square("1/2", "1/2"), square("3/2", "1/2")), 2)
        self.assertEqual(result["pair_separators"][0]["separation_margin"], "0")

    def test_vertex_contact_is_permitted(self):
        verify(packing(2, square("1/2", "1/2"), square("3/2", "3/2")), 2)

    def test_tiny_overlap_is_rejected(self):
        x = Fraction(3, 2) - Fraction(1, 10**30)
        with self.assertRaisesRegex(InvalidWitness, "interiors overlap"):
            verify(packing(2, square("1/2", "1/2"), square(x, "1/2")), 2)

    def test_tiny_boundary_overflow_is_rejected(self):
        x = Fraction(1, 2) - Fraction(1, 10**30)
        with self.assertRaisesRegex(InvalidWitness, "not contained"):
            verify(packing(1, square(x, "1/2")), 1)

    def test_rotation_and_boundary_contact(self):
        verify(packing("7/5", square("7/10", "7/10", "3/5", "4/5")), 1)

    def test_negative_orientation_coordinates(self):
        verify(packing("7/5", square("7/10", "7/10", "-3/5", "4/5")), 1)

    def test_oblique_edge_contact(self):
        a = square("7/10", "7/10", "3/5", "4/5")
        b = square("13/10", "3/2", "3/5", "4/5")
        result = verify(packing("11/5", a, b), 2)
        self.assertEqual(result["pair_separators"][0]["separation_margin"], "0")

    def test_oblique_overlap(self):
        t = 1-Fraction(1, 10**30)
        a = square("7/10", "7/10", "3/5", "4/5")
        b = square(Fraction(7, 10)+t*Fraction(3, 5),
                   Fraction(7, 10)+t*Fraction(4, 5), "3/5", "4/5")
        with self.assertRaisesRegex(InvalidWitness, "interiors overlap"):
            verify(packing("11/5", a, b), 2)

    def test_non_unit_orientation(self):
        with self.assertRaisesRegex(InvalidWitness, "not 1"):
            verify(packing(3, square(1, 1, 1, 1)), 1)

    def test_float_and_boolean_inputs_rejected(self):
        original = packing(1, square("1/2", "1/2"))
        for bad in (0.5, True, "0.5", "nan", "1/0"):
            data = deepcopy(original)
            data["squares"][0]["x"] = bad
            with self.assertRaises(InvalidWitness):
                verify(data, 1)

    def test_default_requires_seventeen(self):
        with self.assertRaisesRegex(InvalidWitness, "exactly 17"):
            verify(packing(1, square("1/2", "1/2")))

    def test_nonpositive_side(self):
        for L in (0, -1):
            with self.assertRaisesRegex(InvalidWitness, "positive"):
                verify(packing(L, square("1/2", "1/2")), 1)

    def test_duplicate_json_keys_rejected(self):
        with self.assertRaisesRegex(InvalidWitness, "duplicate JSON key"):
            json.loads('{"L": 1, "L": 2}', object_pairs_hook=no_duplicate_keys)

    def test_coincident_squares_rejected(self):
        a = square("1/2", "1/2")
        with self.assertRaisesRegex(InvalidWitness, "interiors overlap"):
            verify(packing(1, a, a), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
