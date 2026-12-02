#!/usr/bin/env python3
from pathlib import Path
from flint import dirichlet_char
from math import gcd
from collections import Counter
import json
P=Path(__file__).resolve().parent
rows=json.loads((P/'conductor_parity_orbits.json').read_text())
c=Counter();r=Counter()
for a in range(1,18480):
    if gcd(a,18480)!=1:continue
    x=dirichlet_char(18480,a);key=(int(x.conductor()),int(x.parity()))
    c[key]+=1;r[key]+=bool(x.is_real())
for row in rows:
    k=(row['M'],row['primitive_parity'])
    assert c[k]==row['primitive_characters']
    assert r[k]==row['real_primitive_characters']
print(json.dumps(dict(nonempty_cells=len(rows),characters=sum(c.values()),real_characters=sum(r.values()),all_cells_match=True),indent=2))
