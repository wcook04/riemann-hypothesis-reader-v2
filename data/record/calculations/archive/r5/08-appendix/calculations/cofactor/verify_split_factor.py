#!/usr/bin/env python3
"""Independent standard-library verification of the discovered split factor."""
from hashlib import sha256
import json
from math import gcd, isqrt, prod
from pathlib import Path

c = json.loads(Path('C2001_split_factor_certificate.json').read_text())
proof = c['primality']
p = int(proof['prime'])
factors = proof['p_minus_one_factorisation']
assert prod(q**e for q,e in factors) == p-1
for q,e in factors:
    assert e > 0 and q >= 2
    assert all(q%d for d in range(2,isqrt(q)+1))
a = proof['base']
assert pow(a,p-1,p) == 1
assert all(gcd(pow(a,(p-1)//q,p)-1,p) == 1 for q,e in factors)
n_text = Path('C2001_residual.txt').read_text().strip()
m_text = Path(c['quotient_file']).read_text().strip()
n,m = int(n_text),int(m_text)
assert n == p*m and m%p
assert p%4 == 1
assert len(m_text) == c['quotient_digits']
assert sha256(m_text.encode()).hexdigest() == c['quotient_decimal_sha256']
r = int(Path(c['quotient_composite_base2_fermat_residue_file']).read_text())
assert gcd(2,m) == 1 and pow(2,m-1,m) == r and r != 1
print(json.dumps(dict(factor=p,prime_certified=True,exponent=1,mod4=p%4,
                      input_digits=len(n_text),quotient_digits=len(m_text),
                      product_verified=True,quotient_composite_certified=True,
                      quotient_decimal_sha256=sha256(m_text.encode()).hexdigest()),indent=2))
