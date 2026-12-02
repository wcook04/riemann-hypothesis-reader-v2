#!/usr/bin/env python3
"""Exact and interval calculations for Step 7 and the d=23 illustration.

Run: python calculations/period_checks.py
Dependency: python-flint 0.9.0 (FLINT Arb/Acb ball arithmetic).
The source identities are named in notes/evidence/period.json in the final return.
No Lean build is performed by this script.
"""

from fractions import Fraction
from math import factorial, isqrt
import json
import platform

import flint
from flint import acb, acb_series, arb, ctx, dirichlet_char

ctx.prec = 256
ctx.cap = 2
DIGITS = 55


def ball(x):
    """Enclose an exact rational, without passing through a binary float."""
    x = Fraction(x)
    return arb(x.numerator) / arb(x.denominator)


def show(x):
    return x.str(DIGITS)


def legendre(a, p):
    t = pow(a % p, (p - 1) // 2, p)
    return -1 if t == p - 1 else t


def primes_to(n):
    return [p for p in range(2, n + 1)
            if all(p % k for k in range(2, isqrt(p) + 1))]


def ramp(n, d):
    """Finite rational combination of log p, including the ramified prime."""
    result = arb(0)
    coefficients = {}
    for p in primes_to(n):
        q, e = p, 1
        c = Fraction(0)
        while q <= n:
            c += (1 - legendre(p, d) ** e) * Fraction(n - q, q)
            q, e = q * p, e + 1
        if c:
            coefficients[str(p)] = str(c)
            result += ball(c) * arb(p).log()
    return result, coefficients


# Arithmetic in Q[a]/(a^3-a-1); every entry is an exact Fraction.
ZERO = (Fraction(0),) * 3
ONE = (Fraction(1), Fraction(0), Fraction(0))


def add(x, y):
    return tuple(a + b for a, b in zip(x, y))


def scale(x, a):
    return tuple(c * a for c in x)


def mul(x, y):
    c = [Fraction(0)] * 5
    for i in range(3):
        for j in range(3):
            c[i + j] += x[i] * y[j]
    # a^4 = a^2 + a and a^3 = a + 1.
    c[2] += c[4]
    c[1] += c[4] + c[3]
    c[0] += c[3]
    return tuple(c[:3])


def norm(x):
    a, b, c = x
    # Determinant of multiplication by a+b*a+c*a^2 in the basis 1,a,a^2.
    return (a * ((a + c) ** 2 - b * (b + c))
            - c * (b * (a + c) - c * (b + c))
            + b * (b * b - c * (a + c)))


def derivatives_23(max_n):
    """Coefficients of t=-2 wp/wp' for y^2=x^3+A*x+B.

    wp=z^-2+sum c[2k] z^(2k), with c[2]=g2/20=-A/5,
    c[4]=g3/28=-B/7, and wp''=6wp^2-g2/2. Thus
    ((2k)(2k-1)-12)c[2k]=6 sum c[2i]c[2(k-1-i)].
    Then t=z*(z^2 wp)/(-z^3 wp'/2).
    """
    A = tuple(map(Fraction, [-1321920, -2315520, -1747440]))
    B = tuple(map(Fraction, [1387435392, 2434707072, 1837866240]))
    c = {1: scale(A, Fraction(-1, 5)), 2: scale(B, Fraction(-1, 7))}
    for k in range(3, (max_n - 3) // 2 + 1):
        convolution = ZERO
        for i in range(1, k - 1):
            convolution = add(convolution, mul(c[i], c[k - 1 - i]))
        c[k] = scale(convolution, Fraction(6, (2 * k) * (2 * k - 1) - 12))
    # Work in v=z^2. t/z = (1+sum c[k]v^(k+1))/(1-sum k*c[k]v^(k+1)).
    mmax = (max_n - 1) // 2
    numerator = {0: ONE, **{k + 1: value for k, value in c.items()}}
    denominator = {0: ONE, **{k + 1: scale(value, -k) for k, value in c.items()}}
    quotient = {0: ONE}
    for m in range(1, mmax + 1):
        value = numerator.get(m, ZERO)
        for i in range(1, m + 1):
            if i in denominator:
                value = add(value, scale(mul(denominator[i], quotient[m - i]), -1))
        quotient[m] = value
    return {2 * m + 1: scale(value, factorial(2 * m + 1))
            for m, value in quotient.items()}


def close_zero(z, tolerance="1e-65"):
    """The computed interval must contain 0 and be narrow, not merely overlap."""
    assert z.contains(0)
    assert abs(z).upper() < arb(tolerance)


def check_printed_rounding(value, printed):
    """Check that the entire enclosure lies in an exact two-decimal rounding bin."""
    centre = Fraction(printed)
    lower, upper = centre - Fraction(1, 200), centre + Fraction(1, 200)
    passed = bool(value > ball(lower) and value < ball(upper))
    assert passed, (value, printed, lower, upper)
    return {"printed": printed, "rounding_interval_lower": str(lower),
            "rounding_interval_upper": str(upper), "whole_enclosure_inside": passed}


def main():
    result = {"python": platform.python_version(), "python_flint": flint.__version__,
              "precision_bits": ctx.prec,
              "status": "Exact finite arithmetic and certified Arb/Acb enclosures; no Lean replay."}

    chi = dirichlet_char(23, 22)
    assert chi.is_real() and chi.is_primitive() and chi.order() == 2 and chi.parity() == 1
    assert all(chi(a) == acb(legendre(a, 23)) for a in range(23))
    L_at_1 = acb_series([1, 1], prec=2).dirichlet_l(chi)
    L_at_0 = acb_series([0, 1], prec=2).dirichlet_l(chi)
    log_deriv_1 = L_at_1[1] / L_at_1[0]
    log_deriv_0 = L_at_0[1] / L_at_0[0]
    close_zero(L_at_0[0] - 3)
    gamma_sum = sum((legendre(a, 23) * ball(Fraction(a, 23)).lgamma()
                     for a in range(1, 23)), arb(0))
    log_omega_cs = arb.pi().log() / 2 + gamma_sum / 6
    omega_cs_sq = (2 * log_omega_cs).exp()
    C = arb.const_euler() - log_deriv_1.real
    lerch_difference = acb(gamma_sum) - L_at_0[1] - L_at_0[0] * arb(23).log()
    functional_equation_difference = (log_deriv_0 + log_deriv_1
        + (arb(23) / arb.pi()).log() - arb.const_euler() - arb(2).log())
    period_difference = acb(omega_cs_sq) - 2 * arb.pi() ** 2 * C.exp()
    close_zero(lerch_difference)
    close_zero(functional_equation_difference)
    close_zero(period_difference)
    result["d23"] = {
        "L_0": show(L_at_0[0]), "L_1": show(L_at_1[0]),
        "log_derivative_L_1": show(log_deriv_1), "gamma_minus_log_derivative": show(C),
        "gamma_sum": show(gamma_sum), "omega_cs_squared": show(omega_cs_sq),
        "area_times_unit_squared": show(2 * arb.pi() ** 2 * C.exp() / arb(23).sqrt()),
        "normalised_period_squared_if_lattice_is_omega_OK": show(4 * arb.pi() ** 2 * C.exp() / 23),
        "normalised_period_squared_over_gamma_product_squared": "2/23 (exact algebraic derivation)",
        "Lerch_identity_difference": show(lerch_difference),
        "functional_equation_difference": show(functional_equation_difference),
        "Gamma_product_period_identity_difference": show(period_difference),
        "identity_consistency_check": "All three difference enclosures contain zero and lie inside |z|<1e-65. These numerical consistency checks are not proofs of the identities.",
        "hypotheses": {"prime": True, "residue_mod_8": 7,
                       "proof_parameter_possible": False,
                       "reason": "18480 divides q0 and q0 divides 2(23+1)=48 would imply 18480 divides 48."}}

    # The lemniscatic model uses varpi, while the chosen Gamma product is 2*varpi.
    varpi = ball(Fraction(1, 4)).gamma() ** 2 / (2 * (2 * arb.pi()).sqrt())
    omega4 = arb.pi().sqrt() * ball(Fraction(1, 4)).gamma() / ball(Fraction(3, 4)).gamma()
    close_zero(omega4 - 2 * varpi)
    result["lemniscatic"] = {"varpi": show(varpi), "omega_cs": show(omega4),
                             "omega_cs_over_varpi": show(omega4 / varpi)}

    # One place, source rank 3, target rank 4, column multiplicities 2,1,1
    # at heights 1,2,3, so the three row lengths are 4,2,1.
    rows = [4, 2, 1]
    column_multiplicities = {1: 2, 2: 1, 3: 1}
    assert rows == [sum(column_multiplicities.get(h, 0) for h in range(i + 1, 4))
                    for i in range(3)]
    L = 8
    charges = [arb(factorial(j)).log() + j * arb(3).log() for j in rows]
    squared_charge = sum(charges, arb(0)) + ball(Fraction(sum(rows), L))
    close_zero(squared_charge - (arb(48).log() + 7 * arb(3).log() + ball(Fraction(7, 8))))
    result["schur_rows"] = {
        "source_rank": 3, "target_rank": 4,
        "column_multiplicities": column_multiplicities, "row_lengths": rows,
        "growth_parameter_L": L, "scale_ratio_M_over_Omega": 3,
        "row_charges": [show(c) for c in charges],
        "sum_row_charges": show(sum(charges, arb(0))),
        "squared_norm_exponent_after_growth_loss": show(squared_charge),
        "exact_squared_norm_exponent": "log(48) + 7 log(M/Omega) + 7/L",
        "warning": "This is the local row-charge calculation, not a constructed admissible global datum; coefficient and dimension prefactors remain."}

    # The class average is (2/3)log|N(tau_n)|-log(n!), avoiding numerical
    # cubic root finding and cancellation between conjugates.
    derivatives = derivatives_23(121)
    tau5 = tuple(map(Fraction, [63452160, 111144960, 83877120]))
    assert derivatives[5] == tau5
    assert norm(tau5) == 2 ** 24 * 3 ** 12 * 5 ** 3 * 11 * 17 * 23
    E = ball(Fraction(10, 3)) * arb(2).log() + 2 * arb(3).log()
    E += ball(Fraction(7, 6)) * arb(23).log() - 2 * arb.pi().log()
    ys = [arb(23).sqrt() / 2, arb(23).sqrt() / 4, arb(23).sqrt() / 4]
    E_unsimplified = arb(2).log() - 2 * arb.pi().log() + arb(23).log() / 2
    E_unsimplified += sum((y.log() for y in ys), arb(0)) / 3
    E_unsimplified += arb(2 ** 72 * 3 ** 36 * 23 ** 3).log() / 18
    close_zero(E - E_unsimplified)
    table = []
    printed_rows = {
        25: ["173.82", "33.79", "146.91", "-6.87"],
        49: ["377.43", "95.15", "287.94", "-5.65"],
        73: ["593.18", "167.36", "428.97", "-3.15"],
        97: ["816.91", "248.34", "570.00", "-1.43"],
        121: ["1046.62", "339.48", "711.04", "-3.90"],
    }
    for n in [25, 49, 73, 97, 121]:
        tau_n = derivatives[n]
        assert all(a.denominator == 1 for a in tau_n)
        N = norm(tau_n)
        assert N.denominator == 1 and N != 0
        size = ball(Fraction(2, 3)) * arb(abs(N.numerator)).log() - arb(factorial(n)).log()
        prime_sum, coefficients = ramp(n, 23)
        residual = size - prime_sum - n * E
        rounding = {key: check_printed_rounding(value, printed)
                    for key, value, printed in zip(["S", "ramp", "nE", "residual"],
                        [size, prime_sum, n * E, residual], printed_rows[n])}
        table.append({"n": n, "S": show(size), "ramp": show(prime_sum), "nE": show(n * E),
                      "residual": show(residual), "derivative_coefficients_1_alpha_alpha2": [str(a) for a in tau_n],
                      "norm_of_derivative": str(N), "ramp_log_prime_coefficients": coefficients,
                      "printed_rounding_checks": rounding})
    result["d23_class_average"] = {
        "E": show(E), "exact_E": "(10/3)log(2)+2log(3)+(7/6)log(23)-2log(pi)",
        "method": "Exact recurrence for wp, t=-2wp/wp', exact norm in Q[alpha]/(alpha^3-alpha-1), then Arb logarithms.",
        "table": table,
        "printed_table_entries_checked": 20,
        "all_printed_table_rounding_checks_passed": all(
            item["whole_enclosure_inside"] for row in table
            for item in row["printed_rounding_checks"].values())}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
