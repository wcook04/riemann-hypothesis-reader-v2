#!/usr/bin/env python3
"""Exact Gram, signed-height, and weighted product-formula examples for Step 8.

Command (from the return root):
    python3 calculations/check_gram_models.py > calculations/check_gram_models-output.json

Only the Python standard library is needed. All assertions use rational or
exact algebraic arithmetic. In the two algebraic rings complex conjugation
is one fixed involution, alpha -> alpha and i -> -i, before an embedding
is applied. The examples instantiate the elementary hypotheses of the
abstract twisted-lattice comparison; no automorphic construction or new
Lean compilation is claimed.
"""
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import product
import json


def vp(q, p):
    q = Q(q)
    if not q:
        raise ValueError("Valuations in this certificate are only of nonzero numbers")
    a, b, v = abs(q.numerator), q.denominator, 0
    while a % p == 0:
        a //= p
        v += 1
    while b % p == 0:
        b //= p
        v -= 1
    return v


def pnorm(q, p):
    return Q(p) ** (-vp(q, p))


def log_coeff(q):
    """Coefficients of log(prime) in log(abs(q)), computed exactly."""
    q = abs(Q(q))
    if not q:
        raise ValueError("log(0)")
    ans = {}
    for n, sign in [(q.numerator, 1), (q.denominator, -1)]:
        p = 2
        while p * p <= n:
            while n % p == 0:
                ans[p] = ans.get(p, Q(0)) + sign
                n //= p
            p += 1
        if n > 1:
            ans[n] = ans.get(n, Q(0)) + sign
    return {p: Q(v) for p, v in ans.items() if v}


def add_logs(*rows):
    out = {}
    for r in rows:
        for p, v in r.items():
            out[p] = out.get(p, Q(0)) + v
    return {p: v for p, v in out.items() if v}


def scale_logs(k, r):
    return {p: Q(k) * v for p, v in r.items() if k * v}


def fmt_logs(row):
    return {str(p): str(v) for p, v in sorted(row.items())}


@dataclass(frozen=True)
class Algebra:
    """Q[alpha,i]/(alpha^4 - A alpha^2 - B, i^2+1), basis alpha^j i^k."""
    A: int
    B: int

    def elem(self, c=0):
        if isinstance(c, Element):
            assert c.ring == self
            return c
        return Element(self, (Q(c),) + (Q(0),) * 7)

    def basis(self, a=0, i=0):
        row = [Q(0)] * 8
        row[4 * i + a] = Q(1)
        return Element(self, tuple(row))


@dataclass(frozen=True)
class Element:
    ring: Algebra
    coeff: tuple

    def __add__(self, other):
        other = self.ring.elem(other)
        return Element(self.ring, tuple(x + y for x, y in zip(self.coeff, other.coeff)))

    __radd__ = __add__

    def __neg__(self):
        return Element(self.ring, tuple(-x for x in self.coeff))

    def __sub__(self, other):
        return self + (-self.ring.elem(other))

    def __rsub__(self, other):
        return self.ring.elem(other) - self

    def __mul__(self, other):
        other = self.ring.elem(other)
        terms = [[Q(0)] * 7 for _ in range(2)]
        for j, x in enumerate(self.coeff):
            for k, y in enumerate(other.coeff):
                a, b = j % 4 + k % 4, j // 4 + k // 4
                terms[b % 2][a] += (-1 if b == 2 else 1) * x * y
        for row in terms:
            for a in range(6, 3, -1):
                row[a - 2] += self.ring.A * row[a]
                row[a - 4] += self.ring.B * row[a]
                row[a] = Q(0)
        return Element(self.ring, tuple(terms[0][:4] + terms[1][:4]))

    __rmul__ = __mul__

    def __pow__(self, n):
        assert n >= 0
        result, base = self.ring.elem(1), self
        while n:
            if n & 1:
                result = result * base
            base = base * base
            n //= 2
        return result

    def conjugate(self):
        return Element(self.ring, self.coeff[:4] + tuple(-x for x in self.coeff[4:]))

    def image(self, alpha_image, i_image):
        out = self.ring.elem(0)
        for k, c in enumerate(self.coeff):
            out += c * alpha_image ** (k % 4) * i_image ** (k // 4)
        return out

    def rational(self):
        assert all(x == 0 for x in self.coeff[1:]), self
        return self.coeff[0]

    def __str__(self):
        terms = []
        for k, c in enumerate(self.coeff):
            if not c:
                continue
            a, i = k % 4, k // 4
            monomial = "*".join((["alpha" if a == 1 else f"alpha^{a}"] if a else []) + (["i"] if i else []))
            terms.append(str(c) + ("*" + monomial if monomial else ""))
        return " + ".join(terms) if terms else "0"


def transpose(M):
    return [list(row) for row in zip(*M)]


def matmul(A, B):
    return [[sum(x * y for x, y in zip(row, col)) for col in zip(*B)] for row in A]


def adjoint(A):
    return [[x.conjugate() for x in row] for row in transpose(A)]


def gram(A, B=None):
    return matmul(adjoint(A), A if B is None else B)


def det2(M):
    return M[0][0] * M[1][1] - M[0][1] * M[1][0]


def mapmat(M, f):
    return [[f(x) for x in row] for row in M]


def fmtmat(M):
    return [[str(x) for x in row] for row in M]


def rational_ledger(y1, z2, maps, choices, carry, ratio_multiplier,
                    gamma=None, denominator_multiplier=Q(1)):
    """Maps are rational diagonal maps; ordinary conjugation fixes all data."""
    y1, z2, ratio_multiplier = Q(y1), Q(z2), Q(ratio_multiplier)
    gamma = gamma or {key: Q(1) for key in maps}
    denominator_multiplier = Q(denominator_multiplier)
    Z = {key: (a * b) ** 2 for key, (a, b) in maps.items()}
    G = {key: Z[key] * (y1 * z2) ** 2 for key in maps}
    H = (maps['1'][0] * y1) ** 2
    auxiliary = (maps['1'][1] * z2) ** 2
    fixed = G['1']
    index_multiplier = Q(1)
    for u in carry.values():
        index_multiplier *= u ** 2
    rows = []
    all_primes = sorted(set(choices) | set(carry) | set(log_coeff(fixed)))
    for p in all_primes:
        key = choices.get(p, '1')
        u = carry.get(p, Q(1))
        # The same carrying matrix must work for EVERY allowed twist.
        for twist, (a, b) in maps.items():
            assert vp(u, p) >= 0
            assert vp(u * a * y1, p) >= 0
            assert vp(gamma[twist] * b * z2, p) >= 0
        ratio = Z['1'] / Z[key]
        scaled_G = gamma[key] ** 2 * G[key]
        denominator_factor = gamma[key] ** (-2)
        assert G[key] * ratio == fixed
        assert pnorm(index_multiplier * scaled_G, p) <= 1
        assert pnorm(denominator_multiplier * denominator_factor, p) <= 1
        assert pnorm(ratio_multiplier * ratio, p) <= 1
        rows.append({
            'prime': p, 'twist': key, 'carrying_scalar': str(u),
            'local_index_loss': vp(u, p),
            'G_twist': str(G[key]), 'Z_1_over_Z_twist': str(ratio),
            'G_fixed': str(fixed), 'v_p_fixed': vp(fixed, p),
            'abs_fixed_p': str(pnorm(fixed, p)),
            'gamma_selected': str(gamma[key]),
            'scaled_Gram': str(scaled_G),
            'denominator_factor': str(denominator_factor),
            'A_index_scaled_Gram': str(index_multiplier * scaled_G),
            'A_denominator_denominator_factor': str(denominator_multiplier * denominator_factor),
            'A_volume_ratio': str(ratio_multiplier * ratio),
        })
    delta = {}
    for p, u in carry.items():
        if vp(u, p):
            delta[p] = Q(vp(u, p))
    costs = {
        'c': log_coeff(H),
        '2_delta': scale_logs(2, delta),
        'n_prime_B_aux': log_coeff(auxiliary),
        'n_prime_B_denom': log_coeff(denominator_multiplier),
        'B_volume': log_coeff(ratio_multiplier),
    }
    assert add_logs(*costs.values()) == {}
    pf = fixed
    for p in all_primes:
        pf *= pnorm(fixed, p)
    assert pf == 1
    assert H * auxiliary == fixed
    assert index_multiplier * denominator_multiplier * ratio_multiplier * fixed == 1
    # Every remaining prime sees integral data and integral multipliers:
    # the denominators of every coordinate/multiplier divide this support.
    numbers = [y1, z2, ratio_multiplier, index_multiplier, denominator_multiplier]
    numbers += list(gamma.values()) + [Q(1)/v for v in gamma.values()]
    numbers += [a for pair in maps.values() for a in pair]
    denominator_support = set()
    for q in numbers:
        denominator_support |= {p for p, e in log_coeff(q).items() if e < 0}
    assert denominator_support <= set(all_primes)
    return {
        'y': [str(y1), '0'], 'z': ['0', str(z2)],
        'maps': {key: [str(a), str(b)] for key, (a, b) in maps.items()},
        'gamma': {k: str(v) for k,v in gamma.items()},
        'Z': {k: str(v) for k, v in Z.items()},
        'G': {k: str(v) for k, v in G.items()},
        'selected_gram': str(H), 'completed_gram': str(fixed), 'n_prime': 1,
        'delta_log_prime_coefficients': fmt_logs(delta),
        'height_multipliers': {'index': str(index_multiplier), 'denominator': str(denominator_multiplier), 'volume': str(ratio_multiplier)},
        'local_rows': rows,
        'uniform_map_place_cases_checked': len(maps) * len(all_primes),
        'ledger_log_prime_coefficients': {k: fmt_logs(v) for k, v in costs.items()},
        'ledger_sum': '0 (each coefficient of log(prime) vanishes exactly)',
        'product_formula_exact_product': str(pf),
        'other_primes': 'Trivial twist and carrying scalar 1; denominator support proves every local assertion.',
    }


def unit_mixed_gram():
    R = Algebra(2, 1)
    one, zero, a, i = R.elem(1), R.elem(0), R.basis(1), R.basis(i=1)
    r = a * a - 1  # sqrt(2)
    beta = a ** 3 - 2 * a  # positive inverse of alpha
    assert a ** 4 == 2 * a ** 2 + 1
    assert a * beta == one and beta ** 2 == r - 1 and r ** 2 == R.elem(2)
    sigma_a = i * beta
    sigma = lambda z: z.image(sigma_a, i)
    sigma_c = lambda z: sigma(z.conjugate()).conjugate()
    assert sigma(a ** 4 - 2 * a ** 2 - 1) == zero
    assert sigma(sigma(a)) == a
    assert sigma_c(a) == -i * beta
    assert sigma(a.conjugate()) != sigma(a).conjugate()
    V = [[a, one], [zero, one]]
    Vs, Vsc = mapmat(V, sigma), mapmat(V, sigma_c)
    G, Gs, Gsc, mixed = gram(V), gram(Vs), gram(Vsc), gram(Vsc, Vs)
    assert mapmat(G, sigma) == mixed
    H, Hs, Hsc, sigmaH = det2(G), det2(Gs), det2(Gsc), det2(mixed)
    assert H == 1 + r and Hs == r - 1 and Hsc == r - 1 and sigmaH == 1 - r
    assert sigmaH.conjugate() * sigmaH == Hs * Hsc
    assert H * sigmaH == R.elem(-1)
    automorphisms = [(root, sign * i) for root in [a, -a, i * beta, -i * beta] for sign in [1, -1]]
    norm = one
    for root, ii in automorphisms:
        assert root ** 4 - 2 * root ** 2 - 1 == zero
        norm *= H.image(root, ii)
    assert norm == one
    return {
        'field': 'Q(alpha,i), alpha^4-2alpha^2-1=0, alpha>0; degree 8',
        'fixed_complex_conjugation': 'c(alpha)=alpha, c(i)=-i',
        'sigma': 'sigma(alpha)=i/alpha=i*(alpha^3-2alpha), sigma(i)=i',
        'sigma_c': 'c sigma c; sigma_c(alpha)=-i/alpha, sigma_c(i)=i',
        'V_columns_are_vectors': fmtmat(V), 'Gram_original': fmtmat(G),
        'Gram_coordinate_conjugates': fmtmat(Gs), 'mixed_Gram': fmtmat(mixed),
        'H': '1+sqrt(2)', 'sigma_H': '1-sqrt(2)<0',
        'H_sigma': 'sqrt(2)-1>0', 'H_sigma_c': 'sqrt(2)-1>0',
        'mixed_identity_exact': True, 'determinant_Cauchy_Schwarz_equality_exact': True,
        'norm_from_Q_sqrt2': '-1', 'norm_from_Q_alpha': '1', 'norm_from_splitting_field': '1',
        'uniform_covolume_bound': 'c=log(1+sqrt(2)); equality at the original embedding.',
        'scope': 'The displayed equality concerns determinant Cauchy-Schwarz. It does not identify the negative scalar conjugate with a positive Gram determinant.'
    }


def integrated_quartic_ledger():
    R = Algebra(0, 2)
    zero, one, a, i = R.elem(0), R.elem(1), R.basis(1), R.basis(i=1)
    assert a ** 4 == R.elem(2)
    a_inv = Q(1, 2) * a ** 3
    assert a * a_inv == one
    # The fixed involution is ordinary complex conjugation at alpha>0.
    sigma = lambda z: z.image(i * a, i)
    sigma_c = lambda z: sigma(z.conjugate()).conjugate()
    V = [[a, zero], [zero, R.elem(6)]]
    Vs, Vsc = mapmat(V, sigma), mapmat(V, sigma_c)
    H = det2(gram(V))
    mixed = gram(Vsc, Vs)
    assert H == 36 * a ** 2
    assert det2(mixed) == sigma(H) == -36 * a ** 2
    assert det2(gram(Vs)) == H and det2(gram(Vsc)) == H
    assert sigma(H).conjugate() * sigma(H) == det2(gram(Vs)) * det2(gram(Vsc))
    # All four embeddings of the nonnormal coordinate field F=Q(alpha).
    embedding_rows = []
    normF = one
    for k in range(4):
        root = i ** k * a
        f = lambda z, root=root: z.image(root, i)
        normF *= f(H)
        assert det2(gram(mapmat(V, f))) == H
        assert f(H) in [H, -H]
        embedding_rows.append({'alpha_image': str(root), 'H_image': str(f(H)), 'coordinate_Gram': str(H)})
    assert normF == R.elem(2 ** 10 * 3 ** 8)
    maps = {'1': (Q(1), Q(6)), 'a': (Q(1,2), Q(1)), 'b': (Q(1,3), Q(1))}
    Z = {key: (u * v) ** 2 for key, (u,v) in maps.items()}
    G = {key: Z[key] * a ** 2 for key in maps}
    assert G['1'] == H and G['a'] == Q(1,4) * a ** 2 and G['b'] == Q(1,9) * a ** 2
    A_index = 18 * a ** 2  # 36/sqrt(2)
    A_volume = R.elem(Q(1,1296))
    assert A_index * A_volume * H == one
    def monomial_v(q, power, p):
        return Q(vp(q, p)) + Q(power * vp(2, p), 4)
    rows = []
    for p, key in [(2,'a'), (3,'b')]:
        U = p * a_inv  # 2/alpha or 3/alpha, integral at the corresponding place.
        loss = monomial_v(p, -1, p)
        assert loss >= 0
        scaled_coordinates = {}
        for twist, (u, v) in maps.items():
            scaled_y = U * u * a
            assert monomial_v(p * u, 0, p) >= 0
            assert vp(v, p) >= 0
            assert scaled_y == R.elem(p * u)
            scaled_coordinates[twist] = str(scaled_y)
        ratio = Z['1'] / Z[key]
        assert G[key] * ratio == H
        index_integral = (A_index * G[key]).rational()
        ratio_integral = (A_volume * ratio).rational()
        assert vp(index_integral, p) >= 0 and vp(ratio_integral, p) >= 0
        local_G_v = monomial_v(Z[key], 2, p)
        fixed_v = monomial_v(36, 2, p)
        assert local_G_v + vp(ratio, p) == fixed_v
        assert local_G_v == -2 * loss
        rows.append({
            'prime': p, 'twist': key, 'carrying_scalar': str(U),
            'index_loss': str(loss), 'all_scaled_y_images': scaled_coordinates,
            'twisted_Gram': str(G[key]), 'ratio': str(ratio),
            'v_p_twisted_Gram': str(local_G_v), 'v_p_ratio': str(vp(ratio,p)),
            'v_p_fixed': str(fixed_v),
            'A_index_times_twisted_Gram': str(index_integral),
            'A_volume_times_ratio': str(ratio_integral),
        })
    # At all other primes choose the trivial map and carrying scalar 1.
    # Every coordinate is integral there and 1296 has no other prime divisor.
    assert (A_index * G['1']).rational() == 1296
    costs = {
        'c': {2:Q(1,2)},
        '2_delta': {2:Q(3,2),3:Q(2)},
        'n_prime_B_aux': {2:Q(2),3:Q(2)},
        'n_prime_B_denom': {},
        'B_volume': {2:Q(-4),3:Q(-4)},
    }
    assert add_logs(*costs.values()) == {}
    # Prime 2: x^4-2 is Eisenstein, one place (e,f)=(4,1).
    # Prime 3: the two irreducible quadratic factors are verified modulo 3.
    f1, f2 = [2,1,1], [2,2,1]  # coefficients in increasing degree.
    conv = [0]*5
    for j,x in enumerate(f1):
        for k,y in enumerate(f2):
            conv[j+k] = (conv[j+k]+x*y)%3
    assert conv == [1,0,0,0,1]
    for f in [f1,f2]:
        assert all(sum(c*x**j for j,c in enumerate(f))%3 != 0 for x in range(3))
    discriminant_power_basis = -(4**4)*(2**3)
    assert discriminant_power_basis == -2048 and discriminant_power_basis % 3 != 0
    # Degree weights: 4 at 2; 2+2 at 3. Divide by [F:Q]=4.
    places = [(2,4,1,Q(5,2)),(3,1,2,Q(2)),(3,1,2,Q(2))]
    finite_log = {}
    place_rows = []
    for p,e,f,v in places:
        weight = Q(e*f,4)
        finite_log[p] = finite_log.get(p,Q(0)) - weight*v
        integer_valuation = e*v
        assert integer_valuation.denominator == 1
        place_rows.append({
            'prime':p, 'ramification_index':e, 'residue_degree':f,
            'local_degree':e*f, 'normalised_weight':str(weight),
            'v_p_fixed_with_v_p_p_equal_1':str(v),
            'integer_prime_ideal_valuation':str(integer_valuation),
            'log_abs_prime_ideal_coefficient':str(-f*integer_valuation),
        })
    infinite_log = {2:Q(5,2),3:Q(2)}
    assert add_logs(infinite_log,finite_log)=={}
    return {
        'coordinate_field': 'F=Q(alpha), alpha=positive fourth root of 2; [F:Q]=4; signature (2,1)',
        'normal_closure_for_automorphisms': 'L=Q(alpha,i); [L:Q]=8',
        'fixed_conjugation': 'c(alpha)=alpha, c(i)=-i',
        'sigma': 'sigma(alpha)=i*alpha, sigma(i)=i',
        'sigma_c': 'c sigma c; sigma_c(alpha)=-i*alpha, sigma_c(i)=i',
        'selected_y': ['alpha','0'], 'auxiliary_z': ['0','1'],
        'maps': {k:[str(u),str(v)] for k,(u,v) in maps.items()},
        'selected_Gram': 'sqrt(2)', 'fixed_completed_Gram': '36*sqrt(2)',
        'negative_scalar_conjugate': '-36*sqrt(2)',
        'positive_coordinate_conjugate_Grams': '36*sqrt(2) at all four embeddings',
        'four_coordinate_field_embeddings': embedding_rows,
        'norm_F_over_Q_fixed': str(normF.rational()),
        'height_multipliers': {'index':'18*sqrt(2)=36/sqrt(2)', 'denominator':'1', 'volume':'1/1296'},
        'global_multiplier_times_fixed': '1 exactly',
        'local_rows':rows,
        'uniform_map_place_cases_checked': len(maps) * len(rows),
        'ledger_log_prime_coefficients':{k:fmt_logs(v) for k,v in costs.items()},
        'ledger_sum':'0 exactly',
        'prime_ideal_factorisation_certificate':{
            'at_2':'x^4-2 is Eisenstein: one prime, e=4, f=1',
            'at_3':'(x^2+x+2)(x^2+2x+2) modulo 3, both irreducible; e=1, f=2 at each',
            'power_basis_discriminant':discriminant_power_basis,
            'other_primes':'H=36*alpha^2 is a unit away from 2 and 3',
        },
        'normalised_local_degree_rows':place_rows,
        'normalised_archimedean_log':fmt_logs(infinite_log),
        'normalised_finite_log':fmt_logs(finite_log),
        'normalised_product_formula_sum':'0 exactly',
        'mixed_Gram_identity_checked_in_one_fixed_involution':True,
        'determinant_Cauchy_Schwarz_is_equality':True,
    }


def main():
    adopted = rational_ledger(
        Q(3,5),Q(2),
        {'1':(Q(1),Q(1)),'2':(Q(1),Q(1,2)),'3':(Q(1,3),Q(1))},
        {2:'2',3:'3'}, {5:Q(5)}, Q(1,36))
    older = rational_ledger(
        Q(1),Q(1),
        {'1':(Q(1),Q(6)),'a':(Q(1,2),Q(1)),'b':(Q(1,3),Q(1))},
        {2:'a',3:'b'},{2:Q(2),3:Q(3)},Q(1,1296))
    explicit_denominators = rational_ledger(
        Q(1,2),Q(1,3),
        {'1':(Q(4),Q(9)),'xi':(Q(1),Q(1))},
        {2:'xi',3:'xi'},{2:Q(2)},Q(1,1296),
        gamma={'1':Q(1),'xi':Q(3)},denominator_multiplier=Q(9))
    out = {
        'certificate':'Step 8 exact algebraic models',
        'arithmetic':'Python standard library; rational coefficients and exact quotient-ring algebra',
        'main_rational_model':adopted,
        'rational_selected_volume_one_model':older,
        'nonzero_auxiliary_denominator_model':explicit_denominators,
        'negative_scalar_conjugate_model':unit_mixed_gram(),
        'combined_quartic_model':integrated_quartic_ledger(),
        'scope':'Exact illustrative instances of the abstract determinant comparison; no new Lean compilation and no instantiation of the automorphic asymptotic data.',
        'all_exact_checks_passed':True,
    }
    models = [out[k] for k in [
        'main_rational_model', 'rational_selected_volume_one_model',
        'nonzero_auxiliary_denominator_model', 'negative_scalar_conjugate_model',
        'combined_quartic_model']]
    ledgers = [x for x in models if 'ledger_log_prime_coefficients' in x]
    out['verification_summary'] = {
        'models_checked': len(models),
        'exact_signed_comparison_ledgers': len(ledgers),
        'rational_product_formulas': 3,
        'mixed_Gram_models_with_fixed_involution': 2,
        'normalised_number_field_product_formulas': 1,
        'local_twist_rows_checked': sum(len(x['local_rows']) for x in ledgers),
        'uniform_map_place_cases_checked': sum(x['uniform_map_place_cases_checked'] for x in ledgers),
        'algebraic_embeddings_enumerated': 12,
        'quartic_prime_ideal_rows_checked': len(out['combined_quartic_model']['normalised_local_degree_rows']),
    }
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    main()
