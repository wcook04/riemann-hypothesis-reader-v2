# The scale required by the construction

The condition $\log b\ge127$ in the introduction is sufficient for its final absorption inequality. The pinned admissibility conditions impose a much larger scale. They do not currently give a numerical least admissible $x$.

Let $C$ denote the pinned parameter constant. Its definition is

$$C=C_{\mathrm{vac}}+(2d+6)+Q+|\gamma-\operatorname{Re}L'/L(1,\chi_d)|
 +\sum_{w\in\mu_Q^{\mathrm{prim}}}|\log|\Phi'_Q(w)||.$$

The vacuum constant $C_{\mathrm{vac}}$ is a natural number chosen from an existence theorem. Every summand after $Q+2d+6$ is nonnegative. Thus

$$C\ge Q+2d+6.$$

The admissible data require

$$10^{12}C\le\log\log b,\qquad100\log\log b\le\log x.$$

Consequently every admissible datum satisfies

$$\log x\ge10^{14}C.$$

For $Q=18480$ and $d=9239$ this gives

$$C\ge36964,\qquad\log\log b\ge3.6964\cdot10^{16},$$
$$\log x\ge3.6964\cdot10^{18},\qquad
\log_{10}x>1605326122907180055.7296.$$

In particular, $x>10^{1.60532612290718\cdot10^{18}}$. This is a necessary lower bound, not a threshold at which the construction has been completed. The source assumes these inequalities before using the final cancellation estimate; reducing the final coefficient from $127$ to $35$ does not remove them.

## An explicit conditional witness for all scalar scale inequalities

The existence proof uses $W=x^{\varepsilon/6}$ with $0<\varepsilon<1/100$ and an auxiliary natural number $n$. It asks for the following nine scalar conditions, with $y=\log x$ and $h=h(\mathbf Q(\sqrt{-d}))$:

| Condition | Logarithmic form when useful |
| --- | --- |
| $100(6\log W+1)\le y$ | $(1-100\varepsilon)y\ge100$ |
| $10^{12}C\le\log W$ | $y\ge6\cdot10^{12}C/\varepsilon$ |
| $2\cdot10^6y\le W$ | $\log(2\cdot10^6y)\le\varepsilon y/6$ |
| $2h+2\le W$ | $\log(2h+2)\le\varepsilon y/6$ |
| $n>0$ | An integer comparison |
| $n+1\le W$ | $\log(n+1)\le\varepsilon y/6$ |
| $99Qdy\le n\log W$ | $n\varepsilon/6\ge99Qd$ |
| $(5184y)^n\le W$ | $n\log(5184y)\le\varepsilon y/6$ |
| $7776yn2^n\le W$ | $\log(7776yn)+n\log2\le\varepsilon y/6$ |

Fix $\varepsilon=1/200$. Choose

$$n=20283522336001,\qquad y_0=1.2\cdot10^{15}\widehat C,$$

where $\widehat C\ge C$ is any certified upper bound for the actual pinned constant. Since $C\ge36964$, we have $\widehat C\ge36964$. The supplied script certifies every inequality at $\widehat C=36964$, with equality only in the constant bound, and proves the relevant margins increase for larger $\widehat C$. It independently enumerates the $139$ reduced primitive positive binary quadratic forms of discriminant $-9239$ for the class-number entry. Each inequality also persists as $y\ge y_0$ increases: the potentially restrictive logarithmic margins have positive derivative throughout this range. Thus every integer $x\ge\lceil\exp(y_0)\rceil$ satisfies the scalar scale conditions, conditional on the asserted bound $\widehat C\ge C$.

At the smallest possible value $36964$ of that upper-bound parameter,

$$y_0=4.43568\cdot10^{19},\qquad
\log_{10}x\ge19263913474886160668.7555\ldots.$$

This conditional witness is stronger information than a single necessary inequality: it specifies all scalar choices, their dependence on the unknown constant, and an interval certificate for each condition. It supplies no value for the missing upper bound $\widehat C$.

## The two missing numerical inputs

1. **A bounded vacuum witness.** The formal constant is selected by choice from the existence theorem for an integral vacuum with bounded conjugates. A constructive certificate for a specific vacuum, scaling integer and conjugate bound would give a usable upper bound for $C$. A lower bound such as $36964$ cannot be substituted for it.
2. **A prime-window threshold.** After the scalar conditions, the construction invokes a uniform eventual statement supplying primes in logarithmic windows for growing prime-power moduli. The source uses it through an eventual filter; the present packet does not instantiate its threshold numerically. The hypotheses needed by the construction are written explicitly in the source theorem described below.

These are independent of the simple absorption threshold $\log b\ge127$. Even a complete numerical value of $C$ would leave the prime-window input to check. A least admissible integer would require further minimisation over the arithmetic witnesses; the sufficient threshold above would not establish that minimum.

## Exact source locations and replay

At revision `72fead102f663d5c7a407964a13dc0cf9d977207`:

- [`AdmissibleData.lean`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/Data/AdmissibleData.lean), lines 45–52 and 96–106, defines $C$ and the scale inequalities.
- [`IntegralVacuum.lean`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Derivatives/Vacuum/IntegralVacuum.lean), lines 278–280, selects the vacuum constant.
- [`Existence.lean`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/Data/Existence.lean), lines 621–640, gives the nine scalar hypotheses; lines 816–829 give the additional prime-window hypothesis; lines 900–915 use the eventual prime-window theorem.

Run `python calculations/admissibility/check_scales.py`. The exact arithmetic, reduced forms and 256-bit margins are in `calculations/admissibility/scales.output.json`. No claim of a fully instantiated admissible datum or a new checked real-valued Lean theorem is made.
