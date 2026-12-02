#!/usr/bin/env python3
"""Focused A.1 replay for Rubinstein v1.5.7.

Command from the return root:
    python3 calculations/a1_replay.py > calculations/a1_replay.output.json

Requires mpmath (tested with 1.3.0). Derivatives, valuations, factorials and
ramp coefficients are exact integers/Fractions. Logarithms, Gamma values,
Dirichlet beta values and comparisons are numerical, evaluated independently
at 60 and 90 working decimal digits. This is not interval certification.
It does not factor the cofactor, replay A.3/A.4 or scan through 10^8.
"""
from decimal import Decimal, ROUND_HALF_EVEN
from fractions import Fraction
from math import factorial
import hashlib
import json
import sys

import mpmath as mp

sys.set_int_max_str_digits(100000)
ORDERS = (101, 201, 501, 1001, 2001)
EXPECTED_TABLE = {
    101: ('245.18', '333.26', '-91.22', '3.14'),
    201: ('621.88', '798.85', '-181.54', '4.57'),
    501: ('2000.46', '2446.69', '-452.49', '6.26'),
    1001: ('4684.57', '5584.78', '-904.07', '3.86'),
    2001: ('10744.89', '12547.71', '-1807.23', '4.41'),
}


def primes_below(n):
    sieve = bytearray(b'\x01') * n
    sieve[:2] = b'\x00\x00'
    for p in range(2, int(n ** 0.5) + 1):
        if sieve[p]:
            sieve[p * p:n:p] = b'\x00' * len(range(p * p, n, p))
    return [p for p in range(2, n) if sieve[p]]


def requested_derivatives(orders):
    # D^2 x^r = r(r-1)x^(r-2) - r(r+1)x^(r+2), with x=sl(z).
    polynomial = {1: 1}
    result = {}
    last = max(orders)
    for step in range((last - 1) // 2 + 1):
        n = 2 * step + 1
        if n in orders:
            result[n] = polynomial.get(1, 0)
        if n == last:
            break
        nxt = {}
        for degree, coefficient in polynomial.items():
            if degree > 1:
                nxt[degree - 2] = nxt.get(degree - 2, 0) + coefficient * degree * (degree - 1)
            nxt[degree + 2] = nxt.get(degree + 2, 0) - coefficient * degree * (degree + 1)
        polynomial = {degree: coefficient for degree, coefficient in nxt.items() if coefficient}
    return result


def valuation(a, p):
    assert a
    a = abs(a)
    exponent = 0
    while a % p == 0:
        a //= p
        exponent += 1
    return exponent


def ramp_coefficients(n, primes):
    """Return exact coefficients c_p in ramp(n)=sum c_p log p."""
    result = {}
    for p in primes:
        if p >= n:
            break
        if p == 2:
            power = p
            step = p
            weight = 1
        elif p % 4 == 3:
            power = p
            step = p * p
            weight = 2
        else:
            continue
        coefficient = Fraction()
        while power < n:
            coefficient += weight * Fraction(n - power, power)
            power *= step
        result[p] = coefficient
    return result


derivatives = requested_derivatives(ORDERS)
primes = primes_below(max(ORDERS))
ramps = {n: ramp_coefficients(n, primes) for n in ORDERS}
factorials = {n: factorial(n) for n in ORDERS}
assert valuation(derivatives[101], 3) == 37
assert ramps[101][3] == Fraction(1912, 27)

n = 2001
forced_root = 2 ** ((n - 1) // 2)
inert = [p for p in primes if p % 4 == 3]
assert len(inert) == 155
assert valuation(derivatives[n], 2) == 1000
for p in inert:
    exponent = n * p // (p * p - 1)
    assert valuation(derivatives[n], p) == exponent
    forced_root *= p ** exponent
cofactor, remainder = divmod(abs(derivatives[n]), forced_root)
assert remainder == 0
forced_squared = forced_root ** 2
assert derivatives[n] ** 2 == forced_squared * cofactor ** 2


def number_string(value, digits):
    return mp.nstr(value, digits)


def rounded_to_hundredth(value):
    return str(Decimal(mp.nstr(value, 25)).quantize(Decimal('0.01'), rounding=ROUND_HALF_EVEN))


def evaluate(dps):
    with mp.workdps(dps):
        gamma_quarter = mp.gamma(mp.mpf(1) / 4)
        radius = gamma_quarter ** 2 / (4 * mp.sqrt(mp.pi))
        logarithmic_derivative = mp.euler + 2 * mp.log(2) + 3 * mp.log(mp.pi) - 4 * mp.log(gamma_quarter)
        direct_logarithmic_derivative = mp.dirichlet(1, [0, 1, 0, -1], 1) / mp.dirichlet(1, [0, 1, 0, -1])
        assert abs(logarithmic_derivative - direct_logarithmic_derivative) < mp.mpf(10) ** (-(dps - 12))
        c1 = logarithmic_derivative - mp.euler - 1
        K = mp.log(2 * mp.pi) / 2 + mp.log(16 / radius ** 2)
        rows = []
        numerical = {}
        for order in ORDERS:
            log_factorial = mp.log(factorials[order])
            size = 2 * mp.log(abs(derivatives[order])) - log_factorial
            ramp = mp.fsum(mp.mpf(coefficient.numerator) / coefficient.denominator * mp.log(p)
                            for p, coefficient in ramps[order].items())
            geometric = 2 * order * mp.log(2 / mp.pi)
            residual = size - ramp - geometric
            prime_error = ramp - order * mp.log(order) - order * c1
            model_residual = mp.log(order) / 2 + K - prime_error + mp.mpf(1) / (12 * order)
            rounded = tuple(rounded_to_hundredth(x) for x in (size, ramp, geometric, residual))
            assert rounded == EXPECTED_TABLE[order], (order, rounded)
            ratio = mp.mpf(derivatives[order]) / factorials[order] / (
                4 * ((-1) ** ((order - 1) // 4)) * radius ** (-order - 1))
            if order in (101, 1001, 2001):
                assert abs(ratio - 1) < mp.mpf('1e-15')
            values = {
                'size': size, 'ramp': ramp, 'geometric_term': geometric,
                'residual': residual, 'prime_sum_error_E': prime_error,
                'four_pole_ratio': ratio,
                'four_pole_ratio_minus_one_numerical': ratio - 1,
                'residual_minus_half_log_plus_K_minus_E_plus_1_over_12n': residual - model_residual,
            }
            numerical[order] = values
            rows.append({'n': order, 'rounded_source_table': list(rounded),
                         **{key: number_string(value, dps - 5) for key, value in values.items()}})

        G = mp.log(forced_squared) - numerical[2001]['ramp']
        log_C_squared = 2 * mp.log(cofactor)
        cofactor_piece = log_C_squared - mp.log(factorials[2001])
        threshold = mp.log(factorials[2001]) + numerical[2001]['geometric_term'] - G
        reconstructed_residual = G + cofactor_piece - numerical[2001]['geometric_term']
        tolerance = mp.mpf(10) ** (-(dps - 12))
        assert abs(reconstructed_residual - numerical[2001]['residual']) < tolerance
        assert abs(log_C_squared - threshold - numerical[2001]['residual']) < tolerance
        assert rounded_to_hundredth(threshold) == '10191.72'
        assert rounded_to_hundredth(log_C_squared) == '10196.13'
        assert abs(numerical[101]['residual_minus_half_log_plus_K_minus_E_plus_1_over_12n']) < mp.mpf('3e-9')
        assert abs(numerical[2001]['residual_minus_half_log_plus_K_minus_E_plus_1_over_12n']) < mp.mpf('1e-12')
        extras = {
            'pole_radius_R': radius,
            'beta_logarithmic_derivative_formula': logarithmic_derivative,
            'beta_logarithmic_derivative_direct': direct_logarithmic_derivative,
            'beta_logarithmic_derivative_difference': logarithmic_derivative - direct_logarithmic_derivative,
            'K': K, 'cofactor_gap_G_2001': G,
            'cofactor_piece_log_C_squared_minus_log_factorial': cofactor_piece,
            'log_C_squared': log_C_squared, 'threshold_log_C_squared_for_nonnegative_residual': threshold,
            'integrality_only_residual_lower_bound': -threshold,
        }
        return {'working_decimal_digits': dps, 'rows': rows,
                'constants_and_cofactor': {key: number_string(value, dps - 5) for key, value in extras.items()}}


runs = [evaluate(dps) for dps in (60, 90)]
with mp.workdps(110):
    max_difference = mp.mpf(0)
    keys = ['size', 'ramp', 'geometric_term', 'residual', 'prime_sum_error_E', 'four_pole_ratio']
    for first, second in zip(runs[0]['rows'], runs[1]['rows']):
        for key in keys:
            difference = abs(mp.mpf(first[key]) - mp.mpf(second[key]))
            max_difference = max(max_difference, difference)
            assert difference < mp.mpf('1e-49'), (first['n'], key, difference)
    precision_agreement = number_string(max_difference, 12)

receipt = {
    'scope': 'Exact derivative/rational-ramp arithmetic with numerical 60/90-digit evaluations. No interval certification, complete cofactor factorisation, A.3/A.4 replay or scan through 10^8.',
    'mpmath_version': mp.__version__,
    'exact_checks': {
        'orders': list(ORDERS),
        'v3_A101': valuation(derivatives[101], 3),
        'coefficient_of_log3_in_ramp101': [ramps[101][3].numerator, ramps[101][3].denominator],
        'inert_primes_extracted_at_2001': len(inert),
        'all_155_extracted_valuations_equal_forced': True,
        'v2_A2001': 1000,
        'squared_forced_part_identity': True,
        'cofactor_digits': len(str(cofactor)),
        'derivative_sha256_decimal': {str(order): hashlib.sha256(str(derivatives[order]).encode()).hexdigest() for order in ORDERS},
    },
    'numerical_checks': {
        'all_five_source_table_roundings_match_at_both_precisions': True,
        'four_pole_ratios_n101_n1001_n2001_within_1e_minus_15_at_both_precisions': True,
        'cofactor_threshold_rounds_to_10191_72_at_both_precisions': True,
        'residual_model_error_below_3e_minus_9_at101_and_1e_minus_12_at2001': True,
        'largest_absolute_difference_between_60_and_90_digit_runs_for_main_outputs': precision_agreement,
    },
    'runs': runs,
}
print(json.dumps(receipt, indent=2))
