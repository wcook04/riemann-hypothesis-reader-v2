#!/usr/bin/env python3
"""Segmented AP sieve and Arb certificates for R_9239 up to 10^13.
Run: python calculations/remainder/certify_grid.py
All nonzero prime powers are included. The centring interval is the certified
round-5 interval, recorded as an explicit inherited input; see provenance.json.
"""
from pathlib import Path
from math import isqrt,gcd
import json,csv,time,hashlib,platform,argparse
from flint import arb,ctx
import flint
import numpy as np
P=Path(__file__).resolve().parent
Q=18480;D=9239;PHI=3840

def sieve_primes(N):
    a=bytearray(b'\1')*(N+1);a[:2]=b'\0\0'
    for p in range(2,isqrt(N)+1):
        if a[p]:a[p*p:N+1:p]=b'\0'*((N-p*p)//p+1)
    return [i for i in range(2,N+1)if a[i]]

def run(maximum):
    start=time.time();ctx.prec=160
    cutoffs=sorted({m*10**k for k in range(6,11)for m in range(100,1000,10)}|{10**13,21121**3-1,21121**3,21121**3+1})
    cutoffs=[y for y in cutoffs if y<=maximum]
    if maximum not in cutoffs:cutoffs.append(maximum);cutoffs.sort()
    primes=sieve_primes(isqrt(maximum))
    chi=[-1]*D;chi[0]=0
    for a in range(1,D):chi[a*a%D]=1
    for p in [2,3,5,7,11]:assert chi[p]==1
    powers=[]
    for p in primes:
        n=p*p;h=2
        while n<=maximum:
            if n%Q==1:
                w=1-chi[p%D]**h
                if w:powers.append((n,p,h,w))
            n*=p;h+=1
    powers.sort()
    assert all(n==p**h and n%Q==1 and h>=2 for n,p,h,w in powers)
    logs={p:arb(p).log()for n,p,h,w in powers}
    c=arb('-0.003721789078745664262','0.000000000000000000001')
    base=[(p,(-pow(Q,-1,p))%p,max(1,(p*p-1+Q-1)//Q))for p in primes if gcd(p,Q)==1]
    A=arb(0);B=arb(0);prime_count=0;inert_count=0;index=0;out=[];segments=[]
    def emit(y):
        extraA=arb(0);extraB=arb(0);powercount=0
        for n,p,h,w in powers:
            if n>y:break
            extraA+=w*logs[p]/n;extraB+=w*logs[p];powercount+=1
        S=A+extraA-(B+extraB)/y
        R=S-arb(y).log()/PHI-c
        scaled=arb(y).sqrt()*R
        out.append(dict(y=y,AP_prime_count=prime_count,inert_prime_count=inert_count,
            higher_power_count=powercount,S=str(S),R=str(R),sqrt_y_R=str(scaled),
            sign=1 if R>0 else -1 if R<0 else 0,
            prime_reciprocal_log_sum=str(A),prime_log_sum=str(B)))
    K=(maximum-1)//Q;block=1<<20
    for lo in range(1,K+1,block):
        hi=min(K+1,lo+block);a=bytearray(b'\1')*(hi-lo)
        for p,r,kmin in base:
            if kmin>=hi:break
            low=max(lo,kmin);k0=low+(r-low)%p
            if k0<hi:a[k0-lo:hi-lo:p]=b'\0'*((hi-1-k0)//p+1)
        positions=np.flatnonzero(np.frombuffer(a,dtype=np.uint8)).tolist()
        pc0=prime_count;ic0=inert_count
        for i in positions:
            p=1+(lo+i)*Q
            while index<len(cutoffs) and cutoffs[index]<p:
                emit(cutoffs[index]);index+=1
            prime_count+=1
            w=1-chi[p%D]
            if w:
                lp=arb(p).log()
                A+=w*lp/p;B+=w*lp;inert_count+=1
        segments.append(dict(k_first=lo,k_end_exclusive=hi,sieve_sha256=hashlib.sha256(a).hexdigest(),
            AP_primes=prime_count-pc0,inert_primes=inert_count-ic0,
            reciprocal_log_sum=str(A),log_sum=str(B)))
        if len(segments)%20==0:
            print(json.dumps(dict(segments=len(segments),last_candidate=1+(hi-1)*Q,AP_primes=prime_count,
                inert_primes=inert_count,elapsed_seconds=round(time.time()-start,2))),flush=True)
    while index<len(cutoffs):emit(cutoffs[index]);index+=1
    # Prior finite sums are independent regression anchors for the new segmented sieve.
    expected={10**8:1466,10**9:13235,10**10:118724}
    for row in out:
        if row['y']in expected:assert row['AP_prime_count']==expected[row['y']]
        assert row['sign']!=0,('unresolved sign',row['y'])
    result=dict(schema='rubinstein-r6-remainder-grid/1',Q=Q,d=D,maximum=maximum,precision_bits=ctx.prec,
        python=platform.python_version(),python_flint=flint.__version__,
        centring_interval=str(c),centring_status='Inherited round-5 certificate, exact quoted enclosure.',
        base_prime_limit=isqrt(maximum),base_prime_count=len(primes),AP_prime_count=prime_count,
        inert_prime_count=inert_count,higher_powers=[dict(n=n,p=p,exponent=h,weight=w)for n,p,h,w in powers],
        cutoffs=len(out),positive=sum(x['sign']==1 for x in out),negative=sum(x['sign']==-1 for x in out),
        unresolved_signs=sum(x['sign']==0 for x in out),rows=out,segments=segments,
        elapsed_seconds=round(time.time()-start,3),all_assertions_passed=True,
        scope='Finite cutoff values only. No eventual remainder bound or zero-free twist certification.')
    (P/'grid.output.json').write_text(json.dumps(result,indent=2)+'\n')
    with (P/'remainder_grid.csv').open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=['y','AP_prime_count','inert_prime_count','higher_power_count','S','R','sqrt_y_R','sign'])
        w.writeheader();w.writerows({k:x[k]for k in w.fieldnames}for x in out)
    print(json.dumps({k:v for k,v in result.items()if k not in ['rows','segments']},indent=2),flush=True)
    return result
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--maximum',type=int,default=10**13)
    run(ap.parse_args().maximum)
