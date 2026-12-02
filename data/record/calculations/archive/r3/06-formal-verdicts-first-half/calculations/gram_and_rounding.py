#!/usr/bin/env python3
"""Exact checks for the Step 5 comparison. Requires SymPy.

Run: python calculations/gram_and_rounding.py
This is a mathematical calculation, not a Lean compilation.
"""
from fractions import Fraction
import json
import sympy as s


def simp_matrix(matrix):
    return matrix.applyfunc(s.simplify)


def show_matrix(matrix):
    return [[str(s.simplify(matrix[i, j])) for j in range(matrix.cols)]
            for i in range(matrix.rows)]


def main():
    q = s.sqrt(2)
    alpha = s.sqrt(1 + q)
    beta = s.sqrt(q - 1)
    # The columns are the two vectors. sigma(alpha) = i beta, and
    # sigma^c(alpha) = -i beta because alpha is real at the original place.
    original = s.Matrix([[alpha, 1], [0, 1]])
    conjugated = s.Matrix([[s.I * beta, 1], [0, 1]])
    conjugate_partner = s.Matrix([[-s.I * beta, 1], [0, 1]])
    gram = simp_matrix(original.H * original)
    gram_sigma = simp_matrix(conjugated.H * conjugated)
    gram_sigma_c = simp_matrix(conjugate_partner.H * conjugate_partner)
    mixed = simp_matrix(conjugate_partner.H * conjugated)
    h = s.simplify(gram.det())
    sigma_h = s.simplify(mixed.det())
    h_sigma = s.simplify(gram_sigma.det())
    h_sigma_c = s.simplify(gram_sigma_c.det())
    assert s.simplify(alpha**4 - 2 * alpha**2 - 1) == 0
    assert s.simplify((s.I * beta)**4 - 2 * (s.I * beta)**2 - 1) == 0
    t = s.Symbol('t')
    assert s.Poly(t**4 - 2 * t**2 - 1, t).is_irreducible
    assert h == 1 + q
    assert sigma_h == 1 - q
    assert h_sigma == q - 1
    assert h_sigma_c == q - 1
    assert s.simplify(sigma_h**2 - h_sigma * h_sigma_c) == 0
    assert s.simplify(h * sigma_h) == -1

    # Exact ramp and floor arithmetic for p = 3, a = 101, w = 1.
    a, p, w = 101, 3, 1
    powers = [p, p**3]
    ramps = [max(Fraction(a, n) - w, Fraction(0)) for n in powers]
    total = sum(ramps, Fraction(0))
    floors_separately = sum(x.numerator // x.denominator for x in ramps)
    floor_total = total.numerator // total.denominator
    assert total == Fraction(956, 27)
    assert floors_separately == 34
    assert floor_total == 35
    assert total - floors_separately == Fraction(38, 27)
    assert total - floor_total == Fraction(11, 27)
    # Floors in the proof are integer floors even if gain - error is negative.
    examples = []
    for value in [Fraction(956, 27), Fraction(1, 3), Fraction(-1, 3)]:
        floor_value = value.numerator // value.denominator
        loss = value - floor_value
        assert Fraction(0) <= loss < Fraction(1)
        examples.append({"net_gain": str(value), "floor": floor_value,
                         "rounding_loss": str(loss)})

    print(json.dumps({
        "calculation": "Exact two-vector mixed Gram example and rational rounding",
        "sympy_version": s.__version__,
        "scope": "A mathematical model of the linked inequalities; no claim of Lean compilation.",
        "gram": {
            "alpha": str(alpha), "beta": str(beta),
            "original_gram": show_matrix(gram),
            "mixed_gram_sigma_of_original": show_matrix(mixed),
            "gram_of_sigma_vectors": show_matrix(gram_sigma),
            "H": str(h), "sigma_H": str(sigma_h),
            "H_sigma": str(h_sigma), "H_sigma_c": str(h_sigma_c),
            "determinant_cauchy_schwarz_equality": True,
            "norm_H_from_Q_sqrt2": str(s.simplify(h * sigma_h)),
            "norm_H_from_Q_alpha": str(s.simplify((h * sigma_h)**2))
        },
        "ramp": {
            "a": a, "p": p, "w": w,
            "active_odd_powers": powers,
            "terms": [str(x) for x in ramps], "total": str(total),
            "sum_of_floors": floors_separately,
            "floor_of_sum": floor_total,
            "sum_of_individual_losses": str(total - floors_separately),
            "aggregate_loss": str(total - floor_total),
            "integer_floor_examples": examples
        },
        "all_exact_checks_passed": True
    }, indent=2))


if __name__ == "__main__":
    main()
