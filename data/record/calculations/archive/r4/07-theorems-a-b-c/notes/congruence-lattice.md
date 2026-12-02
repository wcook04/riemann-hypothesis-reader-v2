# Projection denominators and the congruence quotient

Let $R$ be a Dedekind domain with fraction field $K$. Let $L$ be a full finitely
generated $R$-lattice in a finite-dimensional $K$-vector space $V$. Suppose
$V=V_1\oplus V_2$ is a decomposition defined over $K$, and let $e$ be its first
projector. In an inner-product application, take the two subspaces to be
orthogonal. Put $L_i=L\cap V_i$ and

$$C=L/(L_1\oplus L_2).$$

Both $L_i$ have the expected rank, so $C$ is a finitely generated torsion
$R$-module. Define the denominator ideal of the projector by

$$\mathfrak d(e)=\{a\in R:ae(L)\subseteq L\}.$$

Then

$$\mathfrak d(e)=\operatorname{Ann}_R(C).$$

Indeed, if $ae(L)\subseteq L$, then for $x\in L$ the vector $ae(x)$ belongs
to $L_1$, while $a(1-e)(x)=ax-ae(x)$ belongs to $L_2$. Thus
$aL\subseteq L_1\oplus L_2$, and $aC=0$. Conversely, if
$ax=x_1+x_2$ with $x_i\in L_i$, applying $e$ gives $ae(x)=x_1\in L$.
This proves the equality of ideals without any choice of a lattice basis.

After localisation at a prime of $R$, write the elementary-divisor decomposition as

$$C_{\mathfrak p}\simeq\bigoplus_iR_{\mathfrak p}/(\pi^{a_i}).$$

The least scalar denominator exponent is $\max_i a_i$, whereas the length is
$\sum_i a_i$. Consequently an integer bound $B\ge0$ with
$\operatorname{length}C_{\mathfrak p}\le B$ gives
$\pi^B e(L_{\mathfrak p})\subseteq L_{\mathfrak p}$.
Equality between the scalar exponent and the length requires further information;
it holds for a cyclic nonzero quotient.

## A family whose quotient and projector can both be written down

For $r\in\mathbb Z$, let $s=1+r^2$, $v=(1,r)^t$, $w=(-r,1)^t$ and
$L=\mathbb Z^2$. Then $v^tw=0$ and

$$S=[v\ w]=\begin{pmatrix}1&-r\\r&1\end{pmatrix},\qquad
\det S=s,\qquad
e=\frac1s\begin{pmatrix}1&r\\r&r^2\end{pmatrix}.$$

The map $L\to\mathbb Z/s\mathbb Z$, $(x,y)\mapsto y-rx$, is surjective and
has kernel $\mathbb Zv+\mathbb Zw$. To see the kernel assertion directly, if
$y-rx=st$, then

$$\frac{x+ry}{s}=x+rt\in\mathbb Z,\qquad
\frac{y-rx}{s}=t\in\mathbb Z,$$

which are the two coefficients of $(x,y)^t$ in the basis $(v,w)$. Thus
$C\simeq\mathbb Z/s\mathbb Z$ and the least scalar clearing the projector
is $s$. The integral symmetric operator $T=se=vv^t$ has eigenvalues $s$ and
$0$, which become congruent at every prime dividing $s$. Its integral
eigenlines therefore fail to give an integral direct-sum decomposition at
those primes.

At $r=2$, this is the existing $5$-denominator example in the reader. Taking
two copies gives a four-dimensional model with quotient
$(\mathbb Z/5\mathbb Z)^2$. Its index is $25$, its length at $5$ is $2$,
and its projector is already integral after multiplication by $5$. The
distinction between length and scalar denominator is visible in this example.

## Why the two local carrying matrices are chosen separately

In $\mathbb Q(i)$ let $\pi=2+i$, so $5=\pi\bar\pi$, and normalise the
valuation at $(\pi)$ by $v_\pi(\pi)=1$. Take $y=\pi^{-1}$ and the scalar
$U=\pi/\bar\pi^3$. At this place $U$ is integral, its determinant valuation
is $1$, and $Uy=\bar\pi^{-3}$ is integral. Its self-pairing nevertheless is

$$\overline{Uy}\,Uy=5^{-3},\qquad v_\pi(5^{-3})=-3.$$

Complex conjugation exchanges the two primes, so integrality in one slot
cannot be transferred to the other slot using that same scalar. At
$(\bar\pi)$ the original $y$ is already integral, and the scalar $V=1$
works there. The mixed pairing is

$$\overline{Vy}\,Uy=\bar\pi^{-4},$$

which is integral at $(\pi)$. The determinant identity for the two changes
is the mixed one, with factors $\overline{\det V}$ and $\det U$.
This is an exact scalar example of the two-place argument in Section 14;
it is independent of the automorphic construction and the choice of twists.

## Relation to Section 14

This argument explains why congruence-module lengths can control projection
denominators. The formal comparison uses an operator clearing the projection,
with a determinant bound, on integral vectors orthogonal to the specified
false-lift spaces. Its hypothesis is more specialised than this lattice model.
In particular, the elementary calculation supplies neither its Selmer estimate
nor its uniform twist selection. Those inputs are named in the revised section.

The polynomial identities, integral quotient models and Smith normal forms are
checked in `calculations/congruence_lattice.py`; its output is retained beside it.
This is an additional elementary derivation, not a statement reported as
compiled in the pinned Lean development.
