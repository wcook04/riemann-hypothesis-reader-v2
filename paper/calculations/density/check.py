"""Replay the density bound and test its decimal threshold at the printed parameters."""
import contextlib
import io
import json
import runpy
import shutil
import sys
import tempfile
from pathlib import Path

from flint import arb


def integral_bounds(d, off_diagonal, weights):
    # g(z)=sqrt(d + O*z²) is convex. Under the normalised measure
    # z^(epsilon-1) dz on each panel, Jensen gives g(mean) as a lower
    # bound. The secant through the endpoints bounds its mean from above.
    lower = upper = arb(0)
    left = d.sqrt()
    for end, mass, mean, fraction in weights:
        right = (d + off_diagonal * end**2).sqrt()
        lower += mass * (d + off_diagonal * mean**2).sqrt()
        upper += mass * (left + fraction * (right - left))
        left = right
    return lower.union(upper)


def exact_integral_ratio(cert, exponent, panels=256):
    log_x = exponent * arb(10).log()
    supply = (1 - 24 / log_x) / (cert['PHI'] * log_x)
    weights = {}
    for parity in (0, 1):
        e = cert['R'](cert['E'][parity])
        increments = []
        left = previous_mass = previous_moment = arb(0)
        for k in range(1, panels + 1):
            right = arb(k) / panels
            cumulative_mass = right**e / e
            cumulative_moment = right**(1 + e) / (1 + e)
            mass = cumulative_mass - previous_mass
            mean = (cumulative_moment - previous_moment) / mass
            fraction = (mean - left) / (right - left)
            assert 0 < fraction < 1
            increments.append((right, mass, mean, fraction))
            left, previous_mass, previous_moment = right, cumulative_mass, cumulative_moment
        weights[parity] = increments
    total = arb(0)
    for row in cert['ROWS']:
        f, j = row['M'], row['twist_parity']
        e = cert['R'](cert['E'][j])
        log_t = (log_x + arb(f).log()) / 2
        tau = 2 * (cert['C'][j] ** cert['R']('6/5') *
                   (log_t.exp() / cert['B'][j]) ** cert['R']('1/5') - cert['R']('25/4'))
        assert tau > 0
        coeffs = cert['COEFFICIENTS'][f, j]
        terms = [integral_bounds(coeffs[key] / f, coeffs['O'], weights[j])
                 for key in ('D', 'D_mu')]
        total += (row['conjugation_orbits'] * sum(terms)**2 *
                  ((2 + 2 * e) * log_t - log_x).exp() / tau)
    return total / supply


def main():
    if sys.flags.optimize:
        sys.exit('These checks require assertions enabled.')
    src = Path(__file__).resolve().parent
    deposited = json.loads((src / 'prime_bound.output.json').read_bytes())
    with tempfile.TemporaryDirectory(prefix='rh-density-') as tmp:
        work = Path(tmp)
        for name in ('certify_prime_bound.py', 'check_conductor_counts.py'):
            shutil.copyfile(src / name, work / name)
        with contextlib.redirect_stdout(io.StringIO()):
            cert = runpy.run_path(str(work / 'certify_prime_bound.py'))
            runpy.run_path(str(work / 'check_conductor_counts.py'))
        output = json.loads((work / 'prime_bound.output.json').read_bytes())
        for k in ('source_sha256', 'coefficients', 'orbits_by_twist_parity'):
            if output[k] != deposited[k]:
                raise ValueError(f'Replay disagrees with deposited {k}')
        if (src / 'conductor_parity_orbits.json').read_bytes() != (work / 'conductor_parity_orbits.json').read_bytes():
            raise ValueError('Conductor and parity counts disagree')
        # The prime-supply lower bound is nonpositive for log(X) <= 24.
        # At larger X all detector denominators must be positive before summation.
        successes = []
        for n in range(11, 205):
            x = arb(10) ** n
            def threshold(row):
                parity = row['twist_parity']
                scale = (row['M'] * x).sqrt()
                c = cert['C'][parity] ** cert['R']('6/5')
                b = (scale / cert['B'][parity]) ** cert['R']('1/5')
                return 2 * (c * b - cert['R']('25/4'))

            if any(threshold(row) <= 0 for row in cert['ROWS']):
                continue
            trial = cert['evaluate'](n)
            ratio = arb(trial['bad_to_supply'])
            if ratio < 1:
                successes.append(n)
            elif not ratio > 1:
                raise ValueError(f'Ratio comparison undecided at exponent {n}')
        assert successes == [204]
        assert arb(cert['PASS']['prime_supply_div_X']) > cert['R']('0.000000526073415147723')
        assert arb(cert['PASS']['bad_count_div_X']) < cert['R']('0.000000459297188913177')
        assert arb(cert['PASS']['bad_to_supply']) < cert['R']('0.87306671595296')
        assert arb(cert['FAIL']['bad_to_supply']) > cert['R']('1.0758')
        ratio = exact_integral_ratio(cert, 203)
        assert cert['R']('1.056') < ratio < cert['R']('1.061')
        print('At exponent 203 the exact-integral ratio is enclosed by',
              ratio.lower().str(20), 'and', ratio.upper().str(20))
        print('124 conductor/parity cells, 3840 characters, 1952 conjugation orbits.')
        print('With the printed chord bound, e0 = 1/134 and e1 = 1/140, the first successful decimal exponent is 204.')
        print('At X = 10^204 the ratio of the bad count bound to prime supply is below 0.87306671595296.')


if __name__ == '__main__':
    main()
