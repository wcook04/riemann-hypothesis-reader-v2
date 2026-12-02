#!/usr/bin/env python3
"""Independent Arb verification of scan extremal values and exact cofactor trial division.

Run: python arithmetic_ramp_verify.py --limit 100000000 > arithmetic_ramp_verify.log
Requires python-flint; uses interval arithmetic at 160 bits for selected residuals.
This certifies the displayed points, not the entire C++ scan.
"""
import argparse, hashlib, json, math, time
from pathlib import Path
from flint import arb, fmpz, ctx
from arithmetic_lemniscate import derivatives

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--limit',type=int,default=100000000);args=ap.parse_args()
    ctx.prec=160;start=time.monotonic();lim=args.limit
    check={1,5,101,165,201,501,1001,1485,1645,1649,2001,10101,753961,11389433,99999997}
    check={n for n in check if n<=lim}
    small=dict(derivatives(2001))
    sieve=bytearray(b'\x01')*(lim+1);sieve[:2]=b'\x00\x00'
    for p in range(2,math.isqrt(lim)+1):
        if sieve[p]:sieve[p*p::p]=b'\x00'*((lim-p*p)//p+1)
    r=fmpz(Path('arithmetic_lemniscate_C2001_after_8101.txt').read_text().strip())
    found=[];primes=0;S1=arb(0);S0=arb(0);event=[]
    for p in range(2,math.isqrt(lim)+1):
        if not sieve[p]:continue
        if p==2:
            k=2
            while k<=lim:event.append((k,arb(2).log()));k*=2
        elif p%4==3:
            k=p**3
            while k<=lim:event.append((k,2*arb(p).log()));k*=p*p
    event.sort(key=lambda t:t[0]);ei=0;rows=[]
    R=arb(1)/4;R=R.gamma()**2/(4*arb.pi().sqrt())
    logR=R.log();geom=(2/arb.pi()).log()
    checkpoints=iter(sorted(check));ncheck=next(checkpoints,None)
    for n in range(1,lim+1):
        if n>=2 and sieve[n]:
            primes+=1
            if r%n==0:
                e=0
                while r%n==0:r//=n;e+=1
                found.append({'p':n,'valuation':e,'mod4':n%4})
            if n%4==3:
                w=2*arb(n).log();S1+=w/n;S0+=w
        while ei<len(event) and event[ei][0]<=n:
            k,w=event[ei];ei+=1;S1+=w/k;S0+=w
        if n!=ncheck:continue
        ramp=n*S1-S0
        if n<=2001:
            size=2*arb(abs(small[n])).log()-arb(n+1).lgamma()
            error=arb(0)
        else:
            size=arb(n+1).lgamma()+arb(16).log()-2*(n+1)*logR
            eps=6*arb(5)**(-(n+1)//2)
            # |2 log(1+epsilon)| <= 2 b/(1-b), provided |epsilon|<=b<1.
            error=2*eps/(1-eps)
        delta=size-ramp-2*n*geom
        if n>2001:delta+=arb(0,error.upper())
        ratio=abs(delta)/arb(n).sqrt()
        rows.append({'n':n,'delta_interval':str(delta),'ratio_interval':str(ratio),
                     'threshold_comparison': 'below' if ratio<arb('0.17') else 'above' if ratio>arb('0.17') else 'overlaps',
                     'method':'exact derivative' if n<=2001 else 'pole lattice bound plus exact lgamma'})
        print(json.dumps(rows[-1]),flush=True);ncheck=next(checkpoints,None)
    out={'arb_precision_bits':ctx.prec,'verified_points':rows,
         'trial_division':{'all_primes_at_most':lim,'number_of_primes_checked':primes,'factors_found_after_8101':found,
                           'remaining_digits':len(str(r)),'remaining_mod4':int(r%4),
                           'remaining_decimal_sha256':hashlib.sha256(str(r).encode()).hexdigest(),
                           'scope':'Exact trial division. No ECM curves and no assertion about factors above the trial limit.'},
         'elapsed_seconds':time.monotonic()-start}
    Path('arithmetic_ramp_verify.json').write_text(json.dumps(out,indent=2)+'\n')
    Path('arithmetic_cofactor_remaining.txt').write_text(str(r)+'\n')
    print(json.dumps({'trial_division':out['trial_division'],'elapsed_seconds':out['elapsed_seconds']},indent=2))

if __name__=='__main__':main()
