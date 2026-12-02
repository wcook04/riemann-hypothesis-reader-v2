#!/usr/bin/env python3
"""Exact checks for the Step 5 model; all mathematical witnesses are in notes/two_prime_model.md.

Run: python3 calculations/chebyshev_checks.py
Only Python's standard library is required. All decisive equalities use Fraction.
The finite binomial examples illustrate, rather than prove, the universal argument.
"""
from fractions import Fraction as F
from math import comb, prod
import json


def valuation(q, p):
    q = F(q)
    if not q:
        return None
    n, d = abs(q.numerator), q.denominator
    answer = 0
    while n % p == 0:
        n //= p
        answer += 1
    while d % p == 0:
        d //= p
        answer -= 1
    return answer


def supported_at_two_three(q):
    q = F(q)
    for n in [abs(q.numerator), q.denominator]:
        if n == 0:
            continue
        for p in [2, 3]:
            while n % p == 0:
                n //= p
        assert n == 1


def vec_scale(q, v):
    return tuple(F(q) * x for x in v)


def diag_apply(d, v):
    return tuple(x * y for x, y in zip(d, v))


def norm_sq(v):
    return sum(x * x for x in v)


def gram_det(v, w):
    return norm_sq(v) * norm_sq(w) - sum(x * y for x, y in zip(v, w)) ** 2


def main():
    y, z = (F(1, 2), F(0)), (F(0), F(1, 9))
    theta = {"1": (F(1), F(1)), "t": (F(1, 2), F(3))}
    gamma = {"1": F(9), "t": F(3)}
    local = {}
    for p in [2, 3, 5]:
        u = F(4) if p == 2 else F(1)
        images = {}
        for name, matrix in theta.items():
            uy = vec_scale(u, diag_apply(matrix, y))
            gz = vec_scale(gamma[name], diag_apply(matrix, z))
            assert all(x == 0 or valuation(x, p) >= 0 for x in uy + gz)
            images[name] = {"U_theta_y": uy, "gamma_theta_z": gz}
        local[str(p)] = {"U": u, "valuation_det_U": valuation(u, p), "images": images}

    # Rational entries are supported at 2 and 3, so every other prime is a unit case.
    for v in [y, z, *theta.values(), *[diag_apply(a, y) for a in theta.values()],
              *[diag_apply(a, z) for a in theta.values()]]:
        for q in v:
            supported_at_two_three(q)

    gram = {name: gram_det(diag_apply(a, y), diag_apply(a, z)) for name, a in theta.items()}
    volume = {name: prod(a) ** 2 for name, a in theta.items()}
    selected = "t"
    index_factor = gamma[selected] ** 2 * gram[selected]
    denom_factor = gamma[selected] ** -2
    volume_factor = volume["1"] / volume[selected]
    factors = [index_factor, denom_factor, volume_factor]
    multipliers = [F(16), F(9), F(9, 4)]
    assert gram == {"1": F(1, 324), "t": F(1, 144)}
    assert volume == {"1": F(1), "t": F(9, 4)}
    assert factors == [F(1, 16), F(1, 9), F(4, 9)]
    assert all(h * q == 1 for h, q in zip(multipliers, factors))
    assert prod(factors) == gram["1"]
    assert prod(multipliers) == 324
    assert norm_sq(y) * norm_sq(z) == gram["1"]  # Orthogonal completion gives equality.

    # Logs of these positive rationals are represented by their exponents at 2 and 3.
    ledger = {
        "c": (-2, 0),
        "2_delta": (4, 0),
        "n_prime_b_short": (0, -4),
        "n_prime_b_denom": (0, 2),
        "b_volume": (-2, 2),
    }
    ledger_sum = tuple(sum(x[i] for x in ledger.values()) for i in [0, 1])
    assert ledger_sum == (0, 0)

    # Two active odd powers at (a,w,p)=(101,1,3).
    ramps = [F(101, 3) - 1, F(101, 27) - 1]
    assert sum(ramps) == F(956, 27)
    assert sum(x.numerator // x.denominator for x in ramps) == 34
    assert sum(ramps).numerator // sum(ramps).denominator == 35

    # The retained small Chebyshev example has a nonzero integer cofactor >= 1.
    central = comb(12, 6)
    forced = 7 * 11
    assert central == 924 and central // forced == 12
    central8 = comb(8, 4)
    forced8 = 5 * 7
    assert central8 == 70 and central8 // forced8 == 2
    central10 = comb(10, 5)
    forced10 = 7
    assert central10 == 252 and central10 // forced10 == 36
    central20 = comb(20, 10)
    forced20 = 11 * 13 * 17 * 19
    assert central20 == 184756 and forced20 == 46189 and central20 // forced20 == 4

    # Distinguish final rounding from summand rounding with a negative normalising exponent.
    gain, local_error = F(1, 3), F(7, 4)
    total = gain - local_error
    exponent = total.numerator // total.denominator
    normalising_factor = F(3) ** -exponent
    loss = total - exponent
    assert exponent == -2 and normalising_factor == 9 and 0 <= loss < 1

    return {
        "checks": "all exact assertions passed",
        "model": {"y": y, "z": z, "theta": theta, "gamma": gamma,
                  "both_twists_allowed_at_every_prime": True,
                  "selected_twist_at_every_embedding": selected,
                  "other_primes": "All displayed rational entries are units outside 2 and 3."},
        "local_integrality": local,
        "Gram": gram,
        "Z": volume,
        "height_factors": factors,
        "height_multipliers_H": multipliers,
        "height_witness_products_H_times_factor": [h*q for h, q in zip(multipliers, factors)],
        "ledger_coefficients_of_log2_log3": ledger,
        "ledger_sum_coefficients": ledger_sum,
        "rounding": {"ramps": ramps, "total": sum(ramps), "sum_of_floors": 34,
                     "floor_of_sum": 35},
        "negative_exponent": {"gain": gain, "local_error": local_error,
                              "g": exponent, "c_B_at_3": normalising_factor,
                              "floor_loss_in_units_of_log3": loss},
        "Chebyshev_examples": [
            {"n": 4, "binomial": central8, "forced_product": forced8, "cofactor": 2},
            {"n": 5, "binomial": central10, "forced_product": forced10, "cofactor": 36},
            {"n": 6, "binomial": central, "forced_product": forced, "cofactor": 12},
            {"n": 10, "binomial": central20, "forced_product": forced20, "cofactor": 4},
        ],
        "proof_scope": "Exact rational checks of the stated finite models, not a fresh Lean compilation. The all-prime extension follows from the proved 2,3 support and rationality; the universal dyadic Chebyshev argument is given in prose."
    }


if __name__ == "__main__":
    print(json.dumps(main(), default=lambda x: str(x), indent=2))
