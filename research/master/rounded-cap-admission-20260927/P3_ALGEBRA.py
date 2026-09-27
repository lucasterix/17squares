"""Small exact polynomial identity check for the new P3 author proof.

This does not replace the geometric proof or its independent audit.
No network, sampling, optimizer, or external dependencies are used.
"""
from fractions import Fraction as F
import json


def mul(a, b):
    result = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            result[i + j] += x * y
    return result


def sub(a, b):
    result = [F(0)] * max(len(a), len(b))
    for i, x in enumerate(a):
        result[i] += x
    for i, x in enumerate(b):
        result[i] -= x
    return result


def need(condition, message):
    if not condition:
        raise AssertionError(message)


# H=A/(2D); W=B/(D C). Verify A B - 2 D^2 C equals the
# factorized numerator t*((1-4t)*(2-t-2t^2)+t^5).
A = [1, 2, -1]
B = [2, -2, -1, 2, 1]
D = [1, 0, 1]
C = [1, 0, -1]
left = sub(mul(A, B), [2 * x for x in mul(mul(D, D), C)])
right = mul([0, 1], sub(mul([1, -4], [2, -1, -2]), [0, 0, 0, 0, 0, -1]))
need(left == right, "P3 polynomial identity")
need(F(9, 4) ** 2 > 5, "sqrt(5)-2 < 1/4")
need(2 - F(1, 4) - 2 * F(1, 4) ** 2 > 0, "positive factor on [0,1/4]")
need(F(1, 5) < F(1, 4), "1/sqrt(5) < 1/2")
print(json.dumps({"status": "PASS", "numerator_coefficients": [str(x) for x in left],
                  "scope": "Exact identity and rational endpoint comparisons only; independent analytic audit pending."}, indent=2))
