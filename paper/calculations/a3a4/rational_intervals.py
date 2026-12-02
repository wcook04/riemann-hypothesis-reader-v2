"""Small rigorous rational enclosures for the constants in Appendix A.3.

log uses 2*atanh((x-1)/(x+1)), positive rational terms and an explicit
geometric tail. Large inputs are enclosed first at 160 binary places.
pi uses Machin's formula and alternating arctangent bounds.
log Gamma uses a 50-step shift and the standard signed Stirling remainder.
All interval endpoints are fractions. Decimal conversion is display only.
"""
from fractions import Fraction as F
from functools import lru_cache
from decimal import Decimal, localcontext, ROUND_FLOOR, ROUND_CEILING


def add(a,b):
    return a[0]+b[0],a[1]+b[1]


def neg(a):
    return -a[1],-a[0]


def sub(a,b):
    return add(a,neg(b))


def scale(a,q):
    q=F(q)
    return (q*a[0],q*a[1]) if q>=0 else (q*a[1],q*a[0])


def point(x):
    x=F(x)
    return x,x


def atanh_log_unit(x,terms=64):
    """Enclose log(x) for 1 <= x <= 2 exactly."""
    x=F(x)
    assert 1<=x<=2
    z=(x-1)/(x+1)
    z2=z*z
    power=z
    value=F(0)
    for k in range(terms):
        value+=2*power/(2*k+1)
        power*=z2
    error=2*power/((2*terms+1)*(1-z2))
    return value,value+error


@lru_cache(maxsize=None)
def log_int(n):
    assert isinstance(n,int) and n>0
    if n==1:
        return point(0)
    if n==2:
        return atanh_log_unit(F(2))
    b=n.bit_length()-1
    if b<=160:
        lo=hi=F(n,2**b)
    else:
        m=n>>(b-160)
        lo,hi=F(m,2**160),F(m+1,2**160)
    llo=atanh_log_unit(lo)[0]
    lhi=atanh_log_unit(hi)[1]
    return add((llo,lhi),scale(log_int(2),b))


def log_rat(q):
    q=F(q)
    assert q>0
    return sub(log_int(q.numerator),log_int(q.denominator))


def log_interval(x):
    assert 0<x[0]<=x[1]
    return log_rat(x[0])[0],log_rat(x[1])[1]


def atan_reciprocal(k,terms=90):
    value=F(0)
    for j in range(terms):
        value+=F((-1)**j,(2*j+1)*k**(2*j+1))
    nxt=F((-1)**terms,(2*terms+1)*k**(2*terms+1))
    return min(value,value+nxt),max(value,value+nxt)


@lru_cache(maxsize=1)
def pi_interval():
    return sub(scale(atan_reciprocal(5),16),scale(atan_reciprocal(239),4))


@lru_cache(maxsize=1)
def log_2pi():
    return add(log_int(2),log_interval(pi_interval()))


@lru_cache(maxsize=None)
def bernoulli(n):
    # Akiyama-Tanigawa; only even indices are used.
    a=[F(0)]*(n+1)
    for m in range(n+1):
        a[m]=F(1,m+1)
        for j in range(m,0,-1):
            a[j-1]=j*(a[j-1]-a[j])
    return a[0]


def log_gamma(q):
    q=F(q)
    assert q>0
    shift=50
    z=q+shift
    out=add(scale(log_rat(z),z-F(1,2)),point(-z))
    out=add(out,scale(log_2pi(),F(1,2)))
    K=25
    for k in range(1,K):
        out=add(out,point(bernoulli(2*k)/(2*k*(2*k-1)*z**(2*k-1))))
    nxt=bernoulli(2*K)/(2*K*(2*K-1)*z**(2*K-1))
    # For z>0, the remainder has the sign of and is bounded by this term.
    out=add(out,(min(F(0),nxt),max(F(0),nxt)))
    for j in range(shift):
        out=sub(out,log_rat(q+j))
    return out


def decimal_interval(x,places=30):
    unit=Decimal(1).scaleb(-places)
    result=[]
    for endpoint,rounding in zip(x,(ROUND_FLOOR,ROUND_CEILING)):
        with localcontext() as ctx:
            ctx.prec=max(places+50,100)
            ctx.rounding=rounding
            v=Decimal(endpoint.numerator)/Decimal(endpoint.denominator)
            result.append(str(v.quantize(unit,rounding=rounding)))
    return '['+', '.join(result)+']'


def proves_rounding(interval,printed):
    q=F(printed)
    digits=len(printed.split('.')[1])
    radius=F(1,2*10**digits)
    return q-radius<interval[0]<=interval[1]<q+radius
