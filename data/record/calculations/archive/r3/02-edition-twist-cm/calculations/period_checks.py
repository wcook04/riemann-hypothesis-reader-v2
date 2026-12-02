#!/usr/bin/env python3
"""Exact and ball-arithmetic checks for the Step 7 period normalisation.

Run from the return root:
    python3 calculations/period_checks.py > calculations/period_checks.out.json

Requires python-flint (tested with 0.9.0). All rational computations below
use fractions.Fraction. Transcendental quantities use Arb at 256 bits.
The reported intervals certify these finite values. They do not certify
an asymptotic error term or constitute a Lean replay.
"""

from fractions import Fraction as Q
from math import factorial, isqrt, prod
import json

import flint
from flint import acb_series, arb, ctx, dirichlet_char

ctx.prec = 256
ctx.cap = 2


def ball(value):
    """A decimal midpoint/radius enclosure, including conversion rounding."""
    return value.str(45)


def legendre(a, p):
    x = pow(a % p, (p - 1) // 2, p)
    return -1 if x == p - 1 else x


def primes_below(n):
    return [p for p in range(2, n) if all(p % k for k in range(2, isqrt(p) + 1))]


def exact_ring(a=0, b=0, c=0):
    return (Q(a), Q(b), Q(c))


ZERO = exact_ring()
ONE = exact_ring(1)


def add(u, v):
    return tuple(x + y for x, y in zip(u, v))


def scale(r, u):
    return tuple(Q(r) * x for x in u)


def mul(u, v):
    """Multiply in Q[alpha]/(alpha^3-alpha-1), in basis 1,alpha,alpha^2."""
    c = [Q(0) for _ in range(5)]
    for i in range(3):
        for j in range(3):
            c[i + j] += u[i] * v[j]
    return (c[0] + c[3], c[1] + c[3] + c[4], c[2] + c[4])


def norm(u):
    cols = [u, mul(u, exact_ring(0, 1)), mul(u, exact_ring(0, 0, 1))]
    a = [[cols[j][i] for j in range(3)] for i in range(3)]
    return (
        a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1])
        - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0])
        + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0])
    )


def tau_derivatives(max_order):
    """Exact derivatives of t=-2 wp/wp' for A.3's algebraic curve.

    wp = z^-2 + sum_{k>=1} c_k z^(2k), g2=-4A, g3=-4B.
    c_1=-A/5, c_2=-B/7; wp''=6 wp^2+2A gives the recursion.
    Set W=z^2 wp and q=z^2. Then t=z W/(W-z W'/2).
    """
    A = exact_ring(-1321920, -2315520, -1747440)
    B = exact_ring(1387435392, 2434707072, 1837866240)
    m = (max_order - 1) // 2
    c = {1: scale(Q(-1, 5), A), 2: scale(Q(-1, 7), B)}
    for k in range(3, m):
        total = ZERO
        for i in range(1, k - 1):
            total = add(total, mul(c[i], c[k - 1 - i]))
        c[k] = scale(Q(6, (2 * k) * (2 * k - 1) - 12), total)
    W = [ZERO for _ in range(m + 1)]
    D = [ZERO for _ in range(m + 1)]
    W[0] = D[0] = ONE
    for k in range(1, m):
        W[k + 1] = c[k]
        D[k + 1] = scale(-k, c[k])
    F = [ZERO for _ in range(m + 1)]
    for k in range(m + 1):
        total = ZERO
        for i in range(1, k + 1):
            total = add(total, mul(D[i], F[k - i]))
        F[k] = add(W[k], scale(-1, total))
    out = {2 * k + 1: scale(factorial(2 * k + 1), F[k]) for k in range(m + 1)}
    assert out[1] == ONE and out[3] == ZERO
    assert out[5] == exact_ring(63452160, 111144960, 83877120)
    assert all(v.denominator == 1 for row in out.values() for v in row)
    assert norm(exact_ring(0, 1)) == 1
    return out


def ramp23(n):
    """A.3's full prime-power ramp, including the ramified prime 23."""
    total = arb(0)
    terms = []
    for p in primes_below(n):
        value = legendre(p, 23)
        power = p
        k = 1
        while power < n:
            weight = 1 - value**k
            if weight:
                coeff = Q(weight * (n - power), power)
                total += arb(coeff.numerator) / coeff.denominator * arb(p).log()
                terms.append([p, k, str(coeff)])
            power *= p
            k += 1
    return total, terms


def rounded_cell_is_certified(x, text):
    # Strict containment in the open rounding bin proves the printed two decimals.
    t = arb(text)
    return bool(x > t - arb("0.005") and x < t + arb("0.005"))


def main():
    chi = dirichlet_char(23, 22)
    assert all(chi(a) == legendre(a, 23) for a in range(23))
    L = acb_series([1, 1], prec=2).dirichlet_l(chi)
    assert L[0].imag == 0 and L[1].imag == 0
    logderiv = (L[1] / L[0]).real
    assert not L[0].contains(0)
    gamma = arb.const_euler()
    pi = arb.pi()
    gamma_sum = sum((legendre(a, 23) * (arb(a) / 23).lgamma() for a in range(1, 23)), arb(0))
    # e_K=2, h_K=3, so log omega_CS = log(pi)/2 + Gamma-sum/6.
    omega_sq_from_gamma = (pi.log() + gamma_sum / 3).exp()
    omega_sq_from_L = 2 * pi**2 * (gamma - logderiv).exp()
    identity_residual = omega_sq_from_gamma - omega_sq_from_L
    assert identity_residual.contains(0)
    L0 = -sum(a * legendre(a, 23) for a in range(1, 23)) // 23
    assert sum(legendre(a, 23) for a in range(1, 23)) == 0
    assert sum(a * legendre(a, 23) for a in range(1, 23)) == -69
    assert L0 == 3
    class_number_value = 3 * pi / arb(23).sqrt()
    assert (L[0].real - class_number_value).contains(0)

    # Reduced forms (1,1,6), (2,1,3), (2,-1,3) give y_c=sqrt(23)/(2a_c).
    ys = [arb(23).sqrt() / 2, arb(23).sqrt() / 4, arb(23).sqrt() / 4]
    lognormdisc = 72 * arb(2).log() + 36 * arb(3).log() + 3 * arb(23).log()
    E_original = arb(2).log() - 2 * pi.log() + arb(23).log() / 2
    E_original += sum((y.log() for y in ys), arb(0)) / 3 + lognormdisc / 18
    E = arb(10) / 3 * arb(2).log() + 2 * arb(3).log() + arb(7) / 6 * arb(23).log() - 2 * pi.log()
    assert (E - E_original).contains(0)

    taus = tau_derivatives(121)
    expected = {
        25: ("173.82", "33.79", "146.91", "-6.87"),
        49: ("377.43", "95.15", "287.94", "-5.65"),
        73: ("593.18", "167.36", "428.97", "-3.15"),
        97: ("816.91", "248.34", "570.00", "-1.43"),
        121: ("1046.62", "339.48", "711.04", "-3.90"),
    }
    table = []
    for n, cells in expected.items():
        N = norm(taus[n])
        assert N.denominator == 1 and N != 0
        # Product of conjugates equals the exact norm, so no numerical root finding.
        S = arb(2) / 3 * arb(abs(N.numerator)).log() - arb(factorial(n)).log()
        r, terms = ramp23(n)
        residual = S - r - n * E
        vals = [S, r, n * E, residual]
        checked_cells = [rounded_cell_is_certified(x, c) for x, c in zip(vals, cells)]
        table.append({
            "n": n,
            "tau_coefficients_basis_1_alpha_alpha_squared": [str(v.numerator) for v in taus[n]],
            "norm_tau": str(N.numerator),
            "S": ball(S),
            "ramp": ball(r),
            "nE": ball(n * E),
            "S_minus_ramp_minus_nE": ball(residual),
            "paper_two_decimal_cells": list(cells),
            "paper_rounding_certified": checked_cells,
            "prime_power_ramp_terms_p_k_logp_coefficient": terms,
        })

    # A row-by-row instance of schurGrowthExponent: columns of heights 1,2,3.
    columns = [1, 2, 3]
    rows = [sum(h > i for h in columns) for i in range(3)]
    assert rows == [3, 2, 1]
    row_factorial = prod(factorial(n) for n in rows)
    assert row_factorial == 12 and sum(rows) == 6
    Lgrowth = 6
    tscale = 2
    w = (arb(row_factorial).log() + sum(rows) * arb(tscale).log() + arb(sum(rows)) / Lgrowth) / 2
    squared_row_part = (2 * w).exp()
    assert (squared_row_part - 768 * arb(1).exp()).contains(0)

    # The full chi_4 ramp includes powers of the ramified prime 2.
    n2 = 2001
    H2 = n2.bit_length() - 1
    dyadic_coeff_direct = sum((Q(n2, 2**h) - 1 for h in range(1, H2 + 1)), Q(0))
    dyadic_coeff_closed = n2 * (1 - Q(1, 2**H2)) - H2
    assert dyadic_coeff_direct == dyadic_coeff_closed
    dyadic_ramp = arb(dyadic_coeff_closed.numerator) / dyadic_coeff_closed.denominator * arb(2).log()
    linear_shift = n2 * arb(2).log()

    out = {
        "calculation": "Step 7 period normalisation and finite A.3 interval checks",
        "command": "python3 calculations/period_checks.py > calculations/period_checks.out.json",
        "python_flint_version": flint.__version__,
        "arb_precision_bits": ctx.prec,
        "status": "FINITE NUMERICAL ENCLOSURES; EXACT ALGEBRAIC NORMS; NO LEAN REPLAY",
        "chi23_conrey_label": 22,
        "chi23_checked_against_Euler_criterion_at_every_residue": True,
        "sum_a_chi23_a": -69,
        "L0_chi23_exact": L0,
        "L1_chi23": ball(L[0].real),
        "Lprime_over_L_at_1": ball(logderiv),
        "c1": ball(logderiv - gamma - 1),
        "omega_CS_squared_from_gamma_product": ball(omega_sq_from_gamma),
        "omega_CS_squared_from_direct_L_series": ball(omega_sq_from_L),
        "difference_of_two_period_enclosures": ball(identity_residual),
        "period_formula_cross_check": "Both independently evaluated enclosures overlap; equality is the analytic derivation in the edition.",
        "A3_E_simplified_formula": "(10/3)log(2)+2log(3)+(7/6)log(23)-2log(pi)",
        "A3_E": ball(E),
        "A3_table": table,
        "all_20_printed_cells_round_correctly": all(all(row["paper_rounding_certified"]) for row in table),
        "schur_example": {
            "column_heights": columns,
            "row_lengths": rows,
            "squared_row_factor_symbolic": "12*(M/Omega)^6*exp(6/L)",
            "example_L": Lgrowth,
            "example_M_over_Omega": tscale,
            "squared_row_factor": ball(squared_row_part),
            "scope": "The row-dependent part of the bound; the coefficient, dimension and parameter factors in jetSizeBound remain separate.",
        },
        "ramified_2_correction": {
            "formula": "r_2(n) = [n*(1-2^(-H))-H]*log(2), H=floor(log_2(n))",
            "asymptotic_deduced_algebraically": "r_2(n)=n*log(2)+O(log(n)) because 1<=n/2^H<2",
            "full_ramp_linear_constant": "2*log(2/pi)",
            "inert_only_ramp_linear_constant": "log(8/pi^2)",
            "n": n2,
            "H": H2,
            "exact_log2_coefficient": str(dyadic_coeff_closed),
            "r_2_n": ball(dyadic_ramp),
            "n_log_2": ball(linear_shift),
            "r_2_n_minus_n_log_2": ball(dyadic_ramp - linear_shift),
            "direct_geometric_sum_equals_closed_form": True,
        },
    }
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
