"""Exact arithmetic shared by the worked examples. Python standard library only.

Elements of Q(alpha), alpha^3=alpha+1, are tuples in the basis 1,alpha,alpha^2.
No numerical root finding enters a derivative, determinant, valuation, or norm.
"""
from fractions import Fraction
from math import factorial, isqrt

ZERO = (Fraction(0),) * 3
ONE = (Fraction(1), Fraction(0), Fraction(0))
A23 = tuple(map(Fraction, (-1321920, -2315520, -1747440)))
B23 = tuple(map(Fraction, (1387435392, 2434707072, 1837866240)))


def add(x, y):
    return tuple(a+b for a, b in zip(x, y))


def sub(x, y):
    return tuple(a-b for a, b in zip(x, y))


def scale(x, q):
    return tuple(a*q for a in x)


def mul(x, y):
    a, b, c = x
    d, e, f = y
    v0 = a*d
    v1 = a*e+b*d
    v2 = a*f+b*e+c*d
    v3 = b*f+c*e
    v4 = c*f
    return v0+v3, v1+v3+v4, v2+v4


def powq(x, n):
    out = ONE
    while n:
        if n & 1:
            out = mul(out, x)
        x = mul(x, x)
        n //= 2
    return out


def norm(x):
    a, b, c = x
    # Columns are multiplication by x on 1, alpha, alpha^2.
    m = ((a, c, b), (b, a+c, b+c), (c, b, a+c))
    return (m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1])
            -m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0])
            +m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]))


def inverse(x):
    # Solve the multiplication matrix against the coordinate of 1.
    a, b, c = x
    mat = [[a, c, b, Fraction(1)],
           [b, a+c, b+c, Fraction(0)],
           [c, b, a+c, Fraction(0)]]
    for k in range(3):
        pivot = next(i for i in range(k,3) if mat[i][k])
        mat[k], mat[pivot] = mat[pivot], mat[k]
        t = mat[k][k]
        mat[k] = [u/t for u in mat[k]]
        for i in range(3):
            if i != k:
                t = mat[i][k]
                mat[i] = [u-t*v for u,v in zip(mat[i],mat[k])]
    return tuple(row[3] for row in mat)


def cm_derivatives(max_n, A=A23, B=B23):
    """Derive t=-2wp/wp' by Laurent-series division, through max_n.

    wp=z^-2+sum(w[k]*z^(2k), k>=1), w1=-A/5, w2=-B/7.
    wp''=6wp^2+2A gives all remaining w[k]. Return exact derivative tuples.
    """
    count = (max_n-1)//2
    w = [ZERO]*(count+1)
    if count >= 1:
        w[1] = scale(A, Fraction(-1, 5))
    if count >= 2:
        w[2] = scale(B, Fraction(-1, 7))
    for k in range(3, count+1):
        total = ZERO
        for i in range(1, k-1):
            total = add(total, mul(w[i], w[k-1-i]))
        w[k] = scale(total, Fraction(3, (k-2)*(2*k+3)))
    # t/z=(z^2 wp)/(-z^3 wp'/2), as a power series in z^2.
    top = [ONE]+[ZERO]*count
    bottom = [ONE]+[ZERO]*count
    for k in range(1, count):
        top[k+1] = w[k]
        bottom[k+1] = scale(w[k], -k)
    t = [ONE]+[ZERO]*count
    for k in range(1, count+1):
        total = top[k]
        for i in range(1, k+1):
            total = sub(total, mul(bottom[i], t[k-i]))
        t[k] = total
    return {2*k+1: scale(x, factorial(2*k+1)) for k,x in enumerate(t)}


def lemniscate_derivatives(max_n):
    """A_n=sl^(n)(0), from D^2 x^r=r(r-1)x^(r-2)-r(r+1)x^(r+2).

    P=D^(2m)x is an odd polynomial and A_(2m+1) is its x coefficient.
    A dictionary stores only nonzero coefficients, including the alternating
    degree classes. The operation is entirely in Z[x].
    """
    p = {1: 1}
    values = {}
    for m in range((max_n-1)//2+1):
        n = 2*m+1
        values[n] = p.get(1, 0)
        if n == max_n:
            break
        nxt = {}
        for r, c in p.items():
            if r > 1:
                nxt[r-2] = nxt.get(r-2, 0)+r*(r-1)*c
            nxt[r+2] = nxt.get(r+2, 0)-r*(r+1)*c
        p = nxt
    return values


def primes_up_to(n):
    sieve = bytearray(b'\x01')*(n+1)
    sieve[:2] = b'\x00\x00'
    for p in range(2,isqrt(n)+1):
        if sieve[p]:
            sieve[p*p:n+1:p] = b'\x00'*((n-p*p)//p+1)
    return [i for i in range(2,n+1) if sieve[i]]


def vp(n, p):
    n = abs(n)
    if not n:
        raise ValueError('valuation of zero is infinite')
    if isinstance(n, Fraction):
        return vp(n.numerator,p)-vp(n.denominator,p)
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def factorial_valuation(n,p):
    v=0
    while n:
        n//=p
        v+=n
    return v


def bareiss(matrix):
    """Integer fraction-free determinant, with row pivoting."""
    a=[list(row) for row in matrix]
    n=len(a)
    sign=1
    previous=1
    for k in range(n-1):
        if not a[k][k]:
            pivot=next((j for j in range(k+1,n) if a[j][k]),None)
            if pivot is None:
                return 0
            a[k],a[pivot]=a[pivot],a[k]
            sign=-sign
        pivot=a[k][k]
        for i in range(k+1,n):
            for j in range(k+1,n):
                num=a[i][j]*pivot-a[i][k]*a[k][j]
                a[i][j],rem=divmod(num,previous)
                assert rem==0
            a[i][k]=0
        previous=pivot
    return sign*a[-1][-1]


def min_assignment(cost):
    """Exact 2^n dynamic programme for min_perm sum cost[i][perm(i)]."""
    n=len(cost)
    states={0:(0,())}
    for i in range(n):
        nxt={}
        for mask,(v,perm) in states.items():
            for j in range(n):
                if not mask & (1<<j):
                    mask2=mask|(1<<j)
                    v2=v+cost[i][j]
                    if mask2 not in nxt or v2<nxt[mask2][0]:
                        nxt[mask2]=(v2,perm+(j,))
        states=nxt
    return states[(1<<n)-1]


def chi4(n):
    return (0,1,0,-1)[n%4]


def chi23(n):
    r=pow(n%23,11,23)
    return 0 if r==0 else 1 if r==1 else -1


def ramp_coefficients(n, chi, primes=None):
    """Exact rational coefficient of log p in the weighted prime-power ramp."""
    if primes is None:
        primes=primes_up_to(n)
    out={}
    for p in primes:
        if p>=n:
            break
        cp=chi(p)
        power=p
        h=1
        coeff=Fraction(0)
        while power<n:
            coeff+=(1-cp**h)*(Fraction(n,power)-1)
            power*=p
            h+=1
        if coeff:
            out[p]=coeff
    return out
