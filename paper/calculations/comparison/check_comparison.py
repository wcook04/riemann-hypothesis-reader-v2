#!/usr/bin/env python3
"""Exact certificates for the scalar family comparison and translate budgets.

No external packages are required. Fractions provide exact rational arithmetic.
The general parameter claims are proved in REPORT.md and proposed-a5.tex;
finite recurrence instances and displayed numerical enclosures are checked here.
"""
from fractions import Fraction as Q
import json


def ceil(q):
    return -((-q.numerator) // q.denominator)


def log_reduced(q, terms=70):
    """Enclose log(q) for 1 <= q <= 2 by an atanh series and its tail."""
    assert 1 <= q <= 2
    z = (q - 1) / (q + 1)
    z2 = z * z
    total = Q(0)
    term = z
    for j in range(terms):
        total += 2 * term / (2 * j + 1)
        term *= z2
    tail = 2 * term / ((2 * terms + 1) * (1 - z2))
    assert tail >= 0
    return total, total + tail


LOG2 = log_reduced(Q(2))


def log_interval(q):
    """Enclose log of a positive rational, reducing by exact powers of two."""
    q = Q(q)
    assert q > 0
    if q < 1:
        lo, hi = log_interval(1 / q)
        return -hi, -lo
    k = 0
    while q >= 2:
        q /= 2
        k += 1
    lo, hi = log_reduced(q)
    return lo + k * LOG2[0], hi + k * LOG2[1]


def decimal_outward(q, places, upper=False):
    scale = 10 ** places
    v = ceil(q * scale) if upper else (q * scale).numerator // (q * scale).denominator
    sign = '-' if v < 0 else ''
    v = abs(v)
    return f'{sign}{v // scale}.{v % scale:0{places}d}'


def decimal_pair(lo, hi, places=12):
    assert lo <= hi
    return [decimal_outward(lo, places), decimal_outward(hi, places, True)]


def finite_toy():
    # All values below are exact coefficients of log(2).
    D, n, h, E, delta, R = 4, 3, 30, 3, 18, 17
    metric_exp, denominator_exp = 28, 6
    gram_exp = metric_exp - 2 * denominator_exp
    c = n * gram_exp
    assert metric_exp > 0 and n < D and h > 0
    assert Q(2 ** metric_exp) * Q(1, 2 ** denominator_exp) ** 2 == 2 ** gram_exp
    assert delta == n * denominator_exp
    assert gram_exp == h - R + E
    assert D * (h - 3 * E) == c + 2 * delta == 84
    assert n * R == (n - D) * h + (n + 3 * D) * E + 2 * delta == 51
    dropped_R = Q((n + 3 * D) * E + 2 * delta, n)
    assert dropped_R == 27 and dropped_R - R == Q((D - n) * h, n) == 10
    return {'D': D, 'n': n, 'h/log2': h, 'E/log2': E, 'delta/log2': delta,
            'R/log2': R, 'c/log2': c, 'Gram_diagonal': 2 ** gram_exp,
            'lower/log2': 84, 'dropped_term/log2': -30, 'coarse_R/log2': 27}


def saturation_models():
    results = []
    for gamma, kappa, limit in [(3, 20, 44), (1, 20, 42), (1, 16, 34)]:
        for N in [3, 16, 81, 256, 10000]:
            E = N - 1
            h = 100 * E
            delta = kappa * N * E
            gram_exp = (100 - gamma - 2 * kappa) * N
            c = (N - 1) * gram_exp
            R = (limit * N - 101)
            assert N > N - 1 > 0 and h > 0 and gram_exp > 0
            assert c == (N - 1) * (h - R + E)
            assert c + 2 * delta == N * (h - gamma * E)
            assert Q(R, E) == limit - Q(100 - gamma - 2 * kappa, N - 1)
        results.append({'gamma': gamma, 'kappa': kappa, 'limiting_allowance': limit,
                        'deficit_numerator': 100 - gamma - 2 * kappa,
                        'N_checked': [3, 16, 81, 256, 10000]})
    return results


def recurrence_case(b, D, DX, tau):
    e = Q(1, b ** 4)
    rho = Q(DX, 2 * D)
    assert D >= (1 - 5 * e) * DX and 0 < rho < 1
    assert 19 * e < tau < 1
    A = (1 - 19 * e) / (tau - 19 * e)
    loglo, loghi = log_interval(A)
    J = ceil(loghi / rho)
    # The enclosure certifies that this integer has the intended ceiling cost.
    assert (J - 1) * rho < loglo <= loghi <= J * rho
    assert J * rho <= loglo + 1
    tj = 19 * e + (1 - 19 * e) * (1 - rho) ** J
    assert tj <= tau
    Fhi = 1 + loghi
    assert J * DX <= 2 * D * Fhi
    s = tau + 2 * Q(1, b ** 8) * Fhi
    if tau == Q(2, b ** 2):
        assert s <= Q(4, b ** 2)
    return {'b': b, 'D': D, 'DX': DX, 'tau': str(tau), 'J': J,
            'stopping_verified': True, 'ceiling_verified': True,
            'missing_fraction_upper': decimal_outward(s, 12, True)}


def k18_interval(b):
    # f*x=1 is the uniform worst case. This evaluates the sufficient allowance.
    lo, hi = log_interval(Q(b))
    A = Q(b ** 4 - 19, 2 * b ** 2 - 19)
    flo, fhi = log_interval(A)
    flo, fhi = 1 + flo, 1 + fhi
    theta = 1 - Q(4, b ** 2)
    klo = 1 + (1 + 2 / hi ** 4 + 8 * flo / hi) / theta
    khi = 1 + (1 + 2 / lo ** 4 + 8 * fhi / lo) / theta
    return decimal_pair(klo, khi)


def k4_interval(b, x1):
    # Budget evaluation for f*x=1. These toy scales are not arithmetic data.
    lo, hi = log_interval(Q(b))
    tau = Q(1, b * x1 ** 3)
    e = Q(1, b ** 4)
    assert 19 * e < tau < 1
    A = (1 - 19 * e) / (tau - 19 * e)
    flo, fhi = log_interval(A)
    flo, fhi = 1 + flo, 1 + fhi
    slo = tau + 2 * Q(1, b ** 8) * flo
    shi = tau + 2 * Q(1, b ** 8) * fhi
    assert 0 < slo <= shi < 1
    B = 2 * x1 ** 2 * b ** 2
    qlo = 8 / hi + 12 / hi ** 2 + 40 / hi ** 4
    qhi = 8 / lo + 12 / lo ** 2 + 40 / lo ** 4
    klo = 6 / hi + (qlo + 1 / hi ** 4 + slo * (B + b) / (b * hi ** 4)
                    + 4 * flo / hi) / (1 - slo)
    khi = 6 / lo + (qhi + 1 / lo ** 4 + shi * (B + b) / (b * lo ** 4)
                    + 4 * fhi / lo) / (1 - shi)
    return decimal_pair(klo, khi)


def main():
    finite = finite_toy()
    saturation = saturation_models()
    recurrences = []
    for b in [4, 5, 7, 16, 32, 100]:
        for D, DX in [(37, 31), (97, 96), (257, 17)]:
            recurrences.append(recurrence_case(b, D, DX, Q(2, b ** 2)))
    for b, x1 in [(4, 1), (16, 2), (64, 4), (256, 8)]:
        recurrences.append(recurrence_case(b, 97, 61, Q(1, b * x1 ** 3)))
    # Exact final rational absorption for L >= 19.
    final_upper = 1 + Q(100, 99) * (17 + Q(8, 19) + Q(2, 19 ** 4))
    gap = 19 - final_upper
    assert gap > 0
    # Uniform finite K4 < 6 from the standing hierarchy, with L >= 10.
    # All monotone reductions used here are proved in REPORT.md.
    b0, L0 = 1024, 10
    F_over_L = Q(1101, 1000)
    raw_F_over_L = 1 + Q(1, 10) + Q(3, 10 ** 6) + Q(38, 10 * b0 ** 2)
    assert Q(19, b0 ** 2) < Q(1, 2)
    assert raw_F_over_L < F_over_L
    raw_s = Q(1, b0) + 2 * F_over_L / b0 ** 7
    assert raw_s < Q(1, 1000)
    raw_completion = (Q(2, L0 ** 4) + Q(1, b0 * L0 ** 4)
                      + 4 * F_over_L / (b0 ** 6 * L0 ** 3)
                      + 2 * F_over_L / (b0 ** 8 * L0 ** 3))
    assert raw_completion < Q(1, 4000)
    finite_six_upper = (Q(3, 5)
                       + (Q(231, 250) + Q(1, 10000) + Q(1, 4000)
                          + 4 * F_over_L) / Q(999, 1000))
    assert finite_six_upper < 6 < 10
    # Polynomial b^4 - 19b^2 + 19 at b = 5+u has nonnegative coefficients.
    assert (1, 20, 131, 310, 169) == (1, 4 * 5, 6 * 5 ** 2 - 19,
                                              4 * 5 ** 3 - 38 * 5,
                                              5 ** 4 - 19 * 5 ** 2 + 19)
    assert all(c > 0 for c in (1, 20, 131, 310, 169))
    budget_examples = [{'b': str(2 ** k), 'x1': 2,
                        'K18_interval': k18_interval(2 ** k),
                        'K4_interval': k4_interval(2 ** k, 2)}
                       for k in [8, 16, 32, 64, 128]]
    result = {'status': 'PASS', 'arithmetic': 'exact integers and rational intervals',
              'log_series_terms': 70, 'toy': finite, 'saturation': saturation,
              'recurrences': recurrences,
              'L_ge_19_upper_fraction': str(final_upper),
              'L_ge_19_positive_gap_fraction': str(gap),
              'L_ge_10_K4_upper_fraction': str(finite_six_upper),
              'L_ge_10_gap_below_6_fraction': str(6 - finite_six_upper),
              'L_ge_10_prerequisites': 'x,f,x1 >= 1, L >= 10, x1^(10^6) <= b',
              'budget_evaluations_only': budget_examples,
              'scope': 'Finite certificates check formulae and constants; general proofs are in REPORT.md.'}
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
