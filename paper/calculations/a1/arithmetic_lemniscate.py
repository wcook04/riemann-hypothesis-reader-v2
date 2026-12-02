#!/usr/bin/env python3
"""Exact lemniscate derivatives, forced-factor census, and the A_2001 cofactor.

Run: python arithmetic_lemniscate.py --limit 6001 --output-prefix arithmetic_lemniscate
Requires python-flint. All coefficients, divisions and valuations are exact.
The recurrence follows from D^2(Y x^k) = Y[k(k-1)x^(k-2)-(k+2)(k+3)x^(k+2)].
It evolves the absolute coefficients of D^(4j+1)x/Y at y=x^4; their signs
alternate, so the three terms in the four-derivative recurrence add in magnitude.
"""
import argparse, csv, hashlib, json, math, sys, time
from pathlib import Path
from flint import fmpz

sys.set_int_max_str_digits(0)

def primes_upto(n):
    sieve = bytearray(b'\x01') * (n + 1)
    sieve[:2] = b'\x00\x00'
    for p in range(2, math.isqrt(n) + 1):
        if sieve[p]:
            sieve[p*p::p] = b'\x00' * ((n - p*p)//p + 1)
    return [i for i, bit in enumerate(sieve) if bit]

def derivatives(limit):
    u = [fmpz(1)]
    # If P_j(x)=D^(4j+1)x/Y, its x^(4k) coefficient has sign (-1)^(j-k).
    factors = [( (4*k+1)*(4*k+2)*(4*k+3)*(4*k+4),
                  (4*k+1)*((4*k+2)**2*(4*k+3)+(4*k)**2*(4*k-1)),
                  (4*k+1)*(4*k)*(4*k-1)*(4*k-2)) for k in range((limit-1)//4+2)]
    for j in range((limit-1)//4+1):
        yield 4*j+1, (-1 if j%2 else 1)*u[0]
        if 4*j+1 == limit: break
        v=[]
        for k in range(len(u)+1):
            a,b,c = factors[k]
            total = fmpz(0)
            if k+1<len(u): total += a*u[k+1]
            if k<len(u): total += b*u[k]
            if k: total += c*u[k-1]
            v.append(total)
        u=v

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--limit',type=int,default=6001)
    ap.add_argument('--output-prefix',default='arithmetic_lemniscate');args=ap.parse_args()
    if args.limit%4!=1 or args.limit<2001: raise ValueError('limit must be 1 mod 4 and at least 2001')
    start=time.monotonic();primes=primes_upto(args.limit);inert=[p for p in primes if p%4==3]
    powers={p:(0,fmpz(1)) for p in inert};pairs=equal=0;exceptions=[];bad=[];examples={}
    A2001=None;A17=None
    for n,A in derivatives(args.limit):
        if n==17:A17=A
        if n==2001:A2001=A
        for p in inert:
            if p>n:break
            e=n*p//(p*p-1);prev,pe=powers[p]
            pe*=fmpz(p)**(e-prev);powers[p]=(e,pe)
            q,r=divmod(abs(A),pe)
            if r:bad.append({'n':n,'p':p,'predicted':e});continue
            actual=e
            while q%p==0:
                actual+=1;q//=p
            pairs+=1
            if actual==e:equal+=1
            else:exceptions.append({'n':n,'p':p,'forced':e,'actual':actual,'excess':actual-e})
        if n in [1,5,9,13,17,101,201,501,1001,2001,6001]:
            examples[str(n)]={'digits':len(str(abs(A))),'sha256_decimal':hashlib.sha256(str(A).encode()).hexdigest()}
        if n%1000==1:print(f'finished n={n}; pairs={pairs}; excess_cases={len(exceptions)}; elapsed={time.monotonic()-start:.2f}s',flush=True)
    assert not bad
    assert str(A17)=='21224560896'
    forced=fmpz(2)**1000
    factor_rows=[]
    for p in inert:
        if p>2001:break
        e=2001*p//(p*p-1);forced*=fmpz(p)**e;factor_rows.append([p,e])
    C,r=divmod(A2001,forced);assert r==0
    v8101=0;remaining=C
    while remaining%8101==0:v8101+=1;remaining//=8101
    prefix=Path(args.output_prefix)
    prefix.with_name(prefix.name+'_A2001.txt').write_text(str(A2001)+'\n')
    prefix.with_name(prefix.name+'_C2001.txt').write_text(str(C)+'\n')
    prefix.with_name(prefix.name+'_C2001_after_8101.txt').write_text(str(remaining)+'\n')
    with prefix.with_name(prefix.name+'_excess_cases.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['n','p','forced','actual','excess']);w.writeheader();w.writerows(exceptions)
    byprime={}
    for row in exceptions:
        byprime.setdefault(str(row['p']),{'cases':0,'max_excess':0})
        byprime[str(row['p'])]['cases']+=1
        byprime[str(row['p'])]['max_excess']=max(byprime[str(row['p'])]['max_excess'],row['excess'])
    result={'scope':{'n':'n=1 mod 4, 1 <= n <= limit','limit':args.limit,'p':'prime p=3 mod 4, p <= n'},
      'pairs':pairs,'equal':equal,'excess_cases':len(exceptions),'attainment_percent':100*equal/pairs,
      'violations':bad,'excess_by_prime':byprime,'examples':examples,'A17_factorization':[[2,8],[3,6],[7,2],[11,1],[211,1]],
      'A2001':{'digits':len(str(A2001)),'forced_inert_primes':len(factor_rows),'forced_factorization':[[2,1000]]+factor_rows,
               'cofactor_digits':len(str(C)),'cofactor_mod4':int(C%4),'v8101':v8101,'after_8101_digits':len(str(remaining)),
               'after_8101_mod4':int(remaining%4),'after_8101_sha256':hashlib.sha256(str(remaining).encode()).hexdigest()},
      'elapsed_seconds':time.monotonic()-start,'exact_arithmetic':'FLINT fmpz integers; every forced factor checked by exact division'}
    prefix.with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['examples','excess_by_prime','A2001']},indent=2))
    print('A2001 cofactor digits:',len(str(C)),'; after 8101:',len(str(remaining)),'; mod4:',remaining%4)

if __name__=='__main__':main()
