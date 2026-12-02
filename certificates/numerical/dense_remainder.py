#!/usr/bin/env python3
"""Exact segmented progression sieve and rigorous Arb remainder enclosures.

Run from this directory:
  python3 dense_remainder.py --constant constant_certificate/summary.json

The default grid contains every k*10^(e-2), 100 <= k <= 999,
8 <= e <= 12, together with 10^13 and 21121^3 + {-1,0,1}.
Only integer cutoffs occur. Every logarithm, reciprocal, sum, centring
subtraction and square root is evaluated with Arb interval arithmetic.
"""
import argparse
import csv
import hashlib
import json
import math
import platform
import time
from pathlib import Path

import numpy as np
import flint
from flint import arb, ctx, fmpz

Q, D, PHI = 18480, 9239, 3840


def ordinary_sieve(n):
    a = bytearray(b'\x01') * (n + 1)
    a[:2] = b'\x00\x00'
    for p in range(2, math.isqrt(n) + 1):
        if a[p]:
            lo = p*p
            a[lo:n+1:p] = b'\x00' * ((n-lo)//p + 1)
    return [p for p in range(2, n+1) if a[p]]


def decimal_string(n, places):
    s = str(abs(n)).zfill(places + 1)
    return ('-' if n < 0 else '') + s[:-places] + '.' + s[-places:]


def outward(x, places):
    scale = 10**places
    lo = int((x * scale).lower().floor().unique_fmpz())
    hi = int((x * scale).upper().ceil().unique_fmpz())
    a, b = decimal_string(lo, places), decimal_string(hi, places)
    assert arb(a) < x < arb(b)
    return a, b


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--maximum', type=int, default=10**13)
    parser.add_argument('--segment-indices', type=int, default=2**23)
    parser.add_argument('--precision', type=int, default=192)
    parser.add_argument('--constant', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=Path('dense_remainder.output.json'))
    args = parser.parse_args()
    ctx.prec = args.precision
    start = time.monotonic()
    Y = args.maximum
    certificate = json.loads(args.constant.read_text())
    assert certificate['complete'] and certificate['characters_checked'] == 3840
    assert certificate['all_denominators_certified_nonzero']
    assert certificate['all_conjugate_pairs_overlap']
    centre = arb(certificate['c_ball']['real'])
    assert centre.rad() < arb('4e-22')
    assert fmpz(D).is_prime()
    assert all(pow(p, (D-1)//2, D) == 1 for p in (2,3,5,7,11))

    cube = 21121**3
    cutoffs = sorted({k*10**(e-2) for e in range(8,13)
                      for k in range(100,1000) if k*10**(e-2) <= Y}
                     | {Y} | {cube+j for j in (-1,0,1) if cube+j <= Y})
    assert cutoffs and cutoffs[-1] == Y
    base = ordinary_sieve(math.isqrt(Y))
    assert D in base
    residues = [(p, (-pow(Q,-1,p)) % p) for p in base if Q % p]
    chi = [-1] * D
    chi[0] = 0
    for x in range(1,D):
        chi[x*x % D] = 1
    for x, v in enumerate(chi):
        assert pow(x,(D-1)//2,D) == (D-1 if v == -1 else v)
    ctable = np.array(chi,dtype=np.int8)

    # Every nonprime prime power has a prime base <= sqrt(Y).
    higher = []
    for p in base:
        cp = chi[p % D]
        if cp == 1:
            continue
        n, h = p*p, 2
        while n <= Y:
            factor = 1-cp**h
            if factor and n % Q == 1:
                higher.append((n,p,h,factor))
            n *= p
            h += 1
    higher.sort()
    assert len({n for n,_,_,_ in higher}) == len(higher)
    higher_terms = [(n, factor*arb(p).log()) for n,p,h,factor in higher]

    # This independent ordinary-integer sieve checks the start of the AP sieve.
    small_limit = 10**6
    small_expected = [p for p in ordinary_sieve(small_limit) if p % Q == 1]
    small_observed = []

    reciprocal, weighted_count = arb(0), arb(0)
    prime_hash, inert_hash = hashlib.sha256(), hashlib.sha256()
    all_count = inert_count = ci = 0
    rows = []
    last = (Y-1)//Q
    block_receipts = []
    first_inert = None

    def record(y, progression_count):
        hrec, hcount, hnumber = arb(0), arb(0), 0
        for n,w in higher_terms:
            if n <= y:
                hrec += w/n
                hcount += w
                hnumber += 1
        Psi = weighted_count+hcount
        weighted_reciprocal = reciprocal+hrec
        finite = weighted_reciprocal-Psi/y
        before = finite-arb(y).log()/PHI
        remainder = before-centre
        scaled = arb(y).sqrt()*remainder
        lo,hi = outward(remainder,24)
        slo,shi = outward(scaled,16)
        rows.append({
            'y':y, 'progression_prime_count':progression_count,
            'inert_prime_count':inert_count,'higher_prime_power_count':hnumber,
            'S_d':finite.str(45,more=True),
            'S_minus_log_over_phi':before.str(45,more=True),
            'Psi_d':Psi.str(45,more=True),
            'R_ball':remainder.str(45,more=True),
            'sqrt_y_R_ball':scaled.str(45,more=True),
            'R_lower':lo,'R_upper':hi,
            'sqrt_y_R_lower':slo,'sqrt_y_R_upper':shi,
            'certified_sign':'+' if remainder>0 else '-' if remainder<0 else 'undetermined',
        })

    for off in range(0,last+1,args.segment_indices):
        size = min(args.segment_indices,last+1-off)
        mask = bytearray(b'\x01')*size
        if off == 0:
            mask[0] = 0
        for p,r in residues:
            first = (r-off) % p
            if first < size:
                mask[first:size:p] = b'\x00'*((size-1-first)//p+1)
            if p % Q == 1:
                index = (p-1)//Q-off
                if 0 <= index < size:
                    mask[index] = 1
        indices = np.flatnonzero(np.frombuffer(mask,dtype=np.uint8))
        primes = (1+Q*(indices+off)).astype(np.uint64)
        del indices
        prime_hash.update(primes.astype('<u8',copy=False).tobytes())
        inert = primes[ctable[primes % D] == -1]
        inert_hash.update(inert.astype('<u8',copy=False).tobytes())
        if first_inert is None and len(inert):
            first_inert = int(inert[0])
        if off == 0:
            small_observed = [int(p) for p in primes[primes <= small_limit]]
            assert small_observed == small_expected
        ii = 0
        upper = 1+Q*(off+size-1)
        while ci < len(cutoffs) and (cutoffs[ci] <= upper or off+size == last+1):
            y = cutoffs[ci]
            stop = int(np.searchsorted(inert,y,side='right'))
            for v in inert[ii:stop]:
                p = int(v)
                w = 2*arb(p).log()
                reciprocal += w/p
                weighted_count += w
            inert_count += stop-ii
            ii = stop
            progression_count = all_count+int(np.searchsorted(primes,y,side='right'))
            record(y,progression_count)
            ci += 1
        for v in inert[ii:]:
            p = int(v)
            w = 2*arb(p).log()
            reciprocal += w/p
            weighted_count += w
        inert_count += len(inert)-ii
        all_count += len(primes)
        block_receipts.append({'first_index':off,'indices':size,
                               'progression_primes':len(primes),'inert_primes':len(inert),
                               'mask_sha256':hashlib.sha256(mask).hexdigest()})
        print(f'indices={off+size}/{last+1} primes={all_count} inert={inert_count} cutoffs={ci}/{len(cutoffs)} seconds={time.monotonic()-start:.1f}',flush=True)
        del mask,primes,inert
    assert ci == len(cutoffs)
    assert all_count == rows[-1]['progression_prime_count']
    assert inert_count == rows[-1]['inert_prime_count']
    assert all(r['certified_sign'] != 'undetermined' for r in rows)

    result = {
        'schema':'rubinstein-dense-remainder-certificate/1',
        'Q':Q,'d':D,'phi_Q':PHI,'maximum':Y,
        'precision_bits':ctx.prec,'python_version':platform.python_version(),
        'python_flint_version':flint.__version__,'FLINT_version':flint.__FLINT_VERSION__,
        'numpy_version':np.__version__,
        'constant_source_sha256':hashlib.sha256(args.constant.read_bytes()).hexdigest(),
        'c_ball':certificate['c_ball']['real'],
        'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'sieve_base_bound':math.isqrt(Y),'sieve_base_prime_count':len(base),
        'progression_candidate_count_including_one':last+1,
        'segment_indices':args.segment_indices,
        'progression_primes_sha256_uint64_le':prime_hash.hexdigest(),
        'inert_primes_sha256_uint64_le':inert_hash.hexdigest(),
        'small_ordinary_sieve_crosscheck':{'cutoff':small_limit,'passed':small_observed==small_expected,'progression_primes':small_observed},
        'character_table_crosscheck':{'entries':D,'method':'quadratic residues and Euler criterion','passed':True},
        'first_inert_prime':first_inert,
        'higher_prime_powers':[{'n':n,'p':p,'exponent':h,'character_weight':f} for n,p,h,f in higher],
        'grid_description':'k*10^(e-2), 100<=k<=999, 8<=e<=12; maximum; 21121^3-1,21121^3,21121^3+1; all subject to maximum',
        'cutoffs':len(rows),'positive_cutoffs':sum(r['certified_sign']=='+' for r in rows),
        'negative_cutoffs':sum(r['certified_sign']=='-' for r in rows),
        'blocks':block_receipts,'rows':rows,
        'elapsed_seconds':time.monotonic()-start,
        'scope':'Certified finite values, using the independently supplied full centring certificate. The grid does not establish an eventual bound or a bound between cutoffs.',
    }
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    csv_path = args.output.with_name('dense_remainder.csv')
    with csv_path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['y','progression_prime_count','inert_prime_count','higher_prime_power_count','R_lower','R_upper','sqrt_y_R_lower','sqrt_y_R_upper','certified_sign'],extrasaction='ignore')
        writer.writeheader();writer.writerows(rows)
    print(json.dumps({k:v for k,v in result.items() if k not in ('rows','blocks')},indent=2),flush=True)


if __name__ == '__main__':
    main()
