#!/usr/bin/env python3
"""Replay both finite interval certificates and print their measured coverage."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
Q = 18480
CONDUCTORS = tuple(f for f in range(1, Q + 1) if Q % f == 0 and f % 4 != 2)


def read(path):
    return json.loads(path.read_bytes())


def verify_inputs():
    manifest = read(HERE / 'inputs.json')
    for name, digest in manifest['sha256'].items():
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'Input checksum failed for {name}')
    return len(manifest['sha256'])


def run(script, *args):
    print('Running', script.name, flush=True, file=sys.stderr)
    command = [sys.executable, '-B', str(script), *map(str, args)]
    subprocess.run(command, check=True, stdout=subprocess.DEVNULL)


def run_checks(work, args):
    n = work / 'numerical'
    shutil.copytree(HERE / 'numerical', n, ignore=shutil.ignore_patterns('__pycache__'))
    start = time.monotonic()
    if args.regenerate:
        shutil.rmtree(n / 'constant_certificate')
        shutil.rmtree(n / 'theta_family')
        run(n / 'certify_constant.py', '--output', n / 'constant_certificate')
        # The summary's elapsed time changes; every dependent artifact uses this new digest.
        shutil.copyfile(n / 'constant_certificate' / 'summary.json', n / 'constant_input.json')
        run(n / 'independent_checks.py')
        run(n / 'dense_remainder.py', '--constant', n / 'constant_input.json',
            '--output', n / 'dense_remainder.output.json')
        run(n / 'run_theta_family.py', '--workers', args.workers,
            '--output-directory', n / 'theta_family')
    run(n / 'verify_constant_ledger.py')
    run(n / 'continuous_remainder_bound.py')
    run(n / 'replay_theta_family.py', '--directory', n / 'theta_family',
        '--output', work / 'contours.json')

    c = read(n / 'verify_constant_ledger.output.json')
    g = read(n / 'dense_remainder.output.json')
    h = read(n / 'continuous_remainder_bound.output.json')
    t = read(work / 'contours.json')
    if not (c['passed'] and h['certified_intervals'] == 4503
            and t['full_family'] and t['all_zero_counts_zero']):
        raise ValueError('Incomplete centring, finite-range or twist verification')
    if args.regenerate:
        published = read(HERE / 'numerical' / 'dense_remainder.output.json')
        for key in ['progression_primes_sha256_uint64_le', 'inert_primes_sha256_uint64_le']:
            if g[key] != published[key]:
                raise ValueError(f'Regenerated sieve stream disagrees at {key}')

    report = {
        'regenerated_inputs': args.regenerate,
        'centering_characters': c['characters_exactly_covered'],
        'nonzero_value_enclosures': c['nonzero_L_balls_checked'],
        'inducing_conductors': t['primitive_conductors'],
        'characters': t['characters'],
        'conjugation_orbits': t['orbits'],
        'contour_segments': t['segments_rechecked'],
        'all_winding_numbers_zero': t['all_zero_counts_zero'],
        'cutoffs': g['cutoffs'],
        'covered_intervals': h['certified_intervals'],
        'strict_remainder_bound': h['strict_rational_bound'],
        'largest_interval_envelope': h['largest_interval_envelope'],
        'range': [g['rows'][0]['y'], g['maximum']],
        'python_flint': t['python_flint'], 'flint': t['FLINT']
    }
    if args.independent:
        # The independent checker compares its circle samples with the deposited balls.
        files = HERE / 'independent'
        def check_conductor(f):
            run(files / 'indep_zero_free.py', '--outdir', work / 'boxes', '--f', str(f))
            run(files / 'indep_rootnumber_check.py', '--out', work / 'roots', '--f', str(f))

        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            list(pool.map(check_conductor, reversed(CONDUCTORS)))
        boxes = [read(work / 'boxes' / f'indep_{f:05}.json') for f in CONDUCTORS]
        roots = [read(work / 'roots' / f'eps_{f:05}.json') for f in CONDUCTORS]
        if not all(b['all_zero_free'] and b['all_overlap_with_return07']
                   and b['orbits_checked'] == b['orbits'] for b in boxes):
            raise ValueError('Independent box or circle-value check failed')
        if not (sum(b['orbits_checked'] for b in boxes) == 1952 and
                sum(r['checked'] for r in roots) == 3840 and
                all(r['max_eps_error_bound'] < 3e-8 for r in roots)):
            raise ValueError('Independent orbit or root-number coverage failed')
        report.update(
            independent_boxes=sum(o['boxes'] for b in boxes for o in b['orbits_detail']),
            root_numbers=sum(r['checked'] for r in roots),
            largest_root_number_error_bound=max(r['max_eps_error_bound'] for r in roots)
        )
    report['seconds'] = round(time.monotonic() - start, 2)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--regenerate', action='store_true',
                        help='recompute the constant, dense sieve, and theta samples before replay')
    parser.add_argument('--workers', type=int, default=2,
                        help='parallel conductor computations during regeneration or independent checks (default 2)')
    parser.add_argument('--independent', action='store_true',
                        help='add the independent 64-point rectangle and root-number checks (slow)')
    parser.add_argument('--output', type=Path, help='save the JSON summary here')
    args = parser.parse_args()
    if sys.flags.optimize or os.environ.get('PYTHONOPTIMIZE'):
        parser.error('the certificate programs require assertions enabled')
    if args.workers < 1:
        parser.error('--workers must be a positive integer')
    checked = verify_inputs()
    with tempfile.TemporaryDirectory(prefix='rh-v2-certificates-') as directory:
        report = run_checks(Path(directory), args)
    report['input_hashes_checked'] = checked
    output = json.dumps(report, indent=2) + '\n'
    if args.output:
        args.output.write_text(output)
    print(output, end='')


if __name__ == '__main__':
    main()
