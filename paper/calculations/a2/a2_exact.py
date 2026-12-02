#!/usr/bin/env python3
"""Certify Appendix A.2 by integer arithmetic and dyadic log intervals.

Run from the root of the return:
  python3 calculations/a2/a2_exact.py --output calculations/a2/a2_certificate.json

Python 3.11+; standard library only. All assertions are required. The source
constructs the derivatives twice, computes exact determinants and local bounds,
and encloses every printed logarithm. It makes no probable-prime assumption.
"""

from argparse import ArgumentParser
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import permutations
from math import factorial, isqrt, prod
from pathlib import Path
import json
import platform
import sys

if not __debug__:
    raise RuntimeError("Run without -O: the certificate checks must be enabled.")
sys.set_int_max_str_digits(0)

BITS = 160
SCALE = 1 << BITS
TERMS = 80


def ceildiv(a, b):
    return -(-a // b)


def add(x, y):
    return x[0] + y[0], x[1] + y[1]


def sub(x, y):
    return x[0] - y[1], x[1] - y[0]


def imul(x, n):
    return (n * x[0], n * x[1]) if n >= 0 else (n * x[1], n * x[0])


def positive_mul(x, y):
    assert x[0] >= 0 and y[0] >= 0
    return x[0] * y[0] // SCALE, ceildiv(x[1] * y[1], SCALE)


def unit_log(num, den):
    """Return integer endpoints for SCALE*log(num/den), 1 <= num/den <= 2.

    t=(num-den)/(num+den) lies in [0,1/3]. The interval sums the first
    TERMS terms of 2*atanh(t); the positive omitted tail is at most
    3/(4*(2*TERMS+1)*9**TERMS) < 1/SCALE.
    """
    assert den <= num <= 2 * den
    t_num, t_den = num - den, num + den
    t = (SCALE * t_num // t_den, ceildiv(SCALE * t_num, t_den))
    t2 = positive_mul(t, t)
    power, total = t, (0, 0)
    for k in range(TERMS):
        divisor = 2 * k + 1
        total = add(total, (2 * power[0] // divisor,
                            ceildiv(2 * power[1], divisor)))
        power = positive_mul(power, t2)
    assert 3 * SCALE < 4 * (2 * TERMS + 1) * 9 ** TERMS
    return total[0], total[1] + 1


@lru_cache(maxsize=None)
def ilog(n):
    assert isinstance(n, int) and n > 0
    if n == 1:
        return 0, 0
    if n == 2:
        return unit_log(2, 1)
    exponent = n.bit_length() - 1
    # The large numerator enters only these exact divisions. Subsequent
    # interval operations have O(BITS)-bit endpoints.
    return add(unit_log(n, 1 << exponent), imul(ilog(2), exponent))


def qlog(x):
    x = Fraction(x)
    assert x > 0
    return sub(ilog(x.numerator), ilog(x.denominator))


def isum(items):
    answer = (0, 0)
    for item in items:
        answer = add(answer, item)
    return answer


def decimal_at_scaled_integer(n, places):
    sign = "-" if n < 0 else ""
    text = str(abs(n)).rjust(places + 1, "0")
    return sign + text[:-places] + "." + text[-places:]


def enclosing_decimals(interval, places=18):
    factor = 10 ** places
    lo = interval[0] * factor // SCALE
    hi = ceildiv(interval[1] * factor, SCALE)
    return [decimal_at_scaled_integer(lo, places),
            decimal_at_scaled_integer(hi, places)]


def rounding_proved(interval, printed):
    q = Fraction(printed)
    places = len(printed.split(".")[1])
    radius = Fraction(1, 2 * 10 ** places)
    return q - radius < Fraction(interval[0], SCALE) <= Fraction(interval[1], SCALE) < q + radius


def alpha(j):
    return 4 * j * j * (4 * j * j - 1)


def gamma(j):
    return j * j * (4 * j * j - 1)


def ode_moments(limit):
    """mu_k=(-1)^k A_(4k+1), from sl''=-2 sl^3 by Leibniz' rule."""
    facts = [factorial(n) for n in range(4 * limit + 2)]
    result = [1]
    for k in range(1, limit + 1):
        total = 0
        for i in range((k - 1) // 3 + 1):
            for j in range(i, (k - 1 - i) // 2 + 1):
                t = k - 1 - i - j
                multiplicity = 1 if i == j == t else (3 if i == j or j == t else 6)
                denominator = facts[4 * i + 1] * facts[4 * j + 1] * facts[4 * t + 1]
                coefficient, remainder = divmod(facts[4 * k - 1], denominator)
                assert remainder == 0
                total += multiplicity * coefficient * result[i] * result[j] * result[t]
        result.append(2 * total)
    return result


def path_moments(limit):
    """Dyck paths: up-step weight 1, descent from height h weight alpha(h)."""
    states, result = {0: 1}, [1]
    for step in range(1, 2 * limit + 1):
        following = {}
        for height, value in states.items():
            following[height + 1] = following.get(height + 1, 0) + value
            if height:
                following[height - 1] = following.get(height - 1, 0) + alpha(height) * value
        states = following
        if step % 2 == 0:
            result.append(states[0])
    return result


def bareiss(matrix):
    """Fraction-free elimination; every division is checked exactly."""
    a = [row[:] for row in matrix]
    size, previous, sign = len(a), 1, 1
    if not size:
        return 1
    for k in range(size - 1):
        pivot_row = next((i for i in range(k, size) if a[i][k]), None)
        if pivot_row is None:
            return 0
        if pivot_row != k:
            a[k], a[pivot_row] = a[pivot_row], a[k]
            sign = -sign
        pivot = a[k][k]
        for i in range(k + 1, size):
            for j in range(k + 1, size):
                value = a[i][j] * pivot - a[i][k] * a[k][j]
                a[i][j], remainder = divmod(value, previous)
                assert remainder == 0
            a[i][k] = 0
        previous = pivot
    return sign * a[-1][-1]


def rational_determinant(matrix):
    """Independent ordinary Gaussian elimination over the rational numbers."""
    a = [[Fraction(x) for x in row] for row in matrix]
    size, result = len(a), Fraction(1)
    for k in range(size):
        pivot_row = next((i for i in range(k, size) if a[i][k]), None)
        if pivot_row is None:
            return Fraction(0)
        if pivot_row != k:
            a[k], a[pivot_row] = a[pivot_row], a[k]
            result = -result
        pivot = a[k][k]
        result *= pivot
        for i in range(k + 1, size):
            multiplier = a[i][k] / pivot
            for j in range(k + 1, size):
                a[i][j] -= multiplier * a[k][j]
            a[i][k] = 0
    return result


def hankel(moments, size, shift):
    return bareiss([[moments[shift + i + j] for j in range(size)] for i in range(size)])


def zero_product(size, weights=alpha):
    return prod((weights(2 * j - 1) * weights(2 * j)) ** (size - j)
                for j in range(1, size))


def one_product(size):
    return prod(alpha(j) ** (size - j // 2) for j in range(1, 2 * size))


def contracted_power_block(size, power):
    """Top-left block of T**power for gamma-normalised integral Jacobi T."""
    width = size + power
    diagonal = [gamma(2 * j) + gamma(2 * j + 1) for j in range(width)]
    upper = [gamma(2 * j + 1) * gamma(2 * j + 2) for j in range(width - 1)]
    columns = []
    for column in range(size):
        vector = [int(i == column) for i in range(width)]
        for _ in range(power):
            vector = [diagonal[i] * vector[i]
                      + (vector[i - 1] if i else 0)
                      + (upper[i] * vector[i + 1] if i + 1 < width else 0)
                      for i in range(width)]
        columns.append(vector[:size])
    return [[columns[j][i] for j in range(size)] for i in range(size)]


def prime_list(limit):
    sieve = bytearray(b"\1") * (limit + 1)
    sieve[0:2] = b"\0\0"
    for p in range(2, isqrt(limit) + 1):
        if sieve[p]:
            for multiple in range(p * p, limit + 1, p):
                sieve[multiple] = 0
    return [n for n in range(2, limit + 1) if sieve[n]]


def vp(n, p):
    n, count = abs(n), 0
    assert n
    while n % p == 0:
        n //= p
        count += 1
    return count


def min_assignment(cost):
    """DP over column subsets; row index is the subset cardinality."""
    size = len(cost)
    dp = {0: (0, ())}
    for mask in range(1 << size):
        value, permutation = dp[mask]
        row = mask.bit_count()
        if row == size:
            continue
        for column in range(size):
            if mask & (1 << column):
                continue
            following = mask | (1 << column)
            candidate = (value + cost[row][column], permutation + (column,))
            if following not in dp or candidate < dp[following]:
                dp[following] = candidate
    return dp[(1 << size) - 1]


def v2_formula(size, shift):
    return 2 * size * shift + 3 * size * (size - 1) + 2 * sum((size - j) * vp(j, 2)
                                                           for j in range(1, size))


def run(output):
    moments = ode_moments(139)
    assert moments == path_moments(139)
    assert moments[:4] == [1, 12, 3024, 4390848]
    print("A.2 CERTIFICATE: integer determinants and rigorous logarithmic intervals")
    print("Python:", platform.python_version(), "; external packages: none")
    print("All 140 moments through A_557 agree by independent differential and path recurrences.")
    for size in range(1, 13):
        assert hankel(moments, size, 0) == zero_product(size)
        assert hankel(moments, size, 1) == one_product(size)
    print("Unshifted and once-shifted products: every size 1 through 12 passes.")
    shifts = (0, 1, 2, 3, 5, 25, 125)
    for size in range(1, 9):
        for shift in shifts:
            determinant = hankel(moments, size, shift)
            exponent = v2_formula(size, shift)
            assert vp(determinant, 2) == exponent
            assert (determinant // (1 << exponent)) % 4 == pow(3, size * shift, 4)
    print("Exact 2-adic formula and odd-part congruence: 56 size/shift instances pass.")

    labels = ("log_H", "Hadamard", "twice_log_det_X", "guaranteed_inert",
              "extracted_inert", "prime_2", "extracted_split", "remaining_cofactor",
              "log_factorial_denominator")
    printed = {
        5: ("782.0", "1070.7", "1115.3", "483.8", "521.1", "299.4", "294.8", "0.0", "333.3"),
        101: ("3229.2", "3715.7", "6703.8", "3255.8", "3304.7", "831.8", "330.2", "2237.2", "3474.6"),
        501: ("17684.2", "18396.8", "39323.1", "20223.1", "20266.6", "3049.8", "330.2", "15676.5", "21638.9"),
    }
    primes = prime_list(3000)
    data = {
        "schema": "appendix-a2-exact-certificate/1",
        "method": "two integer derivative recurrences; Bareiss; exact local division; dyadic log intervals",
        "python": platform.python_version(),
        "log_interval_bits": BITS,
        "log_series_terms": TERMS,
        "moment_maximum": 139,
        "max_derivative_order": 557,
        "finite_product_checks": {"sizes": list(range(1, 13)), "shifts": [0, 1]},
        "finite_two_adic_checks": {"sizes": list(range(1, 9)), "shifts": list(shifts)},
        "cases": [],
    }
    for a in (5, 101, 501):
        shift = (a - 1) // 4
        degrees = [a + 4 * j for j in range(8)]
        matrix = [[(-1) ** (shift + i + j) * moments[shift + i + j]
                   for j in range(8)] for i in range(8)]
        determinant = bareiss(matrix)
        assert determinant > 0
        factorials = [factorial(n) for n in degrees]
        denominator = prod(factorials)
        gram = Fraction(determinant ** 2, denominator)
        norms = [sum(Fraction(matrix[i][j] ** 2, factorials[j]) for j in range(8))
                 for i in range(8)]
        block_det = bareiss(contracted_power_block(8, shift))
        assert block_det % 4 == pow(3, 8 * shift, 4)
        assert determinant == 4 ** (8 * shift + 8 * 7) * zero_product(8, gamma) * block_det

        rest, factors = determinant, {}
        for p in primes:
            exponent = 0
            while rest % p == 0:
                rest //= p
                exponent += 1
            if exponent:
                factors[p] = exponent
        assert determinant == rest * prod(p ** exponent for p, exponent in factors.items())
        assert all(rest % p for p in primes)
        guarantees = {}
        for p in primes:
            if p <= a + 56 and p % 4 == 3:
                cost = [[(a + 4 * i + 4 * j) * p // (p * p - 1) for j in range(8)] for i in range(8)]
                minimum, witness = min_assignment(cost)
                if minimum:
                    assert factors[p] >= minimum
                    guarantees[p] = {"g_p": minimum, "minimising_permutation": list(witness)}

        values = (qlog(gram), isum(qlog(n) for n in norms), imul(ilog(determinant), 2),
                  isum(imul(ilog(p), 2 * row["g_p"]) for p, row in guarantees.items()),
                  isum(imul(ilog(p), 2 * e) for p, e in factors.items() if p % 4 == 3),
                  imul(ilog(2), 2 * factors[2]),
                  isum(imul(ilog(p), 2 * e) for p, e in factors.items() if p % 4 == 1),
                  imul(ilog(rest), 2), ilog(denominator))
        assert values[0][1] < values[1][0]
        for interval, cell in zip(values, printed[a]):
            assert rounding_proved(interval, cell), (a, interval, cell)
        row = {
            "a": a,
            "matrix_size": 8,
            "shift": shift,
            "determinant": str(determinant),
            "determinant_sha256_decimal": sha256(str(determinant).encode()).hexdigest(),
            "factorisation_cutoff": 3000,
            "extracted_factors": factors,
            "remaining_cofactor": str(rest),
            "cofactor_sha256_decimal": sha256(str(rest).encode()).hexdigest(),
            "cofactor_digits": len(str(rest)),
            "cofactor_mod_4": rest % 4,
            "cofactor_coprime_to_all_primes_at_most_3000": True,
            "inert_prime_above_3000_certified": rest > 1 and rest % 4 == 3,
            "gram_numerator": str(gram.numerator),
            "gram_denominator": str(gram.denominator),
            "permutation_bounds": guarantees,
            "contracted_block_identity_verified": True,
            "v2_det_X": factors[2],
            "v2_formula": v2_formula(8, shift),
            "table": {name: {"printed": cell, "interval": enclosing_decimals(interval),
                             "dyadic_endpoints": list(interval), "rounding_certified": True}
                      for name, interval, cell in zip(labels, values, printed[a])},
        }
        if a == 5:
            expected = {2: 216, 3: 109, 5: 51, 7: 31, 11: 17, 13: 14, 17: 8, 19: 7, 23: 5, 29: 2, 31: 1}
            assert factors == expected and rest == 1 and gram.denominator == 1
            h_factors = {p: 2 * e - vp(denominator, p) for p, e in factors.items()}
            assert h_factors == {2: 301, 3: 155, 5: 72, 7: 44, 11: 24, 13: 20, 17: 11, 19: 10, 23: 7, 29: 2, 31: 1}
            assert gram.numerator == prod(p ** e for p, e in h_factors.items())
            costs = [[(a + 4 * i + 4 * j) * 3 // 8 for j in range(8)] for i in range(8)]
            totals = [sum(costs[i][p[i]] for i in range(8)) for p in permutations(range(8))]
            assert min(totals) == 92 and totals.count(92) == 576
            actual_cost = [[vp(x, 3) for x in row] for row in matrix]
            assert min_assignment(actual_cost)[0] == 92
            assert [actual_cost[j][j] for j in range(8)] == [1, 4, 7, 10, 13, 16, 19, 22]
            gram_matrix = [[sum(Fraction(matrix[i][j] * matrix[k][j], factorials[j])
                                for j in range(8)) for k in range(8)] for i in range(8)]
            assert rational_determinant(gram_matrix) == gram
            row["gram_factorisation"] = h_factors
            row["g3_minimising_permutations"] = 576
            row["v3_minimum_actual_term"] = 92
            row["v3_cancellation_gain_det_X"] = 17
            row["independent_rational_gram_elimination"] = True
        else:
            assert rest > 1 and rest % 4 == 3
        data["cases"].append(row)
        print(f"a={a}: all 9 decimal entries enclosed and rounded correctly.")
        for label, interval in zip(labels, values):
            print(" ", label, enclosing_decimals(interval))
        print(f"  residual digits={len(str(rest))}; residual mod 4={rest % 4}; gcd with all primes <=3000 is 1")
        print("  residual SHA256(decimal):", row["cofactor_sha256_decimal"])
        if a != 5:
            print("  A prime congruent to 3 modulo 4 and greater than 3000 must divide this residual.")
    print("a=5: complete factorisations, 576 minimum permutations, cancellation gain 17, and rational Gram determinant verified.")
    print("All 27 table entries are certified by rational dyadic interval bounds.")
    output.write_text(json.dumps(data, indent=2) + "\n")
    print("Certificate written to", output.as_posix())
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("a2_certificate.json"))
    run(parser.parse_args().output)
