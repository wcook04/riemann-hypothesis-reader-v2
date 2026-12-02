#!/usr/bin/env python3
"""Exact checks for the analytic-referee return.
Run from the return root: python3 calculations/arithmetic_bridge_checks.py
Only Python's standard library is required. No stored derivative table is read.
"""
from fractions import Fraction as F
from math import factorial, isqrt

Z = (F(0), F(0), F(0))
O = (F(1), F(0), F(0))
A = tuple(map(F, (-1321920, -2315520, -1747440)))
B = tuple(map(F, (1387435392, 2434707072, 1837866240)))
def add(x,y): return tuple(a+b for a,b in zip(x,y))
def sub(x,y): return tuple(a-b for a,b in zip(x,y))
def sc(x,c): return tuple(a*c for a in x)
def mul(x,y):
    a,b,c=x;d,e,f=y
    return (a*d+b*f+c*e,a*e+b*d+b*f+c*e+c*f,a*f+b*e+c*d+c*f)
def norm(x):
    a,b,c=x
    return a*((a+c)**2-b*(b+c))-c*(b*(a+c)-c*(b+c))+b*(b*b-c*(a+c))
def vp(x,p):
    x=F(x)
    def vint(n):
        assert n
        n=abs(n); k=0
        while n%p==0: n//=p;k+=1
        return k
    return vint(x.numerator)-vint(x.denominator)

def derivative_table(n):
    # wp=z^-2+sum(w[k] z^(2k)), from wp''=6wp^2+2A.
    count=(n-1)//2
    w=[Z]*(count+1)
    w[1]=sc(A,F(-1,5));w[2]=sc(B,F(-1,7))
    for k in range(3,count+1):
        q=Z
        for i in range(1,k-1): q=add(q,mul(w[i],w[k-1-i]))
        w[k]=sc(q,F(3,(k-2)*(2*k+3)))
    # -2wp/wp'=z*(1+sum(w[k]z^(2k+2)))/(1-sum(k*w[k]z^(2k+2))).
    top=[O]+[Z]*count; bottom=[O]+[Z]*count
    for k in range(1,count):top[k+1]=w[k];bottom[k+1]=sc(w[k],-k)
    t=[O]+[Z]*count
    for k in range(1,count+1):
        q=top[k]
        for j in range(1,k+1): q=sub(q,mul(bottom[j],t[k-j]))
        t[k]=q
    return {2*k+1: sc(t[k],factorial(2*k+1)) for k in range(count+1)}

def main():
    p=11;n=97
    derivatives=derivative_table(121)
    x=derivatives[n]
    assert all(a.denominator==1 for a in x)
    normval=vp(norm(x),p)
    root=6; modulus=p
    # alpha^3-alpha-1 has simple root 6 modulo 11.
    assert (root**3-root-1)%p==0 and (3*root*root-1)%p
    for _ in range(normval):
        correction=(-(root**3-root-1)//modulus*pow(3*root*root-1,-1,p))%p
        root+=correction*modulus;modulus*=p
        assert (root**3-root-1)%modulus==0
    value=sum(int(a)*pow(root,j,modulus) for j,a in enumerate(x))%modulus
    v1=vp(value,p)
    assert (normval-v1)%2==0
    v2=(normval-v1)//2
    assert (v1,v2,normval)==(8,9,26)
    print('A.3: derivative tau_97 computed from the displayed curve over Q(alpha).')
    print('Minimal polynomial X^3-X-1 has root 6 modulo 11; remaining factor is X^2+6X+2.')
    print('Degree-one valuation:',v1,'; degree-two valuation:',v2,'; norm valuation:',normval)
    print('Norm check: 8+2*9=26.')
    print('Tau_97 / 11^8 at the lifted linear root is', (value//11**8)%11, 'modulo 11 (a nonzero residue).')
    # Verify the complete finite census printed in Appendix A.3.
    nonzero={j:y for j,y in derivatives.items() if y!=Z}
    assert len(nonzero)==60 and derivatives[3]==Z and derivatives[1]==O
    assert all(a.denominator==1 for y in nonzero.values() for a in y)
    exact_norms={j:norm(y) for j,y in nonzero.items()}
    equality_counts=[]
    for prime in [5,7,11,17,19,37]:
        roots=[r for r in range(prime) if (r**3-r-1)%prime==0]
        assert len(roots)==1
        equal=0
        for j,y in nonzero.items():
            nv=vp(exact_norms[j],prime)
            rt=roots[0];mod=prime
            for _ in range(nv):
                delta=(-(rt**3-rt-1)//mod*pow(3*rt*rt-1,-1,prime))%prime
                rt+=delta*mod;mod*=prime
                assert (rt**3-rt-1)%mod==0
            residue=sum(int(a)*pow(rt,k,mod) for k,a in enumerate(y))%mod
            val1=vp(residue,prime)
            assert nv>=val1 and (nv-val1)%2==0
            val2=(nv-val1)//2
            floor=j*prime//(prime*prime-1)
            assert min(val1,val2)>=floor
            equal+=min(val1,val2)==floor
        equality_counts.append(equal)
    assert equality_counts==[50,56,59,60,60,60]
    print('A.3 complete census: 60 nonzero odd derivatives, orders 1 through 121.')
    print('Minimum ideal-valuation equality counts for p=5,7,11,17,19,37:',equality_counts)
    split_max=[]
    for prime in [13,29,31]:
        assert not any((r**3-r-1)%prime==0 for r in range(prime))
        vals=[min(vp(a,prime) for a in y if a) for y in nonzero.values()]
        assert all(vp(exact_norms[j],prime)==3*val for j,val in zip(nonzero,vals))
        assert max(vals)<=1
        split_max.append(max(vals))
    print('Maximum ideal valuations at p=13,29,31:',split_max)
    # A subspace energy deficit is weaker than a minimum singular-value bound.
    d=1000;k=1;eta=F(1,1000)
    singular_values_squared=[0]*k+[1]*(d-k)
    negative_trace=sum(max(1-t,0) for t in singular_values_squared)
    assert negative_trace==eta*d
    print('Subspace-energy example: projection C^1000 -> C^999 has trace((I-A*A)_+)=1=eta*d, eta=1/1000.')
    print('Every U obeys ||A pr_U||_HS^2 >= dim(U)-1, although A has a nonzero kernel.')
    # Check the fixed arithmetic data underlying the unreproduced census.
    disc=9239;forms=[]
    for a in range(1,isqrt(disc//3)+1):
        for b in range(-a,a+1):
            if (b*b+disc)%(4*a): continue
            c=(b*b+disc)//(4*a)
            if c<a or ((abs(b)==a or a==c) and b<0):continue
            forms.append((a,b,c))
    ps=[q for q in range(2,72) if all(q%r for r in range(2,isqrt(q)+1))]
    inert=[q for q in ps if q!=2 and pow((-disc)%q,(q-1)//2,q)==q-1]
    assert len(forms)==139
    assert inert==[19,23,29,31,41,47,59,61,67,71]
    print('d=9239: reduced forms=',len(forms),'; inert primes <=71=',inert)
    print('There are 121 odd orders through 241; removing the universal zero at order 3 leaves 120.')
    print('These data do not determine the reported 96.6% equality statistic.')
    print('CHECKS PASSED')

if __name__=='__main__':main()
