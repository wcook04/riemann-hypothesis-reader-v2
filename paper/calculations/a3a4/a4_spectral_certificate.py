#!/usr/bin/env python3
"""Certify the small spectral separation and long-time Hadamard excess in A.4.

Run from the return root:
  python3 calculations/a3a4/a4_spectral_certificate.py > calculations/a3a4/a4_spectral_certificate.output.txt

Input: the exact derivative coefficients and determinant in a4_chain.json.
All inequalities use Arb balls at 512 bits. Real-root isolation uses rational
bisection. The surrounding Fourier and convexity identities are proved in A.4.
No finite enumeration of a chain of 10^21 lifts is used.
"""
from fractions import Fraction
from math import factorial
from pathlib import Path
import hashlib
import json
from flint import arb, acb, ctx, fmpq

HERE = Path(__file__).resolve().parent


def rational(x):
    x = Fraction(x)
    return arb(fmpq(x.numerator, x.denominator))


def real_root():
    lo, hi = Fraction(1), Fraction(2)
    for _ in range(600):
        mid = (lo + hi) / 2
        if mid**3 - mid - 1 < 0:
            lo = mid
        else:
            hi = mid
    assert lo**3 - lo - 1 < 0 < hi**3 - hi - 1
    centre, radius = (lo + hi) / 2, (hi - lo) / 2
    return rational(centre) + arb(0, rational(radius).upper()), [str(lo), str(hi)]


def main():
    ctx.prec = 512
    source = HERE / 'a4_chain.json'
    data = json.loads(source.read_text())
    alpha, alpha_certificate = real_root()
    delta = acb(0, arb(23).sqrt())
    roots = [acb(alpha), (-alpha + delta/(3*alpha**2-1))/2,
             (-alpha - delta/(3*alpha**2-1))/2]
    omega = acb(-arb(1)/2, arb(3).sqrt()/2)
    lambdas = {}
    for n in (25, 27, 29, 31, 33):
        coeff = list(map(rational, data['tau'][str(n)]))
        values = [sum((coeff[j] * root**j for j in range(3)), acb(0))
                  for root in roots]
        eigenvalues = [sum((values[c] * omega**(-k*c) for c in range(3)), acb(0))/2
                       for k in range(3)]
        # Hermitian circulants have real eigenvalues. Taking the real part is
        # valid because this algebraic reality is proved, not inferred numerically.
        assert all(v.imag.contains(0) for v in eigenvalues)
        lambdas[n] = [v.real for v in eigenvalues]
    mu = [lambdas[25][k]**2/factorial(25) + lambdas[27][k]**2/factorial(27)
          for k in range(3)]
    assert all(x > 0 for x in mu)
    det_pi = rational(data['detPi'])
    assert (mu[0]*mu[1]*mu[2] - det_pi).contains(0)
    logdet = det_pi.log()
    z = [x.log() - logdet/3 for x in mu]
    assert sum(z, arb(0)).contains(0)
    maximum = next(k for k in range(3) if all(k == j or mu[k] > mu[j] for j in range(3)))
    minimum = next(k for k in range(3) if all(k == j or mu[k] < mu[j] for j in range(3)))
    slope = 9*z[maximum]
    assert arb('6.7280e-22') < slope < arb('6.7281e-22')

    weights = []
    for i in range(3):
        a = [sum((lambdas[25+2*j+2*i][k]**2 / factorial(25+2*j)
                  for j in range(3)), arb(0))/6 for k in range(3)]
        assert all(x > 0 for x in a)
        total = sum(a, arb(0))
        weights.append([x/total for x in a])

    def change(t):
        # detPi removes the large affine part before evaluation, leaving
        # exponents of order 1 even when t is of order 10^21.
        return 3*sum((sum((weights[i][k]*(t*z[k]).exp() for k in range(3)), arb(0)).log()
                      for i in range(3)), arb(0))

    derivative_at_zero = 3*sum((weights[i][k]*z[k] for i in range(3) for k in range(3)), arb(0))
    changes = {str(t): change(t) for t in (1, 2, 10**20, 10**21, 2*10**21, 10**22)}
    curvature = changes['2'] - 2*changes['1']
    assert arb('2.74e-44') < curvature < arb('2.75e-44')
    # These checks bracket the first increase of 0.05 once monotonicity is
    # established by positivity of L'(0) and strict convexity.
    assert arb('1.6583e-46') < derivative_at_zero < arb('1.6584e-46')
    assert arb('0.01383674') < changes[str(10**21)] < arb('0.01383675')
    assert arb('0.05573472') < changes[str(2*10**21)] < arb('0.05573473')
    lo, hi = 10**21, 2*10**21
    for _ in range(70):
        if hi - lo <= 1:
            break
        mid = (lo+hi)//2
        value = change(mid)
        if value < arb('0.05'):
            lo = mid
        elif value > arb('0.05'):
            hi = mid
        else:
            raise AssertionError('Unresolved threshold comparison')
    assert hi == lo + 1
    assert change(lo) < arb('0.05') < change(hi)
    result = {
        'schema': 'appendix-a4-spectral-certificate/1',
        'input_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
        'precision_bits': ctx.prec,
        'alpha_isolation': alpha_certificate,
        'mu_intervals': [str(x) for x in mu],
        'centred_log_eigenvalues': [str(x) for x in z],
        'maximum_eigenvalue_index': maximum,
        'relative_spread': str((mu[maximum]-mu[minimum])/mu[minimum]),
        'asymptotic_slope': str(slope),
        'derivative_at_zero': str(derivative_at_zero),
        'positive_weights': [[str(x) for x in row] for row in weights],
        'L_t_plus_1_minus_L_1': {k: str(v) for k, v in changes.items()},
        'second_difference': str(curvature),
        'first_integer_t_above_0_05': hi,
        'last_integer_t_below_0_05': lo,
        'threshold_endpoint_values': [str(change(lo)), str(change(hi))],
        'assertions': {
            'positive_eigenvalues_and_weights': True,
            'determinant_consistency': True,
            'initial_derivative_positive': True,
            'curvature_agrees_with_rational_certificate': True,
            'change_below_0_05_at_10_power_21': True,
            'change_above_0_05_at_2_times_10_power_21': True,
            'threshold_bracket_resolved': True,
        },
        'scope': 'Rigorous evaluation of the exact finite spectral formula; convexity proves the extension is increasing for t >= 0.'
    }
    (HERE/'a4_spectral_certificate.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('alpha_isolation','positive_weights','mu_intervals')}, indent=2))


if __name__ == '__main__':
    main()
