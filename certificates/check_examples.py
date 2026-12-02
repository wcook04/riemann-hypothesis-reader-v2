"""Replay the finite theta census and the known lemniscate cofactor data."""
from hashlib import sha256
from math import gcd, isqrt, prod
import sys


def primes_below(limit):
    return [n for n in range(2, limit) if all(n % j for j in range(2, isqrt(n) + 1))]


def factorial_valuation(n, p):
    total = 0
    while n:
        n //= p
        total += n
    return total


def theta_census():
    counts = {}
    orders = []
    inert = [p for p in primes_below(72) if p != 2 and pow(-9239, (p - 1) // 2, p) == p - 1]
    assert len(inert) == 10
    for p in inert:
        for n in range(p + 1, 481, p + 1):
            m = n // (p + 1)
            valuation = factorial_valuation(n, p) - m - factorial_valuation(m, p)
            assert valuation < n * p // (p * p - 1)
            counts[valuation] = counts.get(valuation, 0) + 1
            if valuation:
                orders.append((p, n))
    assert counts == {0: 118, 1: 6}
    assert orders == [(19, n) for n in range(380, 481, 20)]
    remaining = len(inert) * len(range(2, 481, 2)) - sum(counts.values())
    assert remaining == 2276
    print('Theta at d=9239: 118 units, six of valuation 1, and 2276 undetermined.')


def lemniscate_cofactor():
    # D²(u^j) has only the u^(j−2) and u^(j+2) terms. Take 1000 such
    # derivatives of u and extract the coefficient of u via D at zero.
    coefficients = {1: 1}
    for i in range(1000):
        next_coefficients = {}
        for j, c in coefficients.items():
            if j > 1:
                next_coefficients[j - 2] = next_coefficients.get(j - 2, 0) + c * j * (j - 1)
            if j + 2 <= 1 + 2 * (999 - i):
                next_coefficients[j + 2] = next_coefficients.get(j + 2, 0) - c * j * (j + 1)
        coefficients = next_coefficients
        if i in (1, 3):
            assert coefficients[1] == {1: -12, 3: 3024}[i]
    derivative = abs(coefficients[1])
    n = 2001
    forced = 2 ** ((n - 1) // 2)
    for p in primes_below(n):
        if p % 4 == 3:
            forced *= p ** (n * p // (p * p - 1))
    quotient, rem = divmod(derivative, forced)
    assert rem == 0
    # Lucas primality certificate for the 15-digit split prime.
    split_prime = 491594075114633
    factors = [(2, 3), (7, 1), (83, 1), (49613, 1), (2131793, 1)]
    assert 8101 in primes_below(8102)
    assert prod(q**e for q, e in factors) == split_prime - 1
    assert all(all(q % d for d in range(2, isqrt(q) + 1)) for q, _ in factors)
    assert pow(3, split_prime - 1, split_prime) == 1
    assert all(gcd(pow(3, (split_prime - 1) // q, split_prime) - 1, split_prime) == 1
               for q, _ in factors)
    cofactor, rem = divmod(quotient, 8101 * split_prime)
    assert rem == 0 and cofactor % 8101 and cofactor % 491594075114633
    assert cofactor % 4 == 1 and len(str(cofactor)) == 2196
    assert sha256(str(cofactor).encode()).hexdigest() == (
        "2a22b7b468b54ab7cffd17507664692c37600fd753d8d2feb57a5bf264b05d54")
    assert pow(2, cofactor - 1, cofactor) != 1
    print('Cofactor: 2196 digits, composite by base-2 Fermat witness, congruent to 1 mod 4.')


if __name__ == '__main__':
    if sys.flags.optimize:
        sys.exit("The integer checks require assertions enabled.")
    theta_census()
    lemniscate_cofactor()
