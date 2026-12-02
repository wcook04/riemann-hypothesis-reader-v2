#!/usr/bin/env python3
"""Exact arithmetic examples for the Step 12 editorial calculations.

Run: python3 calculations/theorem_a_checks.py
The examples check local arithmetic and algebraic identities. They do not
instantiate all of the outline's asymptotic admissibility conditions or replay Lean.
"""
from fractions import Fraction as F
from math import gcd, factorial, floor


def vp(n, p):
    count = 0
    while n and n % p == 0:
        count += 1
        n //= p
    return count


print('THEOREM A: EXACT ARITHMETIC CHECKS')
print('Scope: local examples and algebra; no global admissibility or Lean replay.')

# The same residue model as the Step 9 prime-sum calculation.
d, Q, q, a = 7, 16, 32, 1600
phi_a, phi_b = {1, 17}, {15}
units = [t for t in range(q) if gcd(t, q) == 1]
weight = {t: 80 if t in phi_b else 20 for t in units}
p, h, tau = 3, 3, 1
assert pow(p, (d - 1) // 2, d) == d - 1  # p is inert in Q(sqrt(-7)).
partner = (-pow(p, h, q) * tau) % q
left_cost, right_cost = F(a, p ** h), F(weight[partner])
gain = left_cost - min(left_cost, right_cost)
assert partner == 5 and gain == F(1060, 27)
print(f'Local ramp: d={d}, p={p}, h={h}, a={a}, tau={tau}, partner={partner}.')
print(f'  kappa(partner)={weight[partner]}; costs={left_cost} and {right_cost}; ramp={gain}.')
matrix = ((3, 0), (1, 1))
vector = (1, 2)
product = tuple(sum(row[j] * vector[j] for j in range(2)) for row in matrix)
det = matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]
assert product == (3, 3) and det == 3
print(f'  Whole-block congruence: Uv={product}, det(U)={det}, determinant valuation=1.')

print('Ramified partner multipliers modulo Q=16:')
for e in range(7):
    multiplier = (-pow(d, e, Q)) % Q
    expected = ((1 - Q // 2) if e % 2 else -1) % Q
    assert multiplier == expected and multiplier != 1
    for t in units:
        partner = (-pow(d, e, q) * t) % q
        assert not (t in phi_a and partner in phi_a)
        assert not (t in phi_b and partner in phi_b)
    print(f'  h={e}: -d^h={multiplier} mod Q; no a/a or b/b collision.')
assert pow(2, (d - 1) // 2, d) == 1
print('  chi_7(2)=1: 2 has no nonsplit ramp.')

print('Squared-gain weights, as coefficients of log(p):')
for chi, v, allowed in [(-1, F(1), lambda e: bool(e % 2)),
                         (0, F(1, 2), lambda e: e > 0),
                         (1, F(1), lambda e: False)]:
    for e in range(1, 9):
        assert F(1 - chi ** e) == (2 * v if allowed(e) else 0)
    print(f'  chi(p)={chi}: checked positive exponents 1..8.')

print('Rounding the normalising factor (independent local model):')
rows = [(3, F(5, 3), F(1, 4)), (7, F(7, 2), F(1, 3)), (11, F(0), F(7, 5))]
c_B = F(1)
for prime, asked_gain, error in rows:
    exponent = floor(asked_gain - error)
    leftover = asked_gain - error - exponent
    assert 0 <= leftover < 1
    c_B *= F(prime) ** (-exponent)
    print(f'  p={prime}: floor(gain-error)={exponent}; residual valuation={leftover}.')
assert c_B == F(121, 1029)
print(f'  c_B={c_B}; its squared-norm factor is {c_B*c_B}.')

# A ledger with independent, exact input charges catches the sign and doubling.
m, k = F(2), F(3)
idle_size, idle_finite = map(F, (33, 6))
a_size, main, a_finite, A0, saving = map(F, (17, 14, 31, 2, 19))
h_main = m * k * (idle_size - idle_finite)
rem = a_finite - A0 * main
doubled_gain = m * (a_finite + k * idle_finite)
raw_size = m * (k * idle_size + A0 * a_size) - saving
bracket_total = m * A0 * (a_size - main) - saving
assert raw_size - doubled_gain == h_main - m * rem + bracket_total == F(149)
print('Squared-size ledger:')
print(f'  raw size={raw_size}, doubled gain={doubled_gain}, difference={raw_size-doubled_gain}.')
print(f'  h_main={h_main}, rem={rem}, level bracket={bracket_total}; h_main-m*rem+bracket=149.')

# Exact subtraction with rational symbolic-size stand-ins, not global data.
m, a, w, G0, L, delta, epsilon = map(F, (6, 1600, 73, 2200, 100, 10, 4))
logN = m*w + (m-1)*G0 - F(15, 2)*L + delta
lhs = m*(a*(w+G0)+epsilon) - a*logN
rhs = a*G0 + F(15, 2)*a*L - a*delta + m*epsilon
assert lhs == rhs == F(4704024)
assert G0 <= 23*L and m*epsilon <= a*L and delta >= 0
assert lhs <= 32*a*L
print('Level-bracket example (abstract algebraic inputs):')
print(f'  direct={lhs}; regrouped={rhs}; upper bound 32*a*L={32*a*L}.')

for prime in (3, 5, 7):
    for n in range(201):
        assert F(n, prime - 1) - vp(factorial(n), prime) >= 0
print('Exponential coefficient bound: n/(p-1)-v_p(n!) >= 0 for p=3,5,7 and n=0..200.')
print('ALL CHECKS PASSED')
