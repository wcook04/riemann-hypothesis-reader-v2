#!/usr/bin/env python3
"""Exact small models of the exchange, Fock contraction and final scalar.
Run from the return root: python3 calculations/seesaw_fock.py
"""
from fractions import Fraction as F
from math import factorial, comb

def main():
    mu=[F(1,2),F(1,3)];nu=[F(1,2),F(1,4),F(1,6)]
    kernel=[[2,1],[-1,3],[4,-2]];f=[3,-2];h=[1,2,-1]
    lift=[sum(mu[j]*kernel[i][j]*f[j] for j in range(2)) for i in range(3)]
    reverse=[sum(nu[i]*kernel[i][j]*h[i] for i in range(3)) for j in range(2)]
    left=sum(nu[i]*lift[i]*h[i] for i in range(3))
    right=sum(mu[j]*f[j]*reverse[j] for j in range(2))
    double=sum(nu[i]*mu[j]*kernel[i][j]*f[j]*h[i] for i in range(3) for j in range(2))
    assert left==right==double==F(-65,36)
    print('STEP 11: one weighted exchange')
    print('source weights:',mu,'target weights:',nu,'kernel:',kernel)
    print('source f:',f,'target h:',h)
    print('lift:',lift,'reverse lift:',reverse)
    print('pairing in either order =',left)
    print('\nSTEP 11 / A.4: Fock contraction with w^(2i)')
    for n,i in [(3,1),(25,2)]:
        before=F(comb(n+2*i,2*i),factorial(n+2*i))
        after=before*factorial(2*i)
        assert after==F(1,factorial(n))
        print(f'n={n}, i={i}: binomial/(n+2i)!={before}; after pairing={after}=1/{n}!')
    tau5=[63452160,111144960,83877120]
    coeff=[F(x,12) for x in tau5]
    assert coeff==[5287680,9262080,6989760]
    print('For tau5=(63452160,111144960,83877120), coefficient of z^3 after half-weight lift =',coeff)
    print('\nSTEP 11: restriction and division, with a unit coordinate on the complement')
    # v=(1,2) has squared length 5; w=(2,-1)/sqrt(5) is a unit vector in v-perp.
    assert 1*2+2*(-1)==0 and 1**2+2**2==5
    # F(x,y)=(x+y)^4 restricts along w*z to z^4/25.
    assert F(2**2+(-1)**2,5)==1
    restricted=F((2-1)**4,5**2);assert restricted==F(1,25)
    # bar(pi)=2-i, bar(pi)^4=-7-24i and norm squared 5^4.
    z=(F(2),F(-1))
    def mul(a,b):return (a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0])
    z4=mul(mul(z,z),mul(z,z));assert z4==(-7,-24)
    norm=z4[0]**2+z4[1]**2;assert norm==625
    inverse=(z4[0]/norm,-z4[1]/norm)
    sq=inverse[0]**2+inverse[1]**2;assert sq==F(1,625)
    print('vector v=(1,2), N=5; unit coordinate z*(2,-1)/sqrt(5) on v-perp.')
    print('F(x,y)=(x+y)^4 restricts to z^4/25; bar(pi)^4 =',z4)
    print('coefficient after division =',tuple(restricted*x for x in inverse),'; squared norm ratio =',sq)
    before=factorial(4)*restricted**2;after=before*sq
    assert before==F(24,625) and after==F(24,390625)
    print('Gaussian squared norms before/after =',before,after)
    print('Scope: finite-sum exchange and homogeneous restriction models; no automorphic or local N-integrality claim.')
    print('All assertions passed.')

if __name__=='__main__':main()
