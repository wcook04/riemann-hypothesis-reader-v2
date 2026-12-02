#!/usr/bin/env python3
"""Exact arithmetic accompanying the new Step 9 deductions.

Command (from the return directory):
    python3 calculations/cancellation_refinement.py

Only the standard library is used. Coefficient comparisons are exact.
Decimal logarithms below illustrate the coefficient; they are not certificates.
The proofs of the real inequalities appear in the returned TeX and report.
"""
from fractions import Fraction as F
from decimal import Decimal, localcontext
import json


def add(a, b):
    """Pairs are coefficients of the independent symbols (n,D)."""
    return tuple(x + y for x, y in zip(a, b))


def scale(c, a):
    return tuple(c * x for x in a)


def main():
    n, D = (1, 0), (0, 1)
    d_minus_n = add(D, scale(-1, n))
    original = {
        "h": add(n, scale(-1, D)),
        "E": add(scale(3, D), n),
        "I": scale(2, D),
    }
    refined = {
        "h": scale(-1, d_minus_n),
        "E": add(scale(4, n), scale(3, d_minus_n)),
        "I": add(scale(2, n), scale(2, d_minus_n)),
    }
    assert original == refined
    print("EXACT IDENTITY: (n-D)h+(3D+n)E+2DI")
    print("              = n(4E+2I)+(D-n)(3E+2I-h)")
    print("Coefficients in (n,D): " + json.dumps(original, sort_keys=True))
    print("For n>0, D>=n and h>=3E+2I, division gives m rem<=4E+2I.")

    # These integer comparisons certify the constants in the hand proof.
    assert 2**396 >= 63
    assert 3 + 2 * 30 == 63
    assert 4 + 2 * 10 * 2 == 44
    assert F(44) + F(40, 45) < 45
    assert 7 + 40 * 3 == 127
    assert 8 + 40 * 3 == 128
    print("SCALE PROOF: h/E>=x^4/L^4>=L^396>=63 for L>=2 and x>=L^100.")
    print("I/E<=30 for b>=3, so 3E+2I<=63E<=h.")
    print("EXACT THRESHOLD: 44+40/45=" + str(F(44) + F(40, 45)))
    print("                 <45; therefore L>=45 suffices for the last absorption.")
    print("This is a sufficient threshold for the final comparison, not all construction data.")

    # A sharp algebraic equality and a case where the missing rank helps.
    for dim, count, h, E, I in [(100, 100, 1000, 5, 2),
                               (100, 99, 1000, 5, 2),
                               (100, 50, 1000, 5, 2),
                               (100, 1, 1000, 5, 2)]:
        bound = F((count-dim)*h+(3*dim+count)*E+2*dim*I, count)
        new = 4*E+2*I + (F(dim,count)-1)*(3*E+2*I-h)
        assert bound == new and bound <= 4*E+2*I
        print(f"LEDGER D={dim}, n={count}: exact upper bound {bound}; uniform bound {4*E+2*I}.")
    print("These ledgers test the algebra; only the original nearly full ranks invoke Theorem C.")

    # The sign of h is essential in the sign-only comparison.
    dim, count, h, E, I = 100, 50, -1000, 0, 0
    bound = F((count-dim)*h+(3*dim+count)*E+2*dim*I, count)
    assert bound == 1000 and bound > 4*E+2*I
    print("SIGN CONTROL: h=-1000, D=100, n=50, E=I=0 gives positive upper allowance 1000.")
    print("The negative-h ledger cannot justify discarding (n-D)h.")

    # Signed remainder versus unforced factor: a countermodel to the discarded inference.
    main_term, rem, forced, unused, log_size, size_error = 100, -10, 90, 10, 100, 1
    assert forced == main_term + rem
    assert log_size == forced + unused <= main_term + size_error
    assert unused >= 0 and unused > size_error
    assert rem + unused <= size_error
    print("COFACTOR CONTROL: main=100, remainder=-10, forced=90, unused=10, log-size=100, size error=1.")
    print("Both displayed hypotheses hold, yet the unused factor has log 10>1.")
    print("This is an algebraic countermodel to that inference, not a prime-sum construction.")

    with localcontext() as ctx:
        ctx.prec = 70
        for L in [45, 127, 1000]:
            x = Decimal(L)
            coefficient = Decimal(44) + 20 * (2 + (-2*x).exp()).ln() / x
            print(f"ILLUSTRATION L={L}: coefficient={coefficient:.40f}")
    print("All exact checks passed.")


if __name__ == "__main__":
    main()
