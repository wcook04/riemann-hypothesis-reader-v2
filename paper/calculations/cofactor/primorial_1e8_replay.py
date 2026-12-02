#!/usr/bin/env python3
"""Portable replay of the successful exact primorial computation.
The initial run was executed inline and its original JSON is retained.
"""
from pathlib import Path
import json,time
from flint import fmpz
R=Path(__file__).resolve().parent
t=time.monotonic();q=fmpz.primorial_ui(100000000)
rows=[]
for name in ['Cstarstar','R101','R501','R501_after_inert9']:
 n=fmpz((R/(name+'.txt')).read_text().strip());g=n.gcd(q)
 assert g==1;rows.append(dict(input=name,gcd=str(g)))
print(json.dumps(dict(bound=100000000,bit_length=q.bit_length(),elapsed_seconds=time.monotonic()-t,results=rows),indent=2))
