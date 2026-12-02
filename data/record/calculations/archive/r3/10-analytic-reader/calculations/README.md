# Calculation record

Run each command from the extracted return directory. The scripts do not require the original packet or a network connection. The numerical dependencies are SymPy 1.14.0 and mpmath 1.3.0; their versions and the actual Python version are recorded under validation/. The other modules are from the Python standard library.

| Script | Saved output | What is checked |
| --- | --- | --- |
| analytic_reader_checks.py | analytic_reader_checks.output.txt | Laplace-transform examples, the exact mixed Gram matrices, scale comparison, the lemniscatic integer recurrence and the finite extraction at order 2001. |
| cm_period_checks.py | cm_period_checks.output.txt | Gaussian translation, Cauchy optimisation, the period-factor cancellation, local valuation examples and exact cubic-field arithmetic for all five Appendix A.3 table rows. |
| analytic_reader_linear_models.py | analytic_reader_linear_models.output.txt | Common-multiplier countermodel, two places above 5, the two-slot denominator cost and a rational three-class chain model. |
| seesaw-forms-models.py | seesaw-forms-models.output.json | Finite scalar averages, local determinant costs, group-moment identities, the termwise counterexample and a greedy contraction. |

## Commands

    python3 calculations/analytic_reader_checks.py
    python3 calculations/cm_period_checks.py
    python3 calculations/analytic_reader_linear_models.py
    python3 calculations/seesaw-forms-models.py

Each command also has its own command file. All four completed with exit status zero when rerun from the assembled return folder.

## The lemniscatic recurrence

For $x=\operatorname{sl}(z)$, the equations $(x')^2=1-x^4$ and $x''=-2x^3$ give

$$D_z^2x^r=r(r-1)x^{r-2}-r(r+1)x^{r+2}.$$

Starting with the polynomial $x$ and applying this operator $m$ times, the coefficient of $x$ is the derivative $A_{2m+1}$ at the origin. This computes the integers directly, without floating point arithmetic or numerical differentiation. It reaches $A_{2001}$, an integer with 5203 decimal digits.

All 155 primes $p<2001$ with $p\equiv3\pmod4$ have the tested valuation $\lfloor2001p/(p^2-1)\rfloor$. Dividing by these powers and by $2^{1000}$ gives an integer cofactor with 2215 decimal digits. The output reproduces:

| Quantity | Decimal logarithm |
| --- | ---: |
| $A_{2001}^2$ | 23959.011570031357668499723749512018 |
| Extracted $P_{2001}$ | 13762.881561837944881402805325188657 |
| $C_{2001}^2$ | 10196.130008193412787096918424323361 |
| $2001!$ | 13214.125752848390489718783420129890 |

The script also checks the inert factor $211$ in $A_{17}$ and the divisor $8101$ of the larger cofactor. It does not factor that cofactor or reproduce an exhaustive scan of primes below ten million.

## Exact and decimal parts

Integer, rational, matrix and symbolic identities are exact. The cubic-field script represents numbers by rational triples modulo $\alpha^3-\alpha-1$ and computes field norms through the determinant of multiplication. Decimal logarithms are evaluated afterwards.

The independent Gamma and three-class eta expressions for $L'/L(1,\chi_{23})$ agree beyond 75 decimal digits. The eta product is truncated in a rapidly convergent region. These checks reproduce constants and table entries; they are not interval certificates.

The three-class rational chain model deliberately uses small rational entries and degrees 2 and 3. It verifies the determinant-multiplier mechanism, not the numerical CM entries and degrees 25 and 27 of Appendix A.4. The greedy example likewise illustrates the abstract recurrence rather than instantiating the large arithmetic parameters.

No script runs Lean or claims a new formal verification.
