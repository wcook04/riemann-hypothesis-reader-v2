#!/usr/bin/env python3
"""Exclude small factors exactly by gcd with the product of all primes <= B.
Run: python3 primorial_sieve.py --bound 100000000 --output primorial_1e8.json Cstarstar.txt R101.txt R501.txt
FLINT's primorial_ui constructs the exact prime product. For each input we
record its residue and a Bezout identity, so the gcd can be replayed cheaply
once the primorial has been recomputed. No factor search probabilities occur.
"""
import argparse,hashlib,json,platform,sys,time
from pathlib import Path
from flint import fmpz,__version__
sys.set_int_max_str_digits(0)
def main():
 p=argparse.ArgumentParser();p.add_argument('--bound',type=int,required=True);p.add_argument('--output',required=True);p.add_argument('inputs',nargs='+');a=p.parse_args()
 t=time.monotonic();q=fmpz.primorial_ui(a.bound);made=time.monotonic()-t
 print(json.dumps({'primorial_bound':a.bound,'bit_length':q.bit_length(),'seconds':made}),flush=True)
 rows=[]
 for f in a.inputs:
  text=Path(f).read_text().strip();n=fmpz(text);r=q%n;g=n.gcd(r)
  row=dict(file=Path(f).name,input_decimal_sha256=hashlib.sha256(text.encode()).hexdigest(),input_digits=len(text),primorial_residue=str(r),gcd=str(g))
  if g==1:
   inv=pow(int(r),-1,int(n));coef=(1-int(r)*inv)//int(n);assert int(r)*inv+int(n)*coef==1
   row.update(bezout_residue_coefficient=str(inv),bezout_input_coefficient=str(coef),conclusion='Every prime divisor exceeds the bound.')
  else:row['conclusion']='The gcd is the product of distinct prime divisors at most the bound.'
  rows.append(row);print(json.dumps({'file':Path(f).name,'gcd':str(g)}),flush=True)
 out=dict(schema='exact-primorial-gcd/1',python=platform.python_version(),python_flint=__version__,bound_inclusive=a.bound,primorial_bit_length=q.bit_length(),primorial_seconds=made,elapsed_seconds=time.monotonic()-t,cases=rows)
 Path(a.output).write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
