#!/usr/bin/env python3
"""Reconstruct A_2001 and check exact certificates for the residual question.

Positive certificate: any nontrivial divisor congruent to 3 modulo 4.
Negative certificate: an integer x with x^2+1 divisible by the residual.
The default command reconstructs the residual and records its Fermat
compositeness witness; it does not settle its splitting types.
"""
import argparse
from hashlib import sha256
import json
from math import gcd, isqrt
from pathlib import Path
import sys
from flint import fmpz

sys.set_int_max_str_digits(0)


def primes_upto(N):
    ps=bytearray(b'\x01')*(N+1);ps[0:2]=b'\x00\x00'
    for p in range(2,isqrt(N)+1):
        if ps[p]:ps[p*p::p]=b'\x00'*((N-p*p)//p+1)
    return [p for p in range(N+1) if ps[p]]


def lemniscate_derivative(n):
    assert n%4==1
    u=[fmpz(1)]
    factors=[((4*k+1)*(4*k+2)*(4*k+3)*(4*k+4),
              (4*k+1)*((4*k+2)**2*(4*k+3)+(4*k)**2*(4*k-1)),
              (4*k+1)*(4*k)*(4*k-1)*(4*k-2)) for k in range((n-1)//4+2)]
    for j in range((n-1)//4):
        v=[]
        for k in range(len(u)+1):
            a,b,c=factors[k]
            v.append((a*u[k+1] if k+1<len(u) else fmpz(0))+
                     (b*u[k] if k<len(u) else fmpz(0))+(c*u[k-1] if k else fmpz(0)))
        u=v
    return int(u[0])*(-1 if ((n-1)//4)%2 else 1)


def validate_certificate(n,cert):
    if cert['kind']=='inert_divisor':
        d=int(cert['divisor'])
        assert 1<d<=n and n%d==0 and d%4==3
        return dict(settled=True,inert_prime_divides=True,reason='A divisor congruent to 3 modulo 4 has an inert prime divisor.')
    if cert['kind']=='sqrt_minus_one':
        x=int(cert['root'])
        assert n>1 and n%2 and (x*x+1)%n==0
        return dict(settled=True,inert_prime_divides=False,reason='A square root of minus one modulo an odd integer excludes every prime divisor congruent to 3 modulo 4.')
    raise ValueError('Unknown certificate kind')


def trial_prime(n):
    return n>=2 and all(n%d for d in range(2,isqrt(n)+1))


def lucas_prime_certificate(p, factors):
    """Full-factorisation Lucas criterion; small q are proved by trial division."""
    product=1
    for q,e in factors:
        assert trial_prime(q)
        product*=q**e
    assert product==p-1
    for a in range(2,100):
        if pow(a,p-1,p)==1 and all(gcd(pow(a,(p-1)//q,p)-1,p)==1 for q,e in factors):
            return dict(prime=str(p),p_minus_one_factorisation=factors,base=a,
                        fermat_residue=1,proper_order_gcds=[dict(q=q,gcd=1) for q,e in factors],
                        criterion='Lucas primality criterion with the complete factorisation of p-1; each q checked by exact trial division.')
    raise ValueError('No common witness found')


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--certificate');args=ap.parse_args()
    # Check both certificate routes and reject false witnesses.
    assert validate_certificate(21,dict(kind='inert_divisor',divisor='3'))['inert_prime_divides']
    assert not validate_certificate(65,dict(kind='sqrt_minus_one',root='8'))['inert_prime_divides']
    for n,cert in [(65,dict(kind='inert_divisor',divisor='3')),(21,dict(kind='sqrt_minus_one',root='8'))]:
        try:validate_certificate(n,cert)
        except AssertionError:pass
        else:raise AssertionError('False certificate accepted')
    a=lemniscate_derivative(2001)
    assert lemniscate_derivative(17)==21224560896
    forced=2**1000
    assert a%forced==0 and (a//forced)%2
    exact=[]
    for p in primes_upto(2001):
        if p%4!=3:continue
        e=2001*p//(p*p-1);power=p**e
        assert a%power==0 and (a//power)%p!=0
        forced*=power;exact.append([p,e])
    assert a%forced==0
    cofactor=a//forced
    assert trial_prime(8101)
    assert cofactor%8101==0 and (cofactor//8101)%8101
    residual=cofactor//8101
    s=Path('C2001_residual.txt').read_text().strip()
    assert residual==int(s)
    r=pow(2,residual-1,residual)
    assert gcd(2,residual)==1 and r!=1
    Path('C2001_fermat_base2_residue.txt').write_text(str(r)+'\n')
    split=491594075114633
    assert residual%split==0 and residual%(split*split)
    primality=lucas_prime_certificate(split,[[2,3],[7,1],[83,1],[49613,1],[2131793,1]])
    after=residual//split
    assert str(after)==Path('C2001_residual_after_split15.txt').read_text().strip()
    after_r=pow(2,after-1,after)
    assert after_r!=1
    Path('C2001_after_split15_fermat_base2_residue.txt').write_text(str(after_r)+'\n')
    split_cert=dict(primality=primality,mod4=split%4,exponent=1,
                    quotient_file='C2001_residual_after_split15.txt',quotient_digits=len(str(after)),
                    quotient_decimal_sha256=sha256(str(after).encode()).hexdigest(),
                    quotient_composite_base2_fermat_residue_file='C2001_after_split15_fermat_base2_residue.txt')
    Path('C2001_split_factor_certificate.json').write_text(json.dumps(split_cert,indent=2)+'\n')
    out=dict(A2001_digits=len(str(a)), v2_A2001=1000, forced_inert_primes=len(exact),
             exact_valuations=exact,C2001_digits=len(str(cofactor)),v8101=1,
             residual_digits=len(s),residual_mod4=residual%4,
             residual_decimal_sha256=sha256(s.encode()).hexdigest(),
             reconstruction_verified=True,
             new_split_factor=split_cert, remaining_residual_mod4=after%4,
             compositeness=dict(base=2,residue_file='C2001_fermat_base2_residue.txt',
                                residue_decimal_sha256=sha256(str(r).encode()).hexdigest(),
                                coprime_base=True,pow_residue_is_one=False),
             certificate_input='C2001_residual_after_split15.txt',
             certificate=validate_certificate(after,json.loads(Path(args.certificate).read_text())) if args.certificate else
                         dict(settled=False,inert_prime_divides=None))
    Path('cofactor_certificates.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='exact_valuations'},indent=2))


if __name__=='__main__':main()
