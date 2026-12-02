#!/usr/bin/env python3
"""Exact A.4 7-adic calculation and elementary lift-budget examples.

Run from the return root:
    python3 calculations/lifts_calculations.py > calculations/lifts_calculations.output.json

Only the Python standard library is required. Curve coefficients are copied from
Rubinstein v1.5.7, TeX 1386, and all subsequent arithmetic is derived here.
Floating point is used only for the displayed logarithmic greedy estimates.
"""
from fractions import Fraction as F
from math import comb, factorial, ceil, log, exp
import json


ZERO = (0, 0, 0)
ONE = (1, 0, 0)


def add(a, b):
    return tuple(a[i] + b[i] for i in range(3))


def scale(a, c):
    return tuple(c * x for x in a)


def mul(a, b):
    """Multiply in Z[alpha], alpha^3 = alpha + 1."""
    c = [0] * 5
    for i in range(3):
        for j in range(3):
            c[i + j] += a[i] * b[j]
    for k in (4, 3):
        c[k - 3] += c[k]
        c[k - 2] += c[k]
    return tuple(c[:3])


def trace(a):
    # Tr(1)=3, Tr(alpha)=0, Tr(alpha^2)=2.
    return 3 * a[0] + 2 * a[2]


def vp(a, p):
    if isinstance(a, F):
        return vp(a.numerator, p) - vp(a.denominator, p)
    if a == 0:
        raise ValueError("valuation of zero is infinite")
    v = 0
    while a % p == 0:
        a //= p
        v += 1
    return v


def unit_mod(a, p):
    a = F(a) / F(p) ** vp(a, p)
    return (a.numerator % p) * pow(a.denominator % p, -1, p) % p


def qrecord(a):
    a = F(a)
    return {"numerator": str(a.numerator), "denominator": str(a.denominator)}


def residue_matrix():
    """Compute Pi/7^3 from its derivative residues in F_49, without complex floats."""
    def plus(x, y):
        return ((x[0]+y[0]) % 7, (x[1]+y[1]) % 7)
    def times(x, y):
        return ((x[0]*y[0]+6*x[1]*y[1]) % 7,
                (x[0]*y[1]+x[1]*y[0]) % 7)
    roots = [(5, 0), (1, 4), (1, 3)]
    vals = [plus(times(a, a), (4, 0)) for a in roots]
    assert vals == [(1, 0), (3, 1), (3, 6)]
    col = [times((4, 0), a) for a in vals]  # multiply by 1/2
    M = [[col[(i-j) % 3] for j in range(3)] for i in range(3)]
    Pi = []
    for i in range(3):
        row = []
        for j in range(3):
            t = (0, 0)
            for k in range(3):
                t = plus(t, times(M[i][k], M[k][j]))
            row.append(times((5, 0), t))  # divide by 25!/7^3 = 3
        Pi.append(row)
    assert [Pi[i][0] for i in range(3)] == [(0, 0), (0, 2), (0, 5)]
    assert all(plus(plus(row[0], row[1]), row[2]) == (0, 0) for row in Pi)
    minor = plus(times(Pi[0][0], Pi[1][1]), times((6, 0), times(Pi[0][1], Pi[1][0])))
    assert minor == (3, 0)
    return {"entries_as_a_plus_b_d": Pi, "principal_minor": minor,
            "roots_as_a_plus_b_d": roots, "tau25_scaled_at_roots": vals}


def derivatives(top=33):
    """t=-x/y, s=-1/y, dz=dx/(2y).

    The curve gives t'=1-2Ats-3Bs^2 and s'=3t^2+As^2.
    Leibniz's rule gives the exact exponential-coefficient recurrence below.
    """
    A = (-1321920, -2315520, -1747440)
    B = (1387435392, 2434707072, 1837866240)
    T, S = [ZERO] * (top + 1), [ZERO] * (top + 1)
    for n in range(top):
        ts, ss, tt = ZERO, ZERO, ZERO
        for i in range(n + 1):
            c = comb(n, i)
            ts = add(ts, scale(mul(T[i], S[n - i]), c))
            ss = add(ss, scale(mul(S[i], S[n - i]), c))
            tt = add(tt, scale(mul(T[i], T[n - i]), c))
        T[n + 1] = add(ONE if n == 0 else ZERO,
                       add(scale(mul(A, ts), -2), scale(mul(B, ss), -3)))
        S[n + 1] = add(scale(tt, 3), mul(A, ss))
    assert T[1] == ONE
    assert T[3] == ZERO
    assert T[5] == (63452160, 111144960, 83877120)
    return T


def a4_seven():
    T = derivatives()
    a, b = T[25], T[27]
    sa, sb = trace(a), trace(b)
    fa, fb = factorial(25), factorial(27)
    # For a circulant M with first-column entries the conjugates of tau/2:
    # lambda_0=Tr(tau)/2 and lambda_+ lambda_-=(3 Tr(tau^2)-Tr(tau)^2)/8.
    U = F(3 * trace(mul(a, a)) - sa**2, 8)
    V = F(3 * trace(mul(b, b)) - sb**2, 8)
    W = F(3 * trace(mul(a, b)) - sa * sb, 4)
    constant_eigenvalue = F(sa**2, 4 * fa) + F(sb**2, 4 * fb)
    augmentation_determinant = (
        U**2 / fa**2 + V**2 / fb**2 + (W**2 - 2 * U * V) / (fa * fb)
    )
    determinant = constant_eigenvalue * augmentation_determinant
    assert determinant > 0
    assert vp(constant_eigenvalue, 7) == 5
    assert vp(augmentation_determinant, 7) == 6
    assert vp(determinant, 7) == 11
    assert unit_mod(constant_eigenvalue, 7) == 6
    assert unit_mod(augmentation_determinant, 7) == 2
    assert unit_mod(determinant, 7) == 5
    assert [vp(determinant, p) for p in (5, 7, 11, 17, 19)] == [12, 11, 6, 3, 3]
    assert tuple(c // 7**3 % 7 for c in a) == (4, 0, 1)
    assert min(vp(c, 7) for c in b) == 4
    assert [vp(sa, 7), vp(sb, 7)] == [4, 4]
    # Pi/7^3 over F_49=F_7[d]/(d^2-6) has first column
    # (0, 2d, -2d), up to interchanging the two nonreal classes.
    # Its row sums vanish; any principal 2x2 minor is 3 mod 7.
    assert (-F(2 * -2 * 6)).numerator % 7 == 3
    # Each derivative has the guaranteed order floor(7 n/48)=3;
    # the two factorials both have order 3. This only sees entry order 3.
    assert [25 * 7 // 48, 27 * 7 // 48] == [3, 3]
    assert [vp(fa, 7), vp(fb, 7)] == [3, 3]
    return {
        "curve": "y^2=x^3+Ax+B, alpha^3=alpha+1; coefficients in source",
        "tau": {str(n): list(T[n]) for n in (25, 27, 29, 31, 33)},
        "trace_tau25": str(sa), "trace_tau27": str(sb),
        "tau25_over_7cubed_mod7": [4, 0, 1],
        "tau27_coefficient_valuations": [vp(c, 7) for c in b],
        "trace_valuations": [vp(sa, 7), vp(sb, 7)],
        "trace_units_mod7": [unit_mod(sa, 7), unit_mod(sb, 7)],
        "factorial_units_mod7": [unit_mod(fa, 7), unit_mod(fb, 7)],
        "Pi_over_7cubed_first_column_mod7": ["0", "2*d", "-2*d"],
        "residue_field": "F_7[d]/(d^2-6)",
        "Pi_over_7cubed_rank_mod7": 2,
        "residue_matrix_calculation": residue_matrix(),
        "constant_eigenvalue": qrecord(constant_eigenvalue),
        "augmentation_determinant": qrecord(augmentation_determinant),
        "determinant": qrecord(determinant),
        "seven_valuations": {"constant_line": 5, "augmentation_plane": 6, "total": 11},
        "seven_units_mod7": {"constant_line": 6, "augmentation_plane": 2, "total": 5},
        "determinant_valuations": {str(p): vp(determinant, p) for p in (5, 7, 11, 17, 19)},
        "guaranteed_entry_order": 3,
        "guaranteed_determinant_order": 9,
        "actual_determinant_order": 11,
        "guaranteed_increment_three_blocks": 27,
        "actual_increment_three_blocks": 33,
    }


def fock_shift():
    # Coefficient of z^n after contraction against w^s in t(z+w).
    checks = []
    for s in (0, 2, 4):
        for n in (25, 27, 29):
            multiplier = F(factorial(s) * comb(n + s, s), factorial(n + s))
            assert multiplier == F(1, factorial(n))
            checks.append({"source_degree": s, "output_degree": n,
                           "derivative_order": n + s, "multiplier": qrecord(multiplier)})
    return checks


def greedy():
    D, dx, b = 10000, 100, 10
    rate, threshold = F(2 * dx, 5 * D), F(2, b*b)
    factor = 1 - rate
    l = 0
    missed = F(1)
    while missed > threshold:
        missed *= factor
        l += 1
    lexp = ceil(log(float(1 / threshold)) / float(rate))
    assert factor**(l-1) > threshold >= factor**l
    assert lexp == 979 and l == 977
    return {
        "D": D, "source_dimension": dx, "b": b,
        "rate": str(rate), "contraction_factor": str(factor), "threshold": str(threshold),
        "geometric_steps": l, "exponential_sufficient_steps": lexp,
        "geometric_missed_share": float(missed),
        "exponential_missed_share_bound": exp(-lexp * float(rate)),
        "number_times_source_dimension": lexp * dx,
        "paper_upper_budget_5Dlog1plus2b2": 5 * D * log(1 + 2*b*b),
        "stages": [{"l": k, "geometric_missed_share": float(factor**k)}
                   for k in (0, 100, 250, 500, 750, l)],
        "scope": "Numerical model of the abstract spreading inequality; not admissible RH parameters.",
    }


def budgets():
    rows = []
    for L in (10, 100, 1000):
        r = F(4, L*L)
        rows.append({"log_b": L, "archimedean_cost_over_allowance_for_unit_constant": str(r),
                     "denominator_cost_over_allowance_for_unit_constant": str(r)})
    counts = []
    for m in (1, 2, 3, 4, 10, 10000):
        s = sum(m-i for i in range(1, m+1))
        assert s == m*(m-1)//2
        counts.append({"m": m, "surviving_pairs": s, "coarse_square_bound": m*m})
    # Four charges: (B-J)+B+2*x1+(2*B+F)=4*B+2*x1-(J-F).
    B, x1, J, Fsum = 100, 20, 700, 150
    four = (B-J)+B+2*x1+(2*B+Fsum)
    assert four == 4*B+2*x1-(J-Fsum)
    assert four <= 6*B-(J-Fsum)
    return {"normalised_cost_examples": rows, "triangular_counts": counts,
            "four_height_charges_example": {"B": B, "x1": x1, "J": J, "F": Fsum,
                                            "u": J-Fsum, "sum": four,
                                            "six_B_minus_u": 6*B-(J-Fsum)},
            "scope": "Arithmetic checks of derived formulas, not computations of automorphic data."}


def norm_five_branch():
    # Q(i), pi=2+i, e=(0,bar(pi)), P(z,w)=z*w^2+3*z^3.
    # Gaussian contractions have <z^r,z^s>=delta(r,s)*r!.
    barpi = (2, -1)
    square = (barpi[0]**2-barpi[1]**2, 2*barpi[0]*barpi[1])
    norm = barpi[0]**2 + barpi[1]**2
    assert norm == 5 and square == (3, -4)
    assert square[0]**2+square[1]**2 == 25
    return {"pi": "2+i", "norm_pi": norm, "vector_e": "(0,2-i)",
            "orthogonal_complement": "Q(i)*(1,0)",
            "source_polynomial": "z*w^2+3*z^3",
            "restricted_polynomial": "(3-4i)*z+3*z^3",
            "degree_one_branch": "(3-4i)*z", "normalising_factor": "(3-4i)^(-1)",
            "normalising_factor_squared_norm": "1/25",
            "scope": "Fock and branching analogue, not a specialisation of admissible Data."}


if __name__ == "__main__":
    result = {"a4_seven": a4_seven(), "fock_shift": fock_shift(),
              "greedy": greedy(), "budgets": budgets(), "norm_five_branch": norm_five_branch()}
    print(json.dumps(result, indent=2))
