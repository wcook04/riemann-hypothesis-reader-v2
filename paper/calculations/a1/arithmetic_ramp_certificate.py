#!/usr/bin/env python3
"""Interval certificate of the corrected finite A.1 residual bound.

Run: python arithmetic_ramp_certificate.py > arithmetic_ramp_certificate.log
Requires python-flint. The proof is explained in notes/arithmetic.md.
At low orders we inspect every admissible n. On each later block [a,b],
convexity of ramp and 0<F''<1/a give rigorous upper/lower enclosures for
F-ramp; the pole-lattice error transfers these to the actual coefficients.
"""
import csv, hashlib, json, math, time
from pathlib import Path
from flint import arb, ctx
from arithmetic_lemniscate import derivatives

def main():
    ctx.prec=160;limit=100000000;last=99999997;point_end=100001;start=time.monotonic()
    sieve=bytearray(b'\x01')*(limit+1);sieve[:2]=b'\x00\x00'
    for p in range(2,math.isqrt(limit)+1):
        if sieve[p]:sieve[p*p::p]=b'\x00'*((limit-p*p)//p+1)
    extras=[];k=2
    while k<=last:extras.append((k,arb(2).log()));k*=2
    for p in range(3,math.isqrt(limit)+1,4):
        if not sieve[p]:continue
        k=p**3
        while k<=last:extras.append((k,2*arb(p).log()));k*=p*p
    extras.sort(key=lambda x:x[0]);ei=0
    exact=dict(derivatives(2001));R=arb(1)/4;R=R.gamma()**2/(4*arb.pi().sqrt())
    lr=R.log();lg=(2/arb.pi()).log();l16=arb(16).log()
    def F(n):return arb(n+1).lgamma()+l16-2*(n+1)*lr-2*n*lg
    def err(n):
        e=6*arb(5)**(-(n+1)//2)
        return 2*e/(1-e)
    S1=arb(0);S0=arb(0);bad=[];unresolved=[];point_count=block_count=0
    next_checkpoint=1;current_a=None;cached=None
    min_point_margin=None;min_block_margin=None
    with Path('arithmetic_ramp_certificate_blocks.csv').open('w',newline='') as stream:
        writer=csv.writer(stream);writer.writerow(['a','b','lower_bound_delta','upper_bound_delta','positive_margin_below_0.17_sqrt_a'])
        for n in range(1,last+1,4):
            if n>=5 and sieve[n-2]:
                w=2*arb(n-2).log();S1+=w/(n-2);S0+=w
            while ei<len(extras) and extras[ei][0]<=n:
                k,w=extras[ei];ei+=1;S1+=w/k;S0+=w
            if n!=next_checkpoint:continue
            ramp=n*S1-S0;fn=F(n);delta=fn-ramp
            if n<=point_end:
                if n<=2001:
                    delta=2*arb(abs(exact[n])).log()-arb(n+1).lgamma()-ramp-2*n*lg
                else:delta+=arb(0,err(n).upper())
                bound=arb('0.17')*arb(n).sqrt();margin=bound-abs(delta)
                point_count+=1
                if margin<0:bad.append(n)
                elif margin>0:
                    if n>=1649 and (min_point_margin is None or margin<min_point_margin):min_point_margin=margin
                else:unresolved.append({'kind':'point','n':n})
                if n<point_end:next_checkpoint=n+4;continue
                current_a=n;cached=(fn,ramp,S1)
                next_checkpoint=min(last,n+max(4,4*(math.isqrt(n)//4)))
                continue
            a=current_a;fa,ra,slope=cached;w=n-a
            da=fa-ra;db=fn-ramp
            # ramp(y)>=ramp(a)+(y-a)*ramp'_+(a); F is convex.
            right_tangent=fn-ra-w*slope
            upper=max(da.upper(),right_tangent.upper())+err(a).upper()
            # F(y) >= chord(F)(y) -(b-a)^2/(8a); ramp(y)<=chord(ramp)(y).
            lower=min(da.lower(),db.lower())-arb(w*w)/(8*a)-err(a).upper()
            margin=arb('0.17')*arb(a).sqrt()-max(abs(lower).upper(),abs(upper).upper())
            if not margin>0:unresolved.append({'kind':'block','a':a,'b':n,'margin':str(margin)})
            if min_block_margin is None or margin<min_block_margin:min_block_margin=margin
            writer.writerow([a,n,str(lower),str(upper),str(margin)])
            block_count+=1;current_a=n;cached=(fn,ramp,S1)
            if n==last:break
            next_checkpoint=min(last,n+max(4,4*(math.isqrt(n)//4)))
    csv_hash=hashlib.sha256(Path('arithmetic_ramp_certificate_blocks.csv').read_bytes()).hexdigest()
    result={'claim':'For every n = 1 mod 4 with 1649 <= n <= 100000000, |Delta(n)| < 0.17 sqrt(n).',
      'status':'CERTIFIED' if not unresolved and bad and max(bad)==1645 else 'UNRESOLVED',
      'arb_precision_bits':ctx.prec,'admissible_orders_through_limit':(last-1)//4+1,
      'point_checks':point_count,'certified_intervals':block_count,'last_checked_order':last,
      'violating_orders_below_1649':bad,'violation_count':len(bad),'last_violation':max(bad),
      'min_positive_point_margin_after_1649':str(min_point_margin),'min_positive_block_margin':str(min_block_margin),
      'unresolved':unresolved,'blocks_csv_sha256':csv_hash,
      'proof_inputs':['exact positive-part prime sum, with all odd powers of primes 3 mod 4 and all powers of 2',
        'convexity of the positive-part ramp','0 < trigamma(y+1) < 1/y for y>0',
        '|epsilon_n| <= 6*5^(-(n+1)/2), n=1 mod 4 and n>=5',
        'Arb interval evaluations of log, loggamma, sqrt and rational arithmetic'],
      'elapsed_seconds':time.monotonic()-start}
    Path('arithmetic_ramp_certificate.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='violating_orders_below_1649'},indent=2))
    assert not unresolved

if __name__=='__main__':main()
