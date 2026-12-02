#!/usr/bin/env python3
"""Replay contour inequalities from the saved Arb jet enclosures.

The coefficients are numerical inputs supplied by prime_contour.py; rerunning
that generator recomputes them from the Dirichlet L-function. This replay
checks the Cauchy bound, full boundary coverage and winding calculation.
"""
import json
import sys
from pathlib import Path
from flint import acb, acb_poly, arb, ctx, dirichlet_char


def point(row):
    return acb(arb(row["re"]), arb(row["im"]))


def replay(path):
    d=json.loads(Path(path).read_text())
    ctx.prec=256
    q=d["primitive_conductor"];n=d["number_of_coefficients"]
    chi=dirichlet_char(q,d["conrey_number"])
    assert chi.is_primitive() and not chi.is_principal()
    coefficients=[point(x) for x in d["coefficients"]]
    assert len(coefficients)==n
    P=acb_poly(coefficients)
    ratio=arb(17).sqrt()/7
    tail=(arb(q)+arb(165)*q*q/2)*ratio**n/(1-ratio)
    phase=arb(0)
    start=acb(arb(3)/4,-1);last=start
    min_modulus=None
    for row in d["segments"]:
        a,b=point(row["a"]),point(row["b"])
        assert a==last and a!=b
        for z in [a,b]:
            assert z.real >= arb(3)/4 and z.real <= arb(5)/4
            assert z.imag >= -1 and z.imag <= 1
        correct_direction=(a.imag==-1 and b.imag==-1 and b.real>a.real) or \
            (a.real==arb(5)/4 and b.real==arb(5)/4 and b.imag>a.imag) or \
            (a.imag==1 and b.imag==1 and b.real<a.real) or \
            (a.real==arb(3)/4 and b.real==arb(3)/4 and b.imag<a.imag)
        assert correct_direction
        mid=(a+b)/2;radius=(b-a)/2
        box=acb(arb(mid.real,abs(radius.real)),arb(mid.imag,abs(radius.imag)))
        A,B=P(a-1),P(b-1)
        image=P(box-1)
        assert abs(image).lower()>tail
        assert (image/A).real>0
        phase+=(B/A).arg()
        lower=abs(image).lower()
        min_modulus=lower if min_modulus is None or lower<min_modulus else min_modulus
        last=b
    assert last==start
    winding=phase/(2*arb.pi());integer=winding.unique_fmpz()
    assert integer is not None and int(integer)==d["zero_count"]==0
    return {"file":Path(path).name,"replayed_segments":len(d["segments"]),
            "zero_count":int(integer),"winding_enclosure":winding.str(40),
            "minimum_polynomial_modulus_lower_bound":min_modulus.str(40),
            "cauchy_tail_bound":tail.str(40),"all_checks_passed":True,
            "coefficient_provenance":"Supplied Arb jet enclosures; generator recomputes them."}


if __name__=="__main__":
    print(json.dumps([replay(p) for p in sys.argv[1:]],indent=2))
