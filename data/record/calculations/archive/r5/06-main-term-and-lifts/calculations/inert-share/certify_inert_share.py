#!/usr/bin/env python3
"""Exact A_2001 reconstruction, factor certificates and rigorous log shares.

Run beside C2001_after_split15.txt:
  python certify_inert_share.py > certify_inert_share.output.txt
Requires python-flint. Optional --extra-factors contains a list of fully
factored Lucas primality certificates; no probable prime is treated as prime.
The computation does not infer factor-size exclusions from ECM failures.
"""
import argparse,hashlib,json,math,sys,time
from pathlib import Path
from flint import fmpz,arb,ctx
sys.set_int_max_str_digits(0)

def primes(n):
 s=bytearray(b'\1')*(n+1);s[:2]=b'\0\0'
 for p in range(2,math.isqrt(n)+1):
  if s[p]:s[p*p::p]=b'\0'*((n-p*p)//p+1)
 return [i for i in range(2,n+1) if s[i]]

def derivative(n):
 # D^2 x^r = r(r-1)x^(r-2)-r(r+1)x^(r+2), where
 # (Dx)^2=1-x^4 and D^2x=-2x^3. Coefficient of x in
 # D^(n-1)x is the n-th derivative evaluated at x=0, Dx=1.
 assert n>=1 and n%2==1
 p=[fmpz(1)]
 for _ in range((n-1)//2):
  q=[fmpz(0)]*(len(p)+1)
  for k,a in enumerate(p):
   if not a:continue
   r=2*k+1
   if k:q[k-1]+=r*(r-1)*a
   q[k+1]-=r*(r+1)*a
  p=q
 return int(p[0])

def trial_prime(n):
 return n>=2 and all(n%d for d in range(2,math.isqrt(n)+1))

def check_lucas(c):
 p=int(c['prime'])
 if 'trial_bound' in c:
  assert math.isqrt(p)<=c['trial_bound'] and trial_prime(p)
  return p
 fs=c['factors'];a=int(c['base']);prod=1
 for row in fs:
  q=check_lucas(row['certificate']);assert q==int(row['prime'])
  e=int(row['exponent']);assert e>=1;prod*=q**e
 assert prod==p-1 and pow(a,p-1,p)==1
 assert all(math.gcd(pow(a,(p-1)//int(row['prime']),p)-1,p)==1 for row in fs)
 return p

def old_split_certificate():
 factors=[(2,3),(7,1),(83,1),(49613,1),(2131793,1)]
 return {'prime':'491594075114633','base':'3','factors':[
   {'prime':str(q),'exponent':e,'certificate':{'prime':str(q),'trial_bound':math.isqrt(q)}}
   for q,e in factors]}

def bounded_decimal(x,digits=13):
 scale=10**digits
 # Overestimate floor uncertainty by using a coarse integer from the midpoint,
 # then certify by interval comparisons against the exact rational endpoints.
 mid=int((x.mid()*scale).floor().unique_fmpz())
 lo=mid-2;hi=mid+2
 assert arb(lo)/scale<x and x<arb(hi)/scale
 return {'lower_numerator':str(lo),'upper_numerator':str(hi),'denominator':str(scale),
         'lower':f'{lo//scale}.{lo%scale:0{digits}d}',
         'upper':f'{hi//scale}.{hi%scale:0{digits}d}',
         'arb_interval':str(x)}

def main():
 a=argparse.ArgumentParser();a.add_argument('--extra-factors');z=a.parse_args();start=time.monotonic();ctx.prec=256
 A=derivative(2001);assert A>0
 assert derivative(17)==2**8*3**6*7**2*11*211
 Ps=[p for p in primes(2001) if p%4==3]
 rows=[];forced=2**1000;inertlog=arb(0)
 assert A%forced==0 and (A//forced)%2==1
 for p in Ps:
  e=2001*p//(p*p-1);power=p**e
  assert A%power==0 and (A//power)%p!=0
  forced*=power;inertlog+=e*arb(p).log();rows.append({'prime':p,'valuation':e})
 C,rem=divmod(A,forced);assert rem==0
 assert trial_prime(8101) and C%8101==0 and C//8101%8101!=0
 cert=old_split_certificate();s=check_lucas(cert);assert C%s==0 and C//s%s!=0
 N=C//(8101*s);decimal=str(N)
 assert decimal==Path('C2001_after_split15.txt').read_text().strip()
 assert N%4==1
 pow2=pow(2,N-1,N);assert pow2!=1
 Path('C2001_after_split15_fermat_witness.txt').write_text(str(pow2)+'\n')
 splitlog=arb(8101).log()+arb(s).log();extra=[];remaining=N
 if z.extra_factors:
  for c in json.loads(Path(z.extra_factors).read_text()):
   p=check_lucas(c);e=0
   while remaining%p==0:e+=1;remaining//=p
   assert e>0
   if p%4==3:inertlog+=e*arb(p).log()
   elif p%4==1:splitlog+=e*arb(p).log()
   else:raise ValueError('Unexpected even factor')
   extra.append({'prime':str(p),'valuation':e,'mod4':p%4,'certificate':c})
 logA=arb(fmpz(A)).log();lo=100*inertlog/logA
 hi=100*(logA-1000*arb(2).log()-splitlog)/logA
 # Check the first inert prime above the newly certified exact trial range.
 pmin=10000000019;assert trial_prime(pmin) and pmin%4==3
 assert all(not trial_prime(k) for k in range(10000000003,pmin,4))
 gap=200*arb(pmin).log()/logA
 result={'scope':'Exact derivative and valuation checks; interval logarithms; residual factorisation incomplete',
   'precision_bits':ctx.prec,'A2001_digits':len(str(A)),
   'A2001_decimal_sha256':hashlib.sha256(str(A).encode()).hexdigest(),
   'v2_A2001':1000,'inert_valuations':rows,'C2001_digits':len(str(C)),
   'known_split_factors':[{'prime':8101,'valuation':1,'primality':'exact trial division'},
                          {'prime':str(s),'valuation':1,'primality_certificate':cert}],
   'residual_digits':len(decimal),'residual_mod4':N%4,
   'residual_decimal_sha256':hashlib.sha256(decimal.encode()).hexdigest(),
   'fermat_compositeness':{'base':2,'residue_file':'C2001_after_split15_fermat_witness.txt','residue_is_one':False},
   'new_factors':extra,'remaining_digits':len(str(remaining)),'remaining_mod4':remaining%4,
   'full_inert_share_percent':{'lower':bounded_decimal(lo),'upper':bounded_decimal(hi)},
   'parity_gap_percent':bounded_decimal(gap),
   'parity_gap_hypothesis':'For the 2196-digit original N: N ≡ 1 (mod 4), all primes ≤ 10^10 excluded by exact trial division. If N has any inert prime factor, its total inert multiplicity is positive and even.',
   'least_possible_inert_prime':pmin,'next_inert_share_lower_percent':bounded_decimal(lo+gap),
   'exact_full_inert_share':'Unresolved unless every prime factor of the residual is classified.',
   'wall_seconds':time.monotonic()-start}
 Path('A2001_reconstructed.txt').write_text(str(A)+'\n')
 Path('certify_inert_share.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:v for k,v in result.items() if k!='inert_valuations'},indent=2))
if __name__=='__main__':main()
