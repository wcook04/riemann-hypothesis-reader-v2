#!/usr/bin/env python3
"""Fixed completed determinant, distinct local auxiliary maps, exact ledger.
Run: python3 calculations/twisted_ledger.py
"""
from fractions import Fraction as F
from math import log

def vp(x,p):
    x=F(x)
    def v(n):
        n=abs(n);r=0
        while n%p==0:n//=p;r+=1
        return r
    return v(x.numerator)-v(x.denominator)
def normp(x,p):return F(p)**(-vp(x,p))

def main():
    # Completed basis y=(3/5,0), z=(0,2); standard Euclidean pairing.
    basis_det=F(6,5);basis_gram=basis_det**2
    maps={'untwisted':(F(1),F(1)), 'at2':(F(1),F(1,2)), 'at3':(F(1,3),F(1))}
    Z={key:(a*b)**2 for key,(a,b) in maps.items()}
    G={key:z*basis_gram for key,z in Z.items()}
    assert G['untwisted']==F(36,25) and G['at2']==F(9,25) and G['at3']==F(4,25)
    print('STEP 14: y=(3/5,0), auxiliary z=(0,2); completed basis Gram =',basis_gram)
    print('maps: I, diag(1,1/2), diag(1/3,1)')
    print('whole-map Z:',Z,'; completed-basis G:',G)
    for p,key in [(2,'at2'),(3,'at3'),(5,'untwisted')]:
        ratio=Z['untwisted']/Z[key]
        assert G['untwisted']==G[key]*ratio
        print('p=%d: selected=%s, G_twist=%s, Z0/Ztwist=%s, |G0|_p=%s'%(p,key,G[key],ratio,normp(G['untwisted'],p)))
    product=G['untwisted']
    for p in [2,3,5]:product*=normp(G['untwisted'],p)
    assert product==1
    print('product formula: (36/25)*(1/4)*(1/9)*25 =',product)
    # U=5 on y clears the unique denominator, uniformly for all three maps.
    for a,b in maps.values():
        assert (5*F(3,5)*a).denominator==1 and (2*b).denominator==1
    # The multiplicative version of c+2delta+B_aux+B_denom+B_volume=0.
    factors=[F(9,25),F(25),F(4),F(1),F(1,36)]
    check=F(1)
    for t in factors:check*=t
    assert check==1
    print('n_prime=1; exp(c)=9/25; exp(2delta)=25; exp(B_aux)=4; exp(B_denom)=1; exp(B_volume)=1/36')
    print('exact multiplicative ledger =',check,'so the logarithmic ledger equals 0.')
    # Explicit common multiplier for the signed HeightLe family bound.
    # The selected ratio is 4 at 2, 9 at 3, and 1 at every other prime.
    H=F(1,36)
    assert H*4==F(1,9) and (H*4).denominator%2!=0
    assert H*9==F(1,4) and (H*9).denominator%3!=0
    assert H.denominator==2**2*3**2  # Integral at every prime other than 2 and 3.
    assert normp(H*4,2)==1 and normp(H*9,3)==1
    print('Signed-family witness H=1/36: H*4=1/9 is 2-integral; H*9=1/4 is 3-integral.')
    print('At all other primes H*1 is integral, since denominator(H)=2^2*3^2.')
    print('All local costs may be zero; the archimedean bound is log|H|=-log(36).')
    # Numeric check of completion, distinct from construction of such forms.
    b=1000;x1=10;Dtarget=10**6;nprime=4
    Baux=2*x1*x1*b*b;Bdenom=b
    cost=nprime*(Baux+Bdenom);cap=Dtarget*b
    assert nprime==F(4,b*b)*Dtarget and cost<=cap
    print('\nSTEP 14: completing a nearly full family')
    print('b=1000, x1=10, D=10^6, n_prime=4')
    print('n_prime*(2*x1^2*b^2+b) =',cost,'<= D*b =',cap)
    print('extra error per target dimension =',F(cost,Dtarget),'<= b =',b)
    print('Scope: exact linear-algebra model and budget substitution; arithmetic construction of the allowed twists is a separate theorem.')
    print('All assertions passed.')
if __name__=='__main__':main()
