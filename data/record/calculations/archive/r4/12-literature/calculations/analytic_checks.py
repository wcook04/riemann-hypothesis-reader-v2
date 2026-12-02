#!/usr/bin/env python3
"""Finite diagnostics for analytic literature bridges; no numerical proof of RH."""
import json, math

def primes(n):
    a=bytearray(b'\1')*(n+1)
    a[:2]=b'\0\0'
    for p in range(2,math.isqrt(n)+1):
        if a[p]:a[p*p:n+1:p]=b'\0'*((n-p*p)//p+1)
    return [i for i in range(2,n+1) if a[i]]

def vp_factorial(n,p):
    s=0
    while n:
        n//=p;s+=n
    return s

def factor(n):
    out={}
    p=2
    while p*p<=n:
        while n%p==0:out[p]=out.get(p,0)+1;n//=p
        p+=1
    if n>1:out[n]=out.get(n,0)+1
    return out

def jacobi(a,m):
    if math.gcd(a,m)>1:return 0
    s=1
    for p,e in factor(m).items():
        if e%2 and pow(a%p,(p-1)//2,p)==p-1:s=-s
    return s

def run():
    checks=0
    for n in range(1,501):
        for p in primes(2*n):
            k=p;needed=0
            while k<=2*n:
                if k>n:needed+=1
                k*=p
            actual=vp_factorial(2*n,p)-2*vp_factorial(n,p)
            assert actual>=needed
            checks+=1
    # A unit with Jacobi value -1 witnesses each nonsquare modulus.
    moduli=0;witnesses={}
    for m in range(1,302,2):
        is_square=math.isqrt(m)**2==m
        vals={jacobi(a,m) for a in range(1,m+1) if math.gcd(a,m)==1}
        assert (-1 in vals)==(not is_square)
        if m in [9,15,25,27,45,49,75,81,125]:
            witnesses[str(m)]=next((a for a in range(1,m+1) if jacobi(a,m)==-1),None)
        moduli+=1
    product=math.prod(primes(20)[4:])
    assert product==46189 and math.comb(20,10)==4*product
    # Exact squarefree restriction of the quadratic diagonal.
    sf=[n for n in range(1,101) if all(e==1 for e in factor(n).values())]
    pairs=[(a,b) for a in sf for b in sf if math.isqrt(a*b)**2==a*b]
    assert pairs==[(n,n) for n in sf]
    return {
       'status':'pass',
       'binomial_prime_power_valuation_comparisons':checks,
       'binomial_n_range':[1,500],
       'all_range_argument':'Legendre floors are nonnegative; each prime power in (n,2n] contributes one. Dyadic telescoping gives psi(2^k)<2^(k+1) log 2, hence psi(u)<4u log 2<6u for u>1. The proof is exact; the finite comparisons are diagnostics.',
       'odd_jacobi_moduli_checked':moduli,
       'jacobi_modulus_range':[1,301],
       'jacobi_nonprincipal_witnesses':witnesses,
       'jacobi_all_range_argument':'An odd modulus is a square iff every local exponent is even. Otherwise choose one quadratic nonresidue at a prime of odd exponent and residues at all other primes, then use the Chinese remainder theorem.',
       'squarefree_indices_checked':len(sf),
       'square_product_pairs':len(pairs),
       'n10':{'prime_product':product,'central_binomial':math.comb(20,10),'cofactor':4},
       'limitations':'These checks concern the displayed elementary bridges, not the prime number theorem, literature identities as universal theorems, or a Lean kernel replay.'
    }

if __name__=='__main__':print(json.dumps(run(),indent=2,sort_keys=True))
