# Divisibility, cancellation and the square-root bound

## 1. Step 5: the comparison has the required direction

For a positive divisor $I$ of a nonzero rational integer $\Delta$, write $|\Delta|=IC$ with $C\ge1$. Then $\log I\le\log|\Delta|$. In the central binomial example,

$$
\binom{20}{10}=184756=4(11\cdot13\cdot17\cdot19).
$$

The cofactor's lower bound $4\ge1$ gives the comparison. The current question's phrase “bound by $1$” should explicitly say “lower bound by $1$”.

For a number field $F$ of degree $m$, the condition $\Delta\in p^{e_p}\mathcal O_F$ implies $p^{me_p}\mid N_{F/\mathbb Q}(\Delta)$. If every conjugate has absolute value at most $e^U$, then

$$
m\sum_pe_p\log p\le\log|N_{F/\mathbb Q}\Delta|\le mU.
$$

An estimate at a single archimedean embedding is insufficient. The adapted paragraph correctly requires all of them.

For a Gram determinant $H$, the scalar $\sigma(H)$ need not equal the Gram determinant $H_\sigma$ of the conjugated vectors. A rational coordinate matrix gives

$$
\sigma\langle v,w\rangle=\langle\sigma^cv,\sigma w\rangle,
\qquad
|\sigma(H)|^2\le H_{\sigma^c}H_\sigma.
$$

The determinant Cauchy–Schwarz inequality supplies the scalar bound required by the product formula. The printed two-vector example attains equality. At a finite place, independent carrying matrices on the two sides of the pairing give two determinant factors and the cost $2\delta$. The complete nontrivial example in *PRODUCT-FORMULA-MODEL.md* verifies this comparison with all denominator and volume terms present.

For local rounding, the smooth gain at $p$ is accumulated before taking its floor. At $a=101,w=1,p=3$, the two active odd powers give

$$
\frac{98}{3}+\frac{74}{27}=\frac{956}{27}.
$$

Its floor is $35$; the sum of the individual floors is $34$. A negative rounded gain corresponds to multiplication by a local power to clear a denominator. The sign is consistent with the normalisation. The coarse bound for the total rounding cost gives at most $b/a=1/x$ after normalisation; it needs no prime number theorem.

**Evidence:** adapted TeX 830–895; Erdős, *Beweis eines Satzes von Tschebyschef*, pp. 194–195; the exact binomial computation in *calculations/analytic_checks.py*.

## 2. The claim about a single integer needs correction

Let $M(x)=\log x/\varphi(Q)+c_d$, so that $S_d(x)=M(x)+R(x)$. Suppose a specified positive divisor $I\mid|\Delta|$ and an error $E_{\mathrm{div}}\ge0$ satisfy

$$
\log I\ge aS_d(x)-E_{\mathrm{div}},
\qquad
\log|\Delta|\le aM(x)+at(x).
$$

Then $C=|\Delta|/I$ is a positive integer, and subtraction gives the exact inequality

$$
0\le\log C
\le a\bigl(t(x)-R(x)\bigr)+E_{\mathrm{div}}.
$$

This implies $R(x)\le t(x)+E_{\mathrm{div}}/a$. It does not force $\log C$ to be of order $at(x)$: a negative value of $R(x)$ increases the permitted cofactor.

The algebraic model $R(x)=-x^{-1/4}$ and $t(x)=x^{-1/2}$ shows the issue. This $R$ tends to zero faster than every inverse logarithmic power, so the fixed-modulus PNT bound alone would not exclude it. With $E_{\mathrm{div}}=0$, the allowance becomes $a(x^{-1/2}+x^{-1/4})$. At $x=10^8$, it is $101$ times $ax^{-1/2}$, and that ratio is unbounded as $x$ grows. This example tests the claimed inference; it is not asserted to be a prime remainder.

Moreover, a relative estimate for $\log C/\log|\Delta|$ needs a lower bound for the denominator. Such a lower bound is absent from the claimed argument. The displayed assumptions yield the inequality above and a sufficient route to the desired upper bound when the divisibility error is controlled. They supply no impossibility theorem for a single-integer construction.

The numerical sentence in the same paragraph also needs a narrower description. Exact differentiation of the lemniscate recurrence gives a 5203-digit $|A_{2001}|$. Extracting the specified powers of all 155 inert primes below $2001$ gives

$$
\frac{\log I_{2001}}{\log|A_{2001}|}
=0.5165733638277071764\ldots.
$$

The residual quotient after also extracting $2^{1000}$ has 2215 digits. The calculation does not factor it. Thus $51.7\%$ is the proportion accounted for by the extracted inert factors; further inert factors may occur in that quotient.

**Evidence:** adapted TeX 1710–1715 and Appendix A.1; *calculations/analytic_checks.py*, entries *transfer.cofactor_slack_model* and *cofactor*; the exact quoted replacement in *RETURN.json*.

## 3. The two-scale identity

The two-scale identity is exact, including the ramified prime. Let $A_0=|\Phi_a|$, $B_0=|\Phi_b|$, and $f=A_0\varphi(Q)$. For each $n$ prime to $q$, multiplication by $-n$ sends the residues in $\Phi_a$ onto the fibre congruent to $-n$ modulo $Q$. It meets $\Phi_b$ in all $B_0$ members when $n\equiv1\pmod Q$, and in none otherwise.

Starting with $A_0$ long ramps at $x_1$ and making these $B_0$ replacements gives the exact finite sum in the text. Subtracting the main term cancels $\log x_1$, $\log(x/x_1)$ and $c_1$. The restricted constant $c_d$ already cancels between $R(x)$ and $R(x_1)$. Therefore

$$
\mathrm{rem}=a\{B_0(R(x)-R(x_1))+A_0R_1(x_1)\}.
$$

Primes dividing $q$ split in the quadratic field and have zero weight. Their exclusion removes no nonzero term. At the ramified prime $d$, every power has weight $\log d$ in the unrestricted sum. Those terms must be retained, and the adapted text retains them.

The exact finite test uses $Q=3,q=12,d=23$, with $x=100$, $x_1=600$, $a=720000$, $\Phi_a=\{1,7\}$ and $\Phi_b=\{5\}$. It checks every prime-power coefficient individually, including the terms from $23$ and $23^2$. The constant coefficients cancel separately. This example tests the finite identity and does not instantiate the asymptotic construction.

**Evidence:** adapted TeX 1636–1707; *calculations/analytic_checks.py*, entry *two_scale*. The test uses exact rational coefficients of each $\log p$, rather than comparing rounded decimal sums.

## 4. The A–C cancellation

Put $L=\log b$ and $\mathcal E=faL^4$. The upper and lower covolume bounds for the same chosen independent family give

$$
nm\,\mathrm{rem}
\le(n-D)h+(3D+n)\mathcal E+2\delta.
$$

The removal of $(n-D)h$ uses both $n\le D$ and $h\ge0$. Theorem B supplies the former; the parameter estimates supply the latter. Once Theorem C has been proved for a nearly spanning family, $n\ge D/2$ suffices for the subsequent division:

$$
m\,\mathrm{rem}\le7\mathcal E+\frac{4\delta}{D}.
$$

The index estimate gives

$$
\delta\le10D\log(1+2b^2)faL^3.
$$

For $b\ge3$, $\log(1+2b^2)\le3L$, so the result is at most $127faL^4$. Taking $L\ge127$ proves (M). The source obtains $128$ by a slightly earlier enlargement, with the same final consequence. These constants and the differing intermediate inequalities agree with the current explanation.

The near-full rank hypothesis remains essential to the available proof of Theorem C: it pays for the completion to a basis. The final division by $n$ should not be used to weaken that theorem's input to half rank.

**Evidence:** adapted TeX 1720–1773; *grh/src/New/Reduction/MainInequality.lean*, especially the deduction of the main inequality; *ARITHMETIC-INTERFACES.md* records the dependency checks.

## 5. Step 10: every analytic inference

Divide (M) by $a$ and substitute the two-scale identity. Since $A_0>0$, $\log b>0$ and $A_0\le B_0\log b$, we have $B_0>0$. Division by $B_0$ yields

$$
R(x)\le\frac{\varphi(Q)(\log b)^6}{m}
+|R(x_1)|+(\log b)|R_1(x_1)|.
$$

Both signs of each distant remainder have been accounted for by absolute values. The extra factor $\log b$ comes from $A_0/B_0$.

At this stage $Q$ and $d$ are fixed. The fixed-character PNT and the tail formula give, for suitable positive $C_0,c_0$,

$$
|R(y)|\le
2C_0\left(\frac{\sqrt{\log y}}{c_0}+\frac1{c_0^2}\right)
e^{-c_0\sqrt{\log y}}.
$$

The same conclusion holds for $R_1$. A fixed exceptional zero can be absorbed in the constants and threshold. No uniformity in the growing auxiliary modulus $q$ is being used.

Given $\eta>0$, fix $\varepsilon=\min(\eta/7,1/200)$ and then an integer $B\ge24/\varepsilon$. Since $x_1=\lfloor e^{x^{\varepsilon/6}}\rfloor$, for large $x$,

$$
(\log x_1)^{-B}\le2^Bx^{-B\varepsilon/6}
\le2^Bx^{-4}\le x^{-2}.
$$

The PNT thresholds for this fixed $B,Q,d$ can therefore be met by increasing $x$. As $m\ge\sqrt x$ and $\log b\le2x^\varepsilon$,

$$
R(x)\le(64\varphi(Q)+3)x^{-1/2+6\varepsilon}.
$$

Let $t=-1/2+6\varepsilon\in(-1,0)$ and $N=\lceil y\rceil$. Nonnegative weights and increasing ramps give $S_d(y)\le S_d(N)$. Consequently

$$
R(y)\le R(N)+\frac{\log(N/y)}{\varphi(Q)}
\le\left(64\varphi(Q)+3+\frac1{\varphi(Q)}\right)y^t.
$$

Here $N^t\le y^t$, $\log(N/y)\le1/y$ and $y^{-1}\le y^t$. The fixed coefficient is eventually at most $y^\varepsilon$. Therefore

$$R(y)\le y^{-1/2+7\varepsilon}\le y^{-1/2+\eta}.$$

Every threshold may depend on $d,Q,\eta$. This pointwise dependence is compatible with the criterion, which chooses the twisting prime first and invokes its eventual estimate afterwards.

The ceiling argument is already in the adapted edition and is valid. The original outline uses a floor with correction $12/y$; the formal proof uses an absolute variation estimate with correction $26/y$. The current margin note should identify all three sources correctly. The revised note makes the adapted ceiling argument primary.

**Evidence:** adapted TeX 1777–1859; *grh/src/New/Reduction/OneSidedBound.lean*, lines 125–128, 159–181 and 200–235; *PrimeNumberTheorem.lean*, lines 217–228. Montgomery and Vaughan, *Multiplicative Number Theory I*, Corollaries 11.18–11.19, printed pp. 380–381, were checked in the coauthor-hosted Chapter 11. The exact parameter arithmetic is recorded in *calculations/analytic_checks.py*.
