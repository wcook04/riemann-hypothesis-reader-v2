#!/usr/bin/env python3
"""Exact arithmetic accompanying the Step 8 determinant supplements.

Run from the return directory:
    python3 calculations/check_costs.py > calculations/check_costs-output.json

The universal inequalities and their hypotheses are proved in
notes/sharper-bound.md and notes/determinant-method.md. This script checks
the rational comparisons, the Schur-complement and two-prime examples,
the terminal-rank identities, and representative integer boundary cases
for the floor estimate. It uses only the Python
standard library. Floating-point values are labelled as illustrations.
"""

from fractions import Fraction
import json
import math


def require(condition, description):
    """Keep the arithmetic checks active even if Python is run with -O."""
    if not condition:
        raise ArithmeticError(description)


def exact(value):
    value = Fraction(value)
    return {
        "numerator": value.numerator,
        "denominator": value.denominator,
        "fraction": str(value),
    }


def prime_valuation(value, prime):
    """Valuation of a nonzero rational at one of the specified primes."""
    value = Fraction(value)
    require(value != 0, "The valuation input must be nonzero.")
    numerator, denominator = abs(value.numerator), value.denominator
    valuation = 0
    while numerator % prime == 0:
        numerator //= prime
        valuation += 1
    while denominator % prime == 0:
        denominator //= prime
        valuation -= 1
    return valuation


def floor_log_three(integer):
    """Return floor(log_3(integer)) using integer comparisons only."""
    require(integer >= 1, "The floor estimate requires s >= 1.")
    exponent, power = 0, 1
    while 3 * power <= integer:
        exponent += 1
        power *= 3
    require(power <= integer < 3 * power, "The integer floor bracket failed.")
    return exponent


def threshold_checks():
    logarithmic_cutoff = 40
    exponential_lower = (
        1 + logarithmic_cutoff + Fraction(logarithmic_cutoff**2, 2)
    )
    rho_at_64 = 1 - Fraction(4, 64**2)
    rho_used = Fraction(999, 1000)
    logarithm_argument_upper = 2 + Fraction(1, 64**2)
    exponential_one_lower = Fraction(5, 2)
    logarithmic_term_upper = Fraction(20, logarithmic_cutoff)
    auxiliary_term_upper = Fraction(2, logarithmic_cutoff**4)
    auxiliary_term_used = Fraction(1, 1000)
    coefficient = 1 + (
        41 + logarithmic_term_upper + auxiliary_term_used
    ) / rho_used
    gap = 43 - coefficient

    require(exponential_lower > 64, "The elementary bound e^40 > 64 failed.")
    require(rho_at_64 >= rho_used, "The lower bound for rho failed.")
    require(
        logarithm_argument_upper < exponential_one_lower,
        "The bound 2 + 64^(-2) < 5/2 failed.",
    )
    require(logarithmic_term_upper == Fraction(1, 2), "20/40 must equal 1/2.")
    require(
        auxiliary_term_upper < auxiliary_term_used,
        "The auxiliary-term comparison failed.",
    )
    require(coefficient == Fraction(42500, 999), "The coefficient is incorrect.")
    require(gap == Fraction(457, 999), "The gap to 43 is incorrect.")
    require(gap > 0, "The sufficient coefficient must be below 43.")

    return {
        "status": "passed",
        "log_b_cutoff_for_coefficient": logarithmic_cutoff,
        "exponential_series_lower_bound_for_e_to_40": exact(exponential_lower),
        "rho_at_b_equal_to_64": exact(rho_at_64),
        "rho_lower_bound_used": exact(rho_used),
        "upper_bound_for_logarithm_argument": exact(logarithm_argument_upper),
        "strict_lower_bound_for_e": exact(exponential_one_lower),
        "logarithmic_term_upper_bound": exact(logarithmic_term_upper),
        "auxiliary_term_upper_bound_at_log_b_40": exact(auxiliary_term_upper),
        "auxiliary_term_allowance_used": exact(auxiliary_term_used),
        "sufficient_upper_coefficient": exact(coefficient),
        "gap_to_43": exact(gap),
        "limiting_coefficient": 42,
        "log_b_cutoff_for_final_absorption": 43,
    }


def rational_example_checks():
    fixed_determinant = Fraction(36, 25)
    gram_determinants = [fixed_determinant, Fraction(9, 25), Fraction(4, 25)]
    operator_determinants = [Fraction(1), Fraction(1, 4), Fraction(1, 9)]
    ratios = [1 / value for value in operator_determinants]
    for gram, ratio in zip(gram_determinants, ratios):
        require(gram * ratio == fixed_determinant, "A twist changed the fixed number.")

    local_factors = {}
    product_formula = fixed_determinant
    for prime in (2, 3, 5):
        valuation = prime_valuation(fixed_determinant, prime)
        absolute_value = Fraction(prime) ** (-valuation)
        local_factors[str(prime)] = {
            "valuation": valuation,
            "absolute_value": exact(absolute_value),
        }
        product_formula *= absolute_value
    require(product_formula == 1, "The rational product formula failed.")

    selected_squared_length = Fraction(9, 25)
    index_factor = Fraction(25)
    auxiliary_squared_length = Fraction(4)
    denominator_factor = Fraction(1)
    signed_comparison_factor = Fraction(1, 36)
    cost_product = (
        selected_squared_length
        * index_factor
        * auxiliary_squared_length
        * denominator_factor
        * signed_comparison_factor
    )
    require(cost_product == 1, "The zero logarithmic cost identity failed.")

    ratio_multiplier = Fraction(1, 36)
    corrected_ratios = {}
    for prime, ratio in ((2, Fraction(4)), (3, Fraction(9)), (5, Fraction(1))):
        corrected = ratio_multiplier * ratio
        require(
            prime_valuation(corrected, prime) >= 0,
            "A corrected comparison ratio is not integral at its designated prime.",
        )
        corrected_ratios[str(prime)] = exact(corrected)

    combined_multiplier = index_factor * ratio_multiplier
    require(combined_multiplier * fixed_determinant == 1, "The multiplier identity failed.")
    return {
        "status": "passed",
        "gram_determinants": [exact(value) for value in gram_determinants],
        "operator_determinants": [exact(value) for value in operator_determinants],
        "comparison_ratios": [exact(value) for value in ratios],
        "finite_factors_for_fixed_determinant": local_factors,
        "archimedean_times_finite_factors": exact(product_formula),
        "product_of_the_five_cost_factors": exact(cost_product),
        "ratio_common_multiplier": exact(ratio_multiplier),
        "corrected_ratios_at_designated_primes": corrected_ratios,
        "combined_multiplier": exact(combined_multiplier),
        "combined_multiplier_times_fixed_determinant": exact(
            combined_multiplier * fixed_determinant
        ),
    }


def schur_complement_checks():
    """Exact arithmetic in Q(sqrt(2)) for the displayed completion example."""
    def pair(a, b=0):
        return Fraction(a), Fraction(b)

    def add(left, right):
        return left[0] + right[0], left[1] + right[1]

    def negate(value):
        return -value[0], -value[1]

    def multiply(left, right):
        return (
            left[0] * right[0] + 2 * left[1] * right[1],
            left[0] * right[1] + left[1] * right[0],
        )

    def norm(value):
        return value[0] ** 2 - 2 * value[1] ** 2

    def inverse(value):
        denominator = norm(value)
        require(denominator != 0, "A quadratic-field denominator vanished.")
        return value[0] / denominator, -value[1] / denominator

    def encoded(value):
        return {"rational_part": exact(value[0]), "sqrt_two_coefficient": exact(value[1])}

    selected = pair(1, 1)
    cross_term_squared = pair(-1, 1)  # beta^2 = sqrt(2) - 1.
    auxiliary = pair(1)
    completed = add(multiply(selected, auxiliary), negate(cross_term_squared))
    schur = add(auxiliary, negate(multiply(cross_term_squared, inverse(selected))))
    expected_schur = multiply(pair(2), inverse(selected))
    require(completed == pair(2), "The completed Gram determinant must be 2.")
    require(schur == expected_schur == pair(-2, 2), "The Schur complement is incorrect.")
    require(multiply(selected, schur) == completed, "The Schur determinant identity failed.")
    require(norm(selected) == -1, "The selected determinant's field norm is incorrect.")
    require(norm(completed) == 4, "The completed determinant's field norm is incorrect.")
    return {
        "status": "passed",
        "arithmetic": "Exact pairs a + b*sqrt(2), with rational a and b.",
        "selected_gram_determinant": encoded(selected),
        "cross_term_squared": encoded(cross_term_squared),
        "auxiliary_squared_length": encoded(auxiliary),
        "schur_complement": encoded(schur),
        "completed_gram_determinant": encoded(completed),
        "selected_field_norm": exact(norm(selected)),
        "completed_field_norm": exact(norm(completed)),
        "identity": "(1+sqrt(2)) * (2/(1+sqrt(2))) = 2",
    }


def terminal_rank_checks():
    """Compare polynomial coefficients and exact rank-bound examples."""
    def add(*polynomials):
        result = {}
        for polynomial in polynomials:
            for monomial, coefficient in polynomial.items():
                result[monomial] = result.get(monomial, Fraction(0)) + coefficient
        return {monomial: coefficient for monomial, coefficient in result.items() if coefficient}

    def scale(polynomial, scalar):
        return {monomial: coefficient * scalar for monomial, coefficient in polynomial.items()}

    def multiply(left, right):
        terms = []
        for first, first_coefficient in left.items():
            for second, second_coefficient in right.items():
                terms.append({tuple(sorted(first + second)): first_coefficient * second_coefficient})
        return add(*terms)

    def encoded(polynomial):
        return {"*".join(monomial) or "1": exact(coefficient)
                for monomial, coefficient in sorted(polynomial.items())}

    one = {(): Fraction(1)}
    r = {("r",): Fraction(1)}
    m = {("m",): Fraction(1)}
    t = {("t",): Fraction(1)}
    k = add(r, one, scale(m, -1))
    lower_route = add(r, multiply(m, t))
    upper_route = add(k, multiply(m, add(t, one)), scale(one, -1))
    require(lower_route == upper_route, "The two terminal ranks disagree as polynomials.")
    with_t_equal_five_r = add(r, multiply(m, scale(r, 5)))
    factored_rank = multiply(r, add(one, scale(m, 5)))
    require(with_t_equal_five_r == factored_rank, "The identity R=r*(1+5*m) failed.")

    examples = []
    for square_root_x in (2, 3):
        x = Fraction(square_root_x**2)
        for rank_multiplier in (1, 3):
            rank = rank_multiplier * x**5
            for chain_multiplier in (1, 2):
                chain = Fraction(chain_multiplier * square_root_x)
                source_rank = rank + 1 - chain
                rank_step = 5 * rank
                terminal = rank + chain * rank_step
                lower_bound = 5 * Fraction(square_root_x) ** 11
                upper_bound = 30 * Fraction(square_root_x) ** 11 + 3 * x**5
                require(
                    terminal == source_rank + chain * (rank_step + 1) - 1,
                    "An exact terminal-rank example failed.",
                )
                require(lower_bound <= terminal <= upper_bound, "A terminal-rank bound failed.")
                examples.append({
                    "x": exact(x), "r": exact(rank), "m": exact(chain),
                    "k": exact(source_rank), "t": exact(rank_step), "R": exact(terminal),
                    "lower_bound": exact(lower_bound), "upper_bound": exact(upper_bound),
                    "passed": True,
                })
    return {
        "status": "passed",
        "substitution": "k = r + 1 - m",
        "identity": "r + m*t = k + m*(t+1) - 1",
        "lower_route_coefficients": encoded(lower_route),
        "upper_route_coefficients_after_substitution": encoded(upper_route),
        "coefficients_with_t_equal_five_r": encoded(with_t_equal_five_r),
        "factored_identity": "r + m*(5*r) = r*(1+5*m)",
        "rank_bound_examples_scope": "Representative exact cases; the general inequalities are proved in notes/sharper-bound.md.",
        "rank_bound_examples": examples,
    }


def floor_boundary_checks():
    cases = {22, 44, 66, 128}
    for exponent in (0, 1, 2, 3, 5, 10):
        cases.add(3**exponent)
        cases.add(3 ** (exponent + 1) - 1)
    rows = []
    for integer in sorted(cases):
        exponent = floor_log_three(integer)
        factor = 3 ** (exponent + 5)
        require(81 * integer < factor <= 243 * integer, "The floor-factor bounds failed.")
        rows.append({
            "s": integer,
            "floor_log_three_s": exponent,
            "factor": factor,
            "strict_lower_bound": 81 * integer,
            "upper_bound": 243 * integer,
            "passed": True,
        })
    return {
        "status": "passed",
        "scope": "Representative exact boundary checks; the uniform proof is in notes/sharper-bound.md.",
        "case_count": len(rows),
        "cases": rows,
    }


def illustrative_coefficients():
    rows = []
    for logarithm_b in (14, 40, 43, 127, 128, 1000):
        # exp(-2L) avoids overflow when b itself would be enormous.
        inverse_b_squared = math.exp(-2 * logarithm_b)
        coefficient = 1 + (
            41
            + 20 * math.log(2 + inverse_b_squared) / logarithm_b
            + 2 / logarithm_b**4
        ) / (1 - 4 * inverse_b_squared)
        require(math.isfinite(coefficient), "An illustrative coefficient is not finite.")
        rows.append({
            "log_b": logarithm_b,
            "coefficient_with_f_times_x_equal_to_one": coefficient,
        })
    return {
        "arithmetic": "floating point; illustrative only",
        "note": "At L=1000, exp(-2L) underflows to zero; the exact proof does not use these rows.",
        "values": rows,
    }


def main():
    report = {
        "schema_version": 1,
        "purpose": "Check the exact numerical costs accompanying the Step 8 determinant proof.",
        "arithmetic": "Python standard-library Fraction and integer arithmetic for all decisive checks.",
        "assumptions": [
            "All preceding admissibility and comparison estimates of Step 8 hold.",
            "D > 0, h >= 0, 1 - 4/b^2 <= n/D <= 1.",
            "a = x*b, L = log b, E = f*a*L^4, f >= 1, x >= 1.",
            "The unabsorbed bound is D*(h-E-2*b) <= c+2*delta.",
            "c = n*(h-m*rem+E).",
            "delta <= 10*D*log(1+2*b^2)*f*a*L^3.",
            "L >= 40 for the sufficient coefficient below 43.",
            "L >= 43 for the final absorption into f*a*L^5.",
        ],
        "threshold_checks": threshold_checks(),
        "schur_complement_example": schur_complement_checks(),
        "terminal_rank_identities": terminal_rank_checks(),
        "rational_two_prime_example": rational_example_checks(),
        "field_degree_floor_checks": floor_boundary_checks(),
        "illustrative_coefficients": illustrative_coefficients(),
        "consequence": "m*rem <= 43*E; with log b >= 43, m*rem <= f*a*(log b)^5.",
        "status": "All exact checks passed.",
    }
    print(json.dumps(report, indent=2, sort_keys=False, allow_nan=False))


if __name__ == "__main__":
    main()
