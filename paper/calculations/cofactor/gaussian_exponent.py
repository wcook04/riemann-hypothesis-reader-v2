#!/usr/bin/env python3
"""Construct the exact lcm exponent used in the Gaussian p+1 experiment."""
from pathlib import Path
from math import isqrt
import hashlib,json,time
from flint import fmpz
R=Path(__file__).resolve().parent;B=1000000;t=time.monotonic()
s=bytearray(b'\1')*(B+1);s[:2]=b'\0\0'
for p in range(2,isqrt(B)+1):
 if s[p]:s[p*p::p]=b'\0'*((B-p*p)//p+1)
values=[]
for p in range(2,B+1):
 if s[p]:
  z=p
  while z*p<=B:z*=p
  values.append(fmpz(z))
count=len(values)
while len(values)>1:
 values=[values[i]*values[i+1]if i+1<len(values)else values[i]for i in range(0,len(values),2)]
text=format(int(values[0]),'x');(R/'lcm_1e6.hex').write_text(text+'\n')
out=dict(bound=B,prime_count=count,exponent_bits=values[0].bit_length(),hex_sha256=hashlib.sha256(text.encode()).hexdigest(),seconds=time.monotonic()-t)
(R/'gaussian_exponent.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
