#!/usr/bin/env python3
"""Exact and certified checks supporting the Steps 6--8 note audit.

Command: python3 calculations/cm_gram/cm_gram_checks.py
Uses sympy for polynomial identities and python-flint for certified balls.
This checks finite examples and identities; it does not run Lean or establish
the paper's global argument. The original 6001-derivative census is not rerun.
"""
from fractions import Fraction as F
from math import comb, factorial, log
import json
import sympy as s
import flint
from flint import arb, acb_series, dirichlet_char, ctx


def vp_int(n, p):
    if not n:
        return None
    n, v = abs(int(n)), 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def vp(n, p):
    n = F(n)
    return vp_int(n.numerator, p) - vp_int(n.denominator, p)


def vf(n, p):
    ans = 0
    while n:
        n //= p
        ans += n
    return ans


def digit_sum(n, p):
    ans = 0
    while n:
        n, r = divmod(n, p)
        ans += r
    return ans


def reduced_forms(d):
    out = []
    for a in range(1, int((d / 3) ** 0.5) + 1):
        for b in range(-a, a + 1):
            if (b * b + d) % (4 * a):
                continue
            c = (b * b + d) // (4 * a)
            if a > c or ((abs(b) == a or a == c) and b < 0):
                continue
            if s.gcd(a, s.gcd(b, c)) == 1:
                out.append((a, b, c))
    return out


def main():
    result = {}
    Q, d, q = 18480, 9239, 18480 * 3**5
    inert = [p for p in s.primerange(2, 72) if s.kronecker_symbol(-d, p) == -1]
    assert inert == [19, 23, 29, 31, 41, 47, 59, 61, 67, 71]
    assert s.isprime(258721) and 258721 == 14 * Q + 1
    assert s.kronecker_symbol(-d, 258721) == -1
    assert len(reduced_forms(9239)) == 139
    result['field_checks'] = {'Q': Q, 'q': q, 'inert_primes_through_71': list(map(int, inert)),
        'class_number_9239': 139, 'partner_19_mod_q': (-19) % q,
        'partner_19_mod_Q': (-19) % Q, 'even_partner_19_squared': 19**2,
        'restricted_prime': 258721, 'restricted_partner_mod_q': (-258721) % q}
    assert result['field_checks']['partner_19_mod_q'] == 4490621
    assert result['field_checks']['restricted_partner_mod_q'] == 4231919

    x, y = s.symbols('x y')
    def deriv(poly):
        return s.rem(s.expand(y*s.diff(poly, x)-2*x**3*s.diff(poly, y)), y*y-1+x**4, y)
    z, derivatives = x, {}
    for n in range(1, 18):
        z = deriv(z)
        if n % 4 == 1:
            derivatives[n] = int(z.subs({x: 0, y: 1}))
    assert derivatives == {1: 1, 5: -12, 9: 3024, 13: -4390848, 17: 21224560896}
    assert F(derivatives[5]**2, factorial(5)) == F(6, 5)
    result['lemniscate'] = {'derivatives': derivatives,
        'prime_factors': {n: {str(p): int(v) for p, v in s.factorint(abs(a)).items()} for n, a in derivatives.items()},
        'fifth_squared_norm': '6/5', 'v3': vp(F(6, 5), 3), 'v5': vp(F(6, 5), 5),
        'oddness_counterexample': {'derivative_8_of_sl_power_8': factorial(8), 'v3': vp_int(factorial(8), 3), 'claimed_floor_without_oddness': 8*3//8}}
    census_primes = [p for p in s.primerange(3, 6002) if p % 4 == 3]
    census_population = sum(n*p//(p*p-1) > 0 for p in census_primes for n in range(1, 6002, 4))
    assert len(census_primes) == 399 and census_population == 321157
    result['lemniscate_census'] = {'nonzero_derivative_indices': 1501, 'eligible_inert_primes': 399,
        'positive_bound_pairs_recomputed': census_population,
        'attainment_count_from_supplied_round4_output_not_rerun': 320030,
        'percentage_computed_from_supplied_counts': 100*320030/census_population}
    u_param, v_param = 2*(1+y)/x**2, 4*(1+y)/x**3
    assert s.rem(s.together(v_param**2-u_param**3-4*u_param).as_numer_denom()[0], y*y-1+x**4, y) == 0
    assert s.cancel(-u_param/v_param) == -x/2
    result['lemniscate_weierstrass_parameter'] = {'curve': 'v^2=u^3+4u', 'parameter': '-u/v=-x/2',
        'invertible_integral_change_at_odd_primes': True}

    # Distinguish the index of R^m from the monomial degree in z.
    # With p=3, pi^8=3, a=pi^4 and R=z^2, [z^2] exp(aR)=a.
    actual, false_bound = F(1, 2), F(2, 2)-vf(2, 3)
    assert actual < false_bound
    result['exponential_degree_counterexample'] = {
        'p': 3, 'extension': 'pi^8=3', 'R': 'z^2', 'a': 'pi^4',
        'coefficient_z_squared': 'pi^4', 'actual_valuation': str(actual),
        'incorrect_degree_two_bound': str(false_bound),
        'correct_power_index': 1, 'correct_scalar_valuation': '1/2'}

    theta_checks = 0
    for p in [3, 5, 7, 19, 71]:
        for m in range(1, 1001):
            n = (p+1)*m
            v = vf(n, p)-m-vf(m, p)
            by_digits = F(m+digit_sum(m, p)-digit_sum(n, p), p-1)
            by_binomial = vf(m, p)+vf(n, p)-vf(m, p)-vf(p*m, p)
            assert v == by_digits == by_binomial
            theta_checks += 1
    assert [vf(n, 19)-n//20-vf(n//20, 19) for n in [20, 360, 380, 7220]] == [0, 0, 1, 20]
    result['theta_factorial_identities'] = {'checks': theta_checks, 'p19_orders': [20, 360, 380, 7220],
        'valuations': [0, 0, 1, 20], 'elliptic_floor_at_7220': 7220*19//360}

    A, eta = s.symbols('A eta')
    u = [s.Integer(0)] * 21
    for n in range(19):
        u[n+2] = s.expand(6*sum(comb(n, k)*u[k]*u[n-k] for k in range(n+1))+A*u[n]+(2 if n == 0 else 0))
    ell = [s.Integer(0)] * 21
    ell[2] = eta
    for n in range(3, 21):
        ell[n] = -u[n-2]
    T = [s.Integer(1)]
    for n in range(1, 21):
        T.append(s.expand(sum(comb(n-1, k-1)*ell[k]*T[n-k] for k in range(1, n+1))))
    residue = s.Poly(T[20], A, eta, modulus=19).as_expr()
    expected = -2*A**8-3*A**6+7*A**4-2*A**2-7
    assert s.Poly(residue-expected, A, eta, modulus=19).is_zero
    assert s.Poly(T[20]+u[18], A, eta, modulus=19).is_zero
    assert u[18] == 2*A**8+1048176*A**6+2156779008*A**4+279192489984*A**2+2111592333312
    result['theta_twentieth_derivative'] = {'u18': str(u[18]), 'theta20_mod19': str(residue),
        'eta_independent_mod19': True, 'theta20_equals_minus_u18_mod19': True}

    row_factor = factorial(4)*factorial(2)*factorial(1)*3**7
    assert row_factor == 104976
    n, J = 2001, 10
    ramp_factor = sum(F(n, 2**j)-1 for j in range(1, J+1))
    assert ramp_factor == F(2036783, 1024)
    result['gaussian_and_ramified_ramp'] = {'row_factor': row_factor, 'row_loss': '7/10',
        'norm_exponent_float_illustration': (log(row_factor)+0.7)/2,
        'ramp_at_2001_divided_by_log2': str(ramp_factor)}

    ctx.prec = 256
    chi = dirichlet_char(23, 22)
    chars = [0 if a == 0 else (1 if pow(a, 11, 23) == 1 else -1) for a in range(23)]
    assert all(chi(a) == chars[a] for a in range(23))
    assert sum(chars) == 0 and sum(a*chars[a] for a in range(23)) == -69
    L = acb_series([1, 1], prec=2).dirichlet_l(chi)
    logderiv = (L[1]/L[0]).real
    gamma_sum = sum(chars[a]*(arb(a)/23).lgamma() for a in range(1, 23))
    cs_squared = arb.pi()*(gamma_sum/3).exp()
    rhs = 2*arb.pi()**2*(arb.const_euler()-logderiv).exp()
    assert (cs_squared-rhs).contains(0) and abs(cs_squared-rhs) < arb('1e-70')
    lemniscate_period = (arb(1)/4).gamma()**2/(2*(2*arb.pi()).sqrt())
    cs4 = arb.pi().sqrt()*(arb(1)/4).gamma()/(arb(3)/4).gamma()
    assert (cs4-2*lemniscate_period).contains(0)
    result['periods'] = {'flint_version': flint.__version__, 'precision_bits': 256,
        'sum_chi23': 0, 'sum_a_chi23': -69, 'L0_exact': 3, 'Lprime_over_L_at_one': str(logderiv),
        'omega_CS_squared_gamma': str(cs_squared), 'omega_CS_squared_L': str(rhs),
        'difference': str(cs_squared-rhs), 'formal_area_constant': str(rhs/arb(23).sqrt()),
        'principal_normalised_period_squared': str(2*rhs/23),
        'lemniscate_period': str(lemniscate_period), 'omega_CS_for_chi4': str(cs4),
        'omega_CS_equals_twice_lemniscate_period': True}

    fixed = F(36, 1225)
    grams, Z = [fixed, F(9, 1225), F(4, 1225)], [F(1), F(1, 4), F(1, 9)]
    assert all(g/z == fixed for g, z in zip(grams, Z))
    cost_factors = [F(9, 25), F(25), F(4, 49), F(49), F(1, 36)]
    product = F(1)
    for term in cost_factors:
        product *= term
    assert product == 1
    pf = fixed
    for p in [2, 3, 5, 7]:
        pf *= F(p)**(-vp(fixed, p))
    assert pf == 1
    assert F(1225, 36)*fixed == 1
    result['fixed_rational_determinant'] = {'grams': list(map(str, grams)), 'operator_determinants': list(map(str, Z)),
        'fixed_untwisted_determinant': str(fixed), 'valuations': {p: vp(fixed, p) for p in [2, 3, 5, 7]},
        'five_logarithmic_cost_factors': list(map(str, cost_factors)), 'cost_product': str(product),
        'product_formula': str(pf), 'common_combined_multiplier': '1225/36'}

    rt2 = s.sqrt(2)
    quartic_fixed = 36*rt2
    assert s.simplify((rt2/4)*144-quartic_fixed) == 0
    assert s.simplify((rt2/9)*324-quartic_fixed) == 0
    assert s.simplify((18*rt2)*s.Rational(1, 1296)*quartic_fixed) == 1
    assert s.simplify(rt2 * (2**s.Rational(3, 2)*9) * 36 / 1296) == 1
    result['quartic_determinant'] = {'fixed': str(quartic_fixed), 'ratio_at_two': 144, 'ratio_at_three': 324,
        'gram_multiplier': '18*sqrt(2)', 'comparison_multiplier': '1/1296', 'combined_product': 1}

    assert 7+4*30 == 127 and 8+4*30 == 128
    assert 1+63/F(63,64) == 65
    rho = F(999, 1000)
    c43 = 1+(41+F(20,40)+F(1,1000))/rho
    assert c43 == F(42500,999) and 43-c43 == F(457,999)
    assert 1-F(4,64**2) >= rho
    assert 2+F(1,64**2) < F(5,2)
    assert F(2,40**4) < F(1,1000)
    assert 44+F(20,45) < 45
    result['constant_ledger'] = {'coarse_paper': 127, 'formal_coarsening': 128,
        'near_full_rho_at_least_63_over_64': 65,
        'intermediate_for_log_b_at_least_45_and_h_at_least_3E_plus_2I': '44+20/45<45',
        'rho_for_log_b_at_least_40': str(rho), 'refined_coefficient': str(c43),
        'gap_below_43': str(43-c43), 'limit': 42,
        'hypotheses': 'Each refinement also retains all preceding parameter, positivity, index and completion hypotheses.'}
    result['all_checks_passed'] = True
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
