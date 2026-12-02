#!/usr/bin/env python3
"""Exact independent checks of the unit-residue theta valuation corollary.

Run beside this file:
    python3 theta_unit_residue_check.py > theta_unit_residue_check.output.json

Python standard library only. The derivative generator uses the differential
equations of the CM -7 model; it never calls the proposed valuation formula.
The source model and its paper normalisation are derived in the supplied
round-4 notes/audit-cm7-model.md, summarised in theta-unit-residue-proof.md.
"""
from math import comb, isqrt
from hashlib import sha256
import csv
import json
from pathlib import Path


def primes_to(limit):
    return [n for n in range(2, limit + 1)
            if all(n % d for d in range(2, isqrt(n) + 1))]


def vp(n, p):
    n = abs(n)
    if not n:
        return None
    result = 0
    while n % p == 0:
        result += 1
        n //= p
    return result


def factorial_valuation(n, p):
    result = 0
    while n:
        n //= p
        result += n
    return result


def cm7_derivatives(max_n):
    # V''=6V^2+21V+14; (log Theta)''=-2-V.
    # U_n=V^(n)(0), L_n=(log Theta)^(n)(0), T_n=Theta^(n)(0).
    U, L, T = [[0]*(max_n + 1) for _ in range(3)]
    for n in range(0, max_n - 1, 2):
        U[n + 2] = 6*sum(comb(n,k)*U[k]*U[n-k]
                         for k in range(0,n+1,2)) + 21*U[n]
        if n == 0:
            U[n + 2] += 14
    L[2] = -2
    for n in range(4,max_n + 1,2):
        L[n] = -U[n-2]
    T[0] = 1
    for n in range(2,max_n + 1,2):
        T[n] = sum(comb(n-1,k-1)*L[k]*T[n-k]
                   for k in range(2,n+1,2))
    return T


def main():
    max_n = 600
    T = cm7_derivatives(max_n)
    assert [T[n] for n in range(0,18,2)] == [1,-2,-2,6,14,630,-1218,4326,127470]
    inert = [p for p in primes_to(71) if p != 7 and pow(p,3,7) == 6]
    rows, summaries = [], []
    for p in inert:
        base_units = [r for r in range(p) if vp(T[r],p) == 0]
        assert all(r % 2 == 0 for r in base_units)
        count = new_count = 0
        for r in base_units:
            for m in range(1,(max_n-r)//(p+1)+1):
                n = m*(p+1)+r
                measured = vp(T[n],p)
                predicted = factorial_valuation(n,p)-m-factorial_valuation(m,p)
                assert measured == predicted, (p,m,r,n,measured,predicted)
                rows.append({'p':p,'m':m,'r':r,'n':n,'measured':measured,'predicted':predicted})
                count += 1
                new_count += (r != 0)
        summaries.append({'p':p,'base_unit_residues':base_units,'checks':count,
                          'checks_beyond_multiples_of_p_plus_one':new_count})
    path = Path(__file__).with_name('theta_unit_residue_check.rows.csv')
    with path.open('w',newline='') as file:
        writer = csv.DictWriter(file,fieldnames=['p','m','r','n','measured','predicted'])
        writer.writeheader()
        writer.writerows(rows)
    proof_cases = []
    for p in [3,5,13,19,71]:
        for m in [0,1,p-1,p,p+1,p*p]:
            n=m*(p+1)
            val=factorial_valuation(n,p)-m-factorial_valuation(m,p)
            bval=factorial_valuation(n,p)-factorial_valuation(m,p)-factorial_valuation(p*m,p)
            assert val == factorial_valuation(m,p)+bval
            assert (val == 0) == (m<p)
            proof_cases.append({'p':p,'m':m,'valuation':val,'binomial_valuation':bval})
    print(json.dumps({'model':'CM discriminant -7; normalized theta after the p-unit argument scale 7^(1/4)',
                      'model_equations':{"V":"V''=6V^2+21V+14, V(0)=V'(0)=0",
                                         'Theta':"(log Theta)''=-2-V, Theta(0)=1, Theta'(0)=0"},
                      'max_derivative_order':max_n,'inert_primes':inert,
                      'nontrivial_progression_checks':len(rows),
                      'checks_beyond_multiples_of_p_plus_one':sum(r['r']!=0 for r in rows),
                      'failed_checks':0,'summaries':summaries,
                      'binomial_identity_checks':proof_cases,
                      'rows_file':path.name,'rows_sha256':sha256(path.read_bytes()).hexdigest(),
                      'scope':'Finite exact recurrence checks; the general corollary is proved separately from the canonical normal form. No new Lean compilation is claimed.'},
                     indent=2))


if __name__ == '__main__':
    main()
