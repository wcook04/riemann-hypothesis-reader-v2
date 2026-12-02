#!/usr/bin/env python3
"""Recompute Appendix A.4 from the elliptic differential equation, exactly.

All algebraic arithmetic uses Q(a,d), a^3=a+1 and d^2=-23.
Displayed logarithms are certified by exact rational intervals. The legacy
80-digit Decimal diagnostics are retained as an independent display check. No upstream computation outputs
are used as inputs. Run: python3 calculations/a4_chain.py
"""
from fractions import Fraction as F
from math import factorial, log, floor
from itertools import product
from decimal import Decimal, localcontext
import json
from pathlib import Path
from functools import lru_cache
import rational_intervals as iv

class C:
    __slots__=('v',)
    def __init__(self,a=0,b=0,c=0): self.v=tuple(map(F,(a,b,c)))
    @staticmethod
    def get(x): return x if isinstance(x,C) else C(x)
    def __add__(self,o):
        o=C.get(o); return C(*(a+b for a,b in zip(self.v,o.v)))
    __radd__=__add__
    def __neg__(self): return C(*(-x for x in self.v))
    def __sub__(self,o): return self+-C.get(o)
    def __rsub__(self,o): return C.get(o)+-self
    def __mul__(self,o):
        o=C.get(o); a,b,c=self.v; d,e,f=o.v
        return C(a*d+b*f+c*e,a*e+b*d+b*f+c*e+c*f,a*f+b*e+c*d+c*f)
    __rmul__=__mul__
    def inv(self):
        a,b,c=self.v
        cof=C((a+c)**2-b*(b+c),c*c-a*b,b*b-c*(a+c))
        norm=(self*cof).v
        assert norm[1:]==(0,0) and norm[0]
        return C(*(x/norm[0] for x in cof.v))
    def __truediv__(self,o): return self*C.get(o).inv()
    def __rtruediv__(self,o): return C.get(o)*self.inv()
    def __pow__(self,n):
        if n<0: return self.inv()**-n
        y=C(1);x=self
        while n:
            if n&1:y=y*x
            x=x*x;n//=2
        return y
    def __eq__(self,o):return self.v==C.get(o).v
    def __bool__(self): return any(self.v)
    def __repr__(self): return str(tuple(str(x) for x in self.v))

class K:
    __slots__=('x','y')
    def __init__(self,x=0,y=0):self.x=C.get(x);self.y=C.get(y)
    @staticmethod
    def get(v):return v if isinstance(v,K) else K(v)
    def __add__(self,o):o=K.get(o);return K(self.x+o.x,self.y+o.y)
    __radd__=__add__
    def __neg__(self):return K(-self.x,-self.y)
    def __sub__(self,o):return self+-K.get(o)
    def __rsub__(self,o):return K.get(o)+-self
    def __mul__(self,o):
        o=K.get(o);return K(self.x*o.x-23*self.y*o.y,self.x*o.y+self.y*o.x)
    __rmul__=__mul__
    def conj(self):return K(self.x,-self.y)
    def inv(self):
        v=(self.x*self.x+23*self.y*self.y).inv()
        return K(self.x*v,-self.y*v)
    def __truediv__(self,o):return self*K.get(o).inv()
    def __rtruediv__(self,o):return K.get(o)*self.inv()
    def __pow__(self,n):
        if n<0:return self.inv()**-n
        y=K(1);x=self
        while n:
            if n&1:y=y*x
            x=x*x;n//=2
        return y
    def __eq__(self,o):o=K.get(o);return self.x==o.x and self.y==o.y
    def __bool__(self):return bool(self.x) or bool(self.y)
    def rational(self):
        assert not self.y and self.x.v[1:]==(0,0),repr(self)
        return self.x.v[0]
    def __repr__(self):return f'K({self.x!r},{self.y!r})'

def det(A):
    """Fraction-free Bareiss determinant in the six-dimensional field."""
    A=[list(map(K.get,row)) for row in A]; n=len(A); prev=K(1); sign=1
    for i in range(n-1):
        if not A[i][i]:
            j=next(j for j in range(i+1,n) if A[j][i]);A[i],A[j]=A[j],A[i];sign=-sign
        pivot=A[i][i]
        for j in range(i+1,n):
            for k in range(i+1,n):A[j][k]=(pivot*A[j][k]-A[j][i]*A[i][k])/prev
            A[j][i]=K(0)
        prev=pivot
    return sign*A[-1][-1]

def mul(A,B):
    return [[sum((A[i][k]*B[k][j] for k in range(len(B))),K(0)) for j in range(len(B[0]))] for i in range(len(A))]
def transpose(A):return [list(r) for r in zip(*A)]
def adjoint(A):return [[K.get(z).conj() for z in r] for r in transpose(A)]
def mpow(A,n):
    y=[[K(i==j) for j in range(len(A))] for i in range(len(A))]
    while n:
        if n&1:y=mul(y,A)
        A=mul(A,A);n//=2
    return y

def cm_derivatives(N):
    A=C(-1321920,-2315520,-1747440); B=C(1387435392,2434707072,1837866240)
    wp={2:-A/5,4:-B/7}
    for n in range(6,N,2):
        wp[n]=6*sum((wp[i]*wp[n-2-i] for i in range(2,n-3,2)),C())/(n*(n-1)-12)
    P={0:C(1),**{j+2:c for j,c in wp.items() if j+2<N}}
    Q={0:C(1),**{j+2:-F(j,2)*c for j,c in wp.items() if j+2<N}}
    T=[]
    for n in range(N):
        T.append(P.get(n,C())-sum((q*T[n-j] for j,q in Q.items() if 0<j<=n),C()))
    tau={0:C()}
    for n in range(1,N+1):tau[n]=factorial(n)*T[n-1]
    assert tau[1]==1 and tau[3]==0 and tau[5]==-48*A and tau[7]==-2160*B
    return tau

def vp(x,p):
    x=F(x)
    if not x:raise ValueError('zero valuation')
    def vn(n):
        n=abs(n);s=0
        while n%p==0:n//=p;s+=1
        return s
    return vn(x.numerator)-vn(x.denominator)
def vp_fact(n,p):
    r=0
    while n:n//=p;r+=n
    return r
def logq(q):q=F(q);return log(abs(q.numerator))-log(q.denominator)
def real_log(x):
    """Logarithm at the real embedding a>1; Decimal at 80 digits."""
    assert not x.y
    with localcontext() as ctx:
        ctx.prec=80
        a=Decimal('1.325')
        for _ in range(12):a-=(a*a*a-a-1)/(3*a*a-1)
        value=sum(Decimal(v.numerator)/Decimal(v.denominator)*a**i for i,v in enumerate(x.x.v))
        assert value>0
        return float(value.ln())
@lru_cache(maxsize=1)
def real_alpha_interval():
    # f(x)=x^3-x-1 is strictly increasing for x in [1,2].
    lo,hi=F(1),F(2)
    for _ in range(240):
        mid=(lo+hi)/2
        if mid**3-mid-1<0:lo=mid
        else:hi=mid
    assert lo**3-lo-1<0<hi**3-hi-1
    return lo,hi

def mul_interval(x,y):
    values=[a*b for a in x for b in y]
    return min(values),max(values)

def real_log_interval(x):
    assert not x.y
    a=real_alpha_interval()
    value=iv.add(iv.point(x.x.v[0]),iv.add(iv.scale(a,x.x.v[1]),iv.scale(mul_interval(a,a),x.x.v[2])))
    assert value[0]>0
    return iv.log_interval(value)

def min_assignment(cost):
    dp={0:0}
    for row in cost:
        nd={}
        for mask,total in dp.items():
            for j,v in enumerate(row):
                if not mask>>j&1:
                    z=mask|1<<j;nd[z]=min(nd.get(z,10**20),total+v)
        dp=nd
    return dp[(1<<len(cost))-1]

def main():
    tau=cm_derivatives(33)
    a=K(C(0,1));d=K(0,1)
    b=(-a+d/K(C(-1,0,3)))/2;c=(-a-d/K(C(-1,0,3)))/2
    roots=[a,b,c]
    assert all(r**3-r-1==0 for r in roots)
    def emb(v,r):return v.v[0]+v.v[1]*r+v.v[2]*r*r
    vals={n:[emb(tau[n],r) for r in roots] for n in range(25,34,2)}
    mats={n:[[vals[n][(i-j)%3]/2 for j in range(3)] for i in range(3)] for n in vals}
    for mat in mats.values():assert mat==adjoint(mat)
    A=[[mats[25+2*(j+i)][c][b] for i in range(3) for b in range(3)] for j in range(3) for c in range(3)]
    detA=det(A).rational()
    detM25=det(mats[25]).rational()
    assert detM25!=0
    H1=detA**2/F(2**9*factorial(25)**3*factorial(27)**3*factorial(29)**3)
    squares={n:mul(mats[n],mats[n]) for n in [25,27]}
    Pi=[[sum((squares[n][i][j]/factorial(n) for n in [25,27]),K()) for j in range(3)] for i in range(3)]
    detPi=det(Pi).rational()
    assert H1>0 and detPi>0
    assert any(Pi[i][j] for i in range(3) for j in range(3) if i!=j)
    print("APPENDIX A.4: exact from x''=6x^2+2A; t=-2x/x'")
    print('tau5=',tau[5])
    print('tau25..33 coefficients integral:',all(x.denominator==1 for n in vals for x in tau[n].v))
    print('detA rational:',True,'H1 positive:',H1>0,'detPi positive:',detPi>0)
    print('H1 denominator =',H1.denominator,'detPi denominator =',detPi.denominator)
    print('M25 invertible:',detM25!=0,'; Pi nonscalar: nonzero off-diagonal entry verified.')
    print('log H1 = %.12f; log detPi = %.12f; added log determinant = %.12f'%(logq(H1),logq(detPi),3*logq(detPi)))
    ps=[5,7,11,17,19];guaranteed={}
    for p in ps:
        costs=[[floor(F((25+2*(j+i))*p,p*p-1)) for i in range(3) for b in range(3)] for j in range(3) for c in range(3)]
        gA=min_assignment(costs)
        gH=2*gA-3*sum(vp_fact(n,p) for n in [25,27,29])
        entry=min(2*floor(F(n*p,p*p-1))-vp_fact(n,p) for n in [25,27])
        guaranteed[p]=(gH,3*entry)
        print('p=%d: v(detA)=%d; min assignment=%d; v(H1)=%d guaranteed=%d; v(detPi)=%d guaranteed=%d'%(p,vp(detA,p),gA,vp(H1,p),gH,vp(detPi,p),3*entry))
    rows=[]
    diagonal_data=[]
    had_intervals=[]
    for m in [1,2,3]:
        Pm=mpow(Pi,m-1);BA=[]
        for j,n in enumerate([25,27,29]):
            block=mul(Pm,A[3*j:3*j+3])
            BA += [[x/F(2*factorial(n)) for x in row] for row in block]
        Gram=mul(adjoint(A),BA);H=H1*detPi**(3*(m-1))
        assert det(Gram).rational()==H
        # Independent expansion of every class path and every retained degree.
        direct=[[K() for _ in range(9)] for _ in range(9)]
        for degrees in product([25,27,29],*([[25,27]]*(m-1))):
            L=[[K(i==j) for j in range(3)] for i in range(3)]
            for n in degrees[1:]:L=mul(mats[n],L)
            blocks=[mul(L,mats[degrees[0]+2*i]) for i in range(3)]
            V=[[blocks[i][c][b] for i in range(3) for b in range(3)] for c in range(3)]
            gram=mul(adjoint(V),V);weight=F(1,2)
            for n in degrees:weight/=factorial(n)
            direct=[[direct[i][j]+weight*gram[i][j] for j in range(9)] for i in range(9)]
        assert direct==Gram
        had=sum(real_log(Gram[i][i]) for i in range(9))
        row={'m':m,'vectors':9,'ambient_dimension':9*2**(m-1),'log_H':logq(H),'hadamard':had,'gap':had-logq(H),'valuations':{p:{'actual':vp(H,p),'guaranteed':guaranteed[p][0]+3*(m-1)*guaranteed[p][1]} for p in ps}}
        logH_iv=iv.log_rat(H)
        had_iv=iv.point(0)
        for i in range(9):
            had_iv=iv.add(had_iv,real_log_interval(Gram[i][i]))
        gap_iv=iv.sub(had_iv,logH_iv)
        had_intervals.append(had_iv)
        for enclosure in (logH_iv,had_iv,gap_iv):
            assert enclosure[1]-enclosure[0]<F(1,10**35)
        assert iv.proves_rounding(logH_iv,['2546.10','4872.23','7198.37'][m-1])
        assert iv.proves_rounding(had_iv,['2776.09','5102.23','7428.36'][m-1])
        row['log_H_interval']=iv.decimal_interval(logH_iv,40)
        row['hadamard_interval']=iv.decimal_interval(had_iv,40)
        row['gap_interval']=iv.decimal_interval(gap_iv,40)
        diagonal_data.append({'m':m,'coefficients':[[str(v) for v in Gram[i][i].x.v] for i in range(9)]})
        print('Certified log H_%d: %s'%(m,iv.decimal_interval(logH_iv)))
        print('Certified Hadamard_%d: %s'%(m,iv.decimal_interval(had_iv)))
        print('Certified gap_%d: %s'%(m,iv.decimal_interval(gap_iv)))
        rows.append(row)
        print('m=%d dim=%d logH=%.12f Hadamard=%.12f gap=%.12f valuations=%s'%(m,row['ambient_dimension'],row['log_H'],had,row['gap'],row['valuations']))
    curvature=iv.add(iv.sub(had_intervals[2],iv.scale(had_intervals[1],2)),had_intervals[0])
    assert F(274,100)*F(1,10**44)<curvature[0]<=curvature[1]<F(275,100)*F(1,10**44)
    print('Hadamard excess second difference, scaled by 10^44:',iv.decimal_interval(iv.scale(curvature,10**44),20))
    print('Certified strictly positive second difference: 2.74e-44 < L3-2L2+L1 < 2.75e-44.')
    printed_log=['2546.10','4872.23','7198.37']
    printed_had=['2776.09','5102.23','7428.36']
    printed_actual={5:[48,84,120],7:[38,71,104],11:[18,36,54],17:[9,18,27],19:[9,18,27]}
    printed_guaranteed={5:[42,78,114],7:[30,57,84],11:[18,36,54],17:[9,18,27],19:[9,18,27]}
    for j,row in enumerate(rows):
        assert f"{row['log_H']:.2f}"==printed_log[j]
        assert f"{row['hadamard']:.2f}"==printed_had[j]
        for p in ps:
            assert row['valuations'][p]['actual']==printed_actual[p][j]
            assert row['valuations'][p]['guaranteed']==printed_guaranteed[p][j]
    print('All printed A.4 rows agree at the stated precision, including guaranteed exponents.')
    def modf(q,p):q=F(q);return q.numerator*pow(q.denominator,-1,p)%p
    def modc(x,p=7,alpha=5):return sum(modf(v,p)*pow(alpha,i,p) for i,v in enumerate(x.v))%p
    def modk(x):return (modc(x.x),modc(x.y))
    R=[[x/(7**3) for x in row] for row in Pi]
    reduction=[[modk(x) for x in row] for row in R]
    print('Pi/7^3 modulo (7,a-5), entries u+v*d with d^2=5:',reduction)
    assert reduction==[[(0,0),(0,3),(0,4)],[(0,4),(0,0),(0,3)],[(0,3),(0,4),(0,0)]]
    print('Reduced rank = 2; kernel generated by (1,1,1).')
    tracevals={n:sum(vals[n],K()).rational() for n in [25,27]}
    print('v7(trace tau25), v7(trace tau27) =',*(vp(tracevals[n],7) for n in [25,27]))
    trace_residues=[modf(tracevals[n]/(7**4),7) for n in [25,27]]
    factorial_residues=[modf(F(factorial(n),7**3),7) for n in [25,27]]
    assert trace_residues==[6,3] and factorial_residues==[3,6]
    print('Trace/7^4 residues =',trace_residues,'; factorial/7^3 residues =',factorial_residues)
    rowsum=sum(Pi[0],K()).rational()
    assert rowsum==sum(F(tracevals[n]**2,4*factorial(n)) for n in [25,27])
    print('v7(Pi row sum) =',vp(rowsum,7),'v7(detPi / row sum) =',vp(detPi/rowsum,7))
    assert modf(rowsum/(7**5),7)==6
    print('Pi row sum / 7^5 = (1/4)*(6^2/3 + 3^2/6) = 6 modulo 7.')
    a0,b0,c0=R[0]
    quotient=a0*a0+b0*b0+c0*c0-a0*b0-a0*c0-b0*c0
    assert det(R)==(a0+b0+c0)*quotient
    print('Scaled row sum valuation =',vp(rowsum/F(7**3),7),'quotient modulo 7 =',modk(quotient))
    print('v7(det(Pi/7^3)) =',vp(detPi,7)-9)
    data={'schema':'rubinstein-worked-A4/1','arithmetic':'exact fractions in Q(a,d), a^3=a+1, d^2=-23','tau':{n:[str(x) for x in tau[n].v] for n in vals},'detA':str(detA),'detM25':str(detM25),'H1':str(H1),'detPi':str(detPi),'rows':rows,'Pi_div_7_cubed_reduction':reduction,'trace_tau':{n:str(v) for n,v in tracevals.items()},'Pi_row_sum':str(rowsum),'real_alpha_interval':[str(v) for v in real_alpha_interval()],'gram_diagonals':diagonal_data,'hadamard_excess_second_difference_scaled_1e44':iv.decimal_interval(iv.scale(curvature,10**44),20),'Pi':[[{'x':[str(t) for t in x.x.v],'y':[str(t) for t in x.y.v]} for x in row] for row in Pi]}
    out=Path(__file__).with_suffix('.json');out.write_text(json.dumps(data,indent=2)+'\n')
    import hashlib
    print('Exact-data SHA-256:',hashlib.sha256(out.read_bytes()).hexdigest())
    print('All six A.4 logarithmic table cells have rational interval widths below 10^-35.')
    print('All assertions passed.')
if __name__=='__main__':main()
