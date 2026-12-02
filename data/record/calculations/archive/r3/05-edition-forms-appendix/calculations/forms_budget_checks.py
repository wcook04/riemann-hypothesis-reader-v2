#!/usr/bin/env python3
"""Exact finite checks for the derivations in revised Sections 13 and 14.

Run: python3 calculations/forms_budget_checks.py
The numerical choices illustrate the displayed algebra; they are not admissible
automorphic data for the proof. No Lean compilation is asserted.
"""
from fractions import Fraction as Q
import json
import math


def greedy_example():
    D, d_x, b = 10000, 100, 10
    eta = Q(1, 8 * b * b)
    rate = Q(2 * d_x, 5 * D)
    q = 1 - rate
    threshold = Q(2, b * b)
    n = 0
    remaining = Q(1)
    while remaining > threshold:
        n += 1
        remaining *= q
    assert q ** (n - 1) > threshold >= q ** n
    assert Q(13, 32) - Q(2, 5) == Q(1, 160)
    assert Q(9, b ** 4) <= eta and Q(5, b ** 4) <= eta
    exp_count = math.ceil(math.log(b * b / 2) / float(rate))
    assert math.exp(-exp_count * float(rate)) <= float(threshold)
    return {
        "scope": "Upper envelopes for the abstract greedy contraction, not actual ranks of constructed automorphic forms.",
        "D": D,
        "d_X": d_x,
        "b": b,
        "eta": str(eta),
        "rate": str(rate),
        "stopping_share": str(threshold),
        "geometric_steps": n,
        "exponential_steps": exp_count,
        "geometric_missing_dimension_at_stop": float(D * remaining),
        "exponential_missing_dimension_at_stop": D * math.exp(-exp_count * float(rate)),
        "samples": [{"step": l, "geometric_missing_upper_bound": float(D * q ** l)}
                    for l in [0, 100, 250, 500, 750, n]],
        "count_times_source_dimension": exp_count * d_x,
        "intermediate_count_bound": 2.5 * (1 + math.log(b * b / 2)) * D,
        "theorem_count_bound": 5 * D * math.log(1 + 2 * b * b),
    }


def four_factor_cost():
    # Coefficient vectors in (B, x1, J, F) make the sum exact.
    factors = [(1, 0, -1, 0), (1, 0, 0, 0), (0, 2, 0, 0), (2, 0, 0, 1)]
    total = tuple(sum(v[i] for v in factors) for i in range(4))
    assert total == (4, 2, -1, 1)
    B, x1, J, F = 7, 3, 31, 13
    u = J - F
    exact = sum(sum(c * x for c, x in zip(v, (B, x1, J, F))) for v in factors)
    bound = 6 * B - u
    assert exact == 4 * B + 2 * x1 - u == 16
    assert exact <= bound == 24
    return {"variables": ["B", "x1", "J", "F"], "factor_coefficient_vectors": factors,
            "total_coefficients": total, "identity": "4 B + 2 x1 - (J-F)",
            "toy_values": {"B": B, "x1": x1, "J": J, "F": F},
            "exact_cost": exact, "six_budget_bound": bound}


def exchange_counts():
    rows = []
    for m in [1, 2, 3, 10, 100]:
        pairs = [(i, j) for i in range(1, m + 1) for j in range(i + 1, m + 1)]
        count = len(pairs)
        assert count == m * (m - 1) // 2
        assert count <= m * m
        rows.append({"m": m, "chain_pairs": count, "completion_grid_pairs": m * m,
                     "completion_squared_pairs": 2 * m * m})
    return rows


def determinant_and_projection():
    t = Q(1, 4)
    unprojected = (1 - t * t) ** 2
    projected = Q(1)
    full_moment = (1 + t * t) ** 2 + (1 - t * t) ** 2
    assert unprojected == Q(225, 256) < projected
    assert full_moment == Q(257, 128) == 2 * (1 + t ** 4)
    gram1 = 4 * 40 - 4 * 4
    gram_twist = 25 * 221 - 25 * 25
    ratio = Q(36, 1225)
    assert gram1 == 144 and gram_twist == 4900
    assert Q(gram1, gram_twist) == ratio
    assert Q(144) * Q(1, 16) * Q(1, 9) == 1
    assert Q(144) * Q(1, 16) * Q(1, 9) * Q(1, 25) == Q(1, 25)
    return {"projection_example": {"unprojected_summand": str(unprojected),
                                    "projected_summand": str(projected), "unprojected_total": str(full_moment)},
            "fixed_determinant": {"G1": gram1, "G_twist": gram_twist, "ratio": str(ratio),
                                  "product_formula": "144 * (1/16) * (1/9) = 1"}}


def scale_costs():
    # If m^2 <= 4x and a=xb, both ratios are at most 4/(log b)^2.
    rows = []
    for log_b in [10, 20, 100]:
        rows.append({"log_b": log_b, "upper_ratio_to_budget": str(Q(4, log_b ** 2))})
    # Bounds from the exact choice window; values are only a finite check.
    N, k, f = 101, 3, 5
    gap = f * (k * math.log(N) - math.log(N ** k - 1))
    assert 0 <= gap <= 2 * f / N
    return {"cost_ratios": rows, "level_example": {"N": N, "k": k, "f": f,
            "difference_fk_logN_minus_f_log_Nk_minus1": gap, "upper_bound_2f_over_N": 2 * f / N}}


if __name__ == "__main__":
    print(json.dumps({"greedy": greedy_example(), "main_pair": four_factor_cost(),
                      "exchange_counts": exchange_counts(),
                      "linear_algebra": determinant_and_projection(), "scales": scale_costs(),
                      "verification": "All exact identities and stated finite assertions passed."}, indent=2))
