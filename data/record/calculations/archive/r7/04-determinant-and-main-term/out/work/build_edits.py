"""Edition edits for group 04 (sec-det, sec-abc, sec-sqrt, sec-seesaw). Imported by build_return.py."""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HERE / "tools"))
from edition import sections  # noqa: E402

_lines, _parts = sections((HERE / "master/Rubinstein-adapted.tex").read_text())
SEC = {n: "".join(_lines[a:b]) for n, a, b in _parts}


def span(sec, start, end):
    """Verbatim text of `sec` from the unique occurrence of `start` through the first `end` after it."""
    text = SEC[sec]
    i = text.find(start)
    assert i >= 0 and text.find(start, i + 1) < 0, (sec, start)
    j = text.find(end, i)
    assert j >= 0, (sec, end)
    return text[i:j + len(end)]


DEC = {"kind": "paper", "locator": "08-constants/out/DECISION.md, section 4 (binding cancellation-constant decision); exact arithmetic in 08-constants/out/work/adjudicate_constants.out.txt"}
ED11 = {"kind": "paper", "locator": "r6ret/11-copy-editor quoted edition edits; checked against the new master text"}

PROP = r"""

\paragraph{Retaining every error.}
\begin{proposition}[The final allowance; \status{proved here}]\label{prop:abc-final}
Keep the admissible data, and put $B_{\mathrm{aux}}=2x_1^2b^2$,
$\tau=(bx_1^2)^{-1}$ and $\eta=\tau+C_b(\tau)b^{-8}$, with $C_b$ as in
\eqref{eq:B-variable-budget}. Let $T$ be the set
of translates in \eqref{eq:B-variable-rank} for this $\tau$, and let
$y_1,\ldots,y_n$ be independent images under $T$ of the short spanning
forms of Proposition~\ref{prop:A-retained-budgets}. Then
\begin{equation}\label{eq:final-allowance}
 \frac{m\,\mathrm{rem}}{\mathcal E}\le q_A(L)+
 \frac{q_C(L)+2C_b(\tau)/L+\{b+\eta(B_{\mathrm{aux}}+b)\}/\mathcal E}{1-\eta}.
\end{equation}
Consequently
\begin{equation}\label{eq:final-six}
 m\,\mathrm{rem}\le\frac{26626949}{4562500}\mathcal E<6\mathcal E\le faL^5
 \qquad(L\ge10),
\end{equation}
and every admissible datum satisfies $m\,\mathrm{rem}<(4+10^{-5})\mathcal E$.
As $x\to\infty$ through admissible data, the upper coefficient tends to $4$.
\end{proposition}
\begin{proof}
By \eqref{eq:B-variable-rank}, $|T|D_X\le C_b(\tau)D$ and $n\ge(1-\eta)D$.
Proposition~\ref{prop:A-retained-budgets} gives
$c=n(h-m\,\mathrm{rem}+q_A(L)\mathcal E)$ and
$\delta\le|T|D_XfaL^3\le C_b(\tau)DfaL^3$ for this family. The retained form
of Theorem~C in Section~\ref{sec:thmC} gives
$c+2\delta\ge D(h-q_C(L)\mathcal E-b)-(D-n)(B_{\mathrm{aux}}+b)$; the rank of
this family need not meet the printed hypothesis of Theorem~C. Subtracting,
discarding $(n-D)h\le0$ and dividing by $n\mathcal E$ proves
\eqref{eq:final-allowance}. The sign of $\mathrm{rem}$ is not used.

The scale conditions give $x_1^2\le b$, so $19b^{-4}<\tau$. Put
$r=19x_1^2/b^3\le19/b^2$. Since $\tau-19b^{-4}=\tau(1-r)$ and
$-\log(1-r)\le2r$,
\[
 \frac{2C_b(\tau)}L\le4\Bigl(1+\frac1L+\frac{2\log x_1}L+\frac{2r}L\Bigr),
 \qquad \frac{\log x_1}{L}\le10^{-6}.
\]
Also $\eta\le2/b$, $\tau B_{\mathrm{aux}}=2b$ and $\tau b\le1$, so
$b+\eta(B_{\mathrm{aux}}+b)\le4b\le4\mathcal E/L^4$, because $a=xb$ and
$f,x\ge1$. Every term decreases in $L$, and $b=e^L\ge2^L$. At $L=10$,
$q_A(10)=1253/2500$, $q_C(10)=231/250$, $2/b\le1/512$ and
$38/(b^2L)<4\cdot10^{-6}$, so the coefficient is at most
\[
 \frac{1253}{2500}+\frac{512}{511}\Bigl(\frac{231}{250}+\frac1{2500}
   +4\Bigl(\frac{11}{10}+\frac6{10^6}\Bigr)\Bigr)
 =\frac{26626949}{4562500}<6.
\]
The scale conditions $x\ge4$, $x^{10^6}\le x_1$ and $x_1^{10^6}\le b$ give
$L\ge10^{12}\log4$. There the terms in $1/L$ total at most $18/L$, and the
coefficient is below $4+8\cdot10^{-6}+10^{-10}$. Finally
$\log x_1\le x^{\varepsilon/6}$ and $L\ge x^{\varepsilon}$, so
$\log x_1/L\to0$.
\end{proof}
The index contributes $4$ in the limit because both the per-translate cost
and the translate count are measured in the full source dimension $D_X$.
The two retained errors contribute $O(1/L)$, and completion at the missing
share $\tau$ contributes $O(L^{-4})$."""


def findings():
    F = []

    def add(section, quote, replacement, text, ev, kind="paper_revision"):
        F.append({"kind": kind, "section": section, "quote": quote, "replacement": replacement,
                  "text": text, "evidence": ev})

    # ---------------- sec-abc ----------------
    q = "Both remaining copies of $\\mathcal E$ and the doubled index allowance\nare retained in this count."
    assert q in SEC["sec-abc"]
    add("sec-abc", q, q + PROP,
        "Inserts the final-allowance proposition prop:abc-final exactly as fixed by the constants decision, adding only a pointer to the definition of $C_b$: $m\\,\\mathrm{rem}\\le(26626949/4562500)\\mathcal E<6\\mathcal E$ for $L\\ge10$ and $<(4+10^{-5})\\mathcal E$ for every admissible datum. Arithmetic rechecked here with exact fractions.",
        [DEC, {"kind": "calculation", "locator": "out/work/build_edits.py check: Fraction(1253,2500)+Fraction(512,511)*(Fraction(231,250)+Fraction(1,2500)+4*(Fraction(11,10)+Fraction(6,10**6)))=26626949/4562500"}],
        kind="correction")
    q = span("sec-abc", "For reference, the sufficient constants are listed together.", "conditions remain in force.")
    add("sec-abc", q,
        "For reference, the sufficient constants are listed together. The last two\nrows retain the size error $q_A(L)\\mathcal E$ and the per-translate index\n$D_XfaL^3$; the others use the stated Theorems~A(a) and~A(b). The thresholds\nconcern the final comparison; all earlier admissibility conditions remain in\nforce.",
        "Introduces the two new table rows as the constants decision specifies.", [DEC])
    q = " \\mathcal E+3b&2B_\\tau&L\\ge40&\\frac{1350002}{124875}<11"
    assert q in SEC["sec-abc"]
    add("sec-abc", q,
        " \\mathcal E+3b&2B_\\tau&L\\ge40&1350002/124875<11" + "\\\\\n q_C\\mathcal E+b+\\eta(B_{\\mathrm{aux}}+b)&C_b\\bigl((bx_1^2)^{-1}\\bigr)&L\\ge10&26626949/4562500<6\\\\\n q_C\\mathcal E+b+\\eta(B_{\\mathrm{aux}}+b)&C_b\\bigl((bx_1^2)^{-1}\\bigr)&\\text{admissible}&4+10^{-5}",
        "Appends the rows for the final allowance to the table of constants, as the constants decision specifies, and writes the fractions inline as in the other rows so that they are legible.", [DEC])
    add("sec-abc",
        "\\item \\emph{Index.} It has index at most $\\delta$ if there are numbers $\\delta_\\ell\\ge0$, chosen once for all finite embeddings and twists, with",
        "\\item \\emph{Index.} It has logarithmic index at most $\\delta$ if there are numbers $\\delta_\\ell\\ge0$, chosen once for all finite embeddings and twists, with",
        "The bound $\\delta$ is a real logarithmic sum, distinct from an integer lattice index (copy editor 11's edit and critique).", [ED11])
    add("sec-abc",
        "Thus its cost is uniform at all embeddings above $\\ell$, and the displayed sum is one global budget.",
        "Thus the same $\\delta_\\ell$ bounds the determinant valuations at every embedding above $\\ell$, and the displayed sum gives the global logarithmic index bound.",
        "States the quantified bound in place of a budget metaphor (copy editor 11).", [ED11])
    add("sec-abc",
        "The hypothesis $n\\ge(1-4/b^2)D$ is used in Theorem C to pay for completing the family to a basis. Once that theorem is available, the division above uses only $n\\ge D/2$.",
        "The hypothesis $n\\ge(1-4/b^2)D$ bounds the completion contribution in Theorem~C. The subsequent division uses only $n\\ge D/2$.",
        "Separates the two uses of the rank hypothesis (copy editor 11).", [ED11])
    add("sec-abc",
        "Theorem C is the analogue of ``a nonzero integer is at least $1$'' and is the hard part; its proof is outlined in Section~\\ref{sec:thmC}. The product formula by itself gives only a comparison of size with denominators. It does not produce the term $Dh$: that is the arithmetic content of Theorem C, and it is why the determinant cannot simply be replaced by some other large integer.",
        "Theorem~C plays the role of the inequality $|\\Delta|\\ge1$ for a nonzero integer $\\Delta$; its proof is outlined in Section~\\ref{sec:thmC}. The product formula alone compares size with denominators. The term $Dh$ comes from the comparison of twisted lifts and their Hecke values, so the lower bound depends on this construction as well as on the determinant being nonzero.",
        "Keeps the integer analogy, which states what the product formula does, and adopts copy editor 11's account of where $Dh$ comes from (the inverse Hecke-value ratios of Section sec:det, which contribute $-kh/(mk)$ per lift).",
        [ED11, {"kind": "paper", "locator": "sec-det, the single-lift cost table and the sum giving $D(b+\\mathcal E-h)$"}])

    # ---------------- sec-det ----------------
    add("sec-det",
        "Retaining also the smaller translate budget in Corollary~\\ref{cor:B-sharp-rank} gives $34400/999<35$. Stopping at the rank required by Theorem~C gives $18200/999<19$; using the actual completion cost gives $1350002/124875<11$.",
        "Stopping the translate recurrence of Corollary~\\ref{cor:B-sharp-rank} at the rank required by Theorem~C gives $18200/999<19$; using the actual completion cost gives $1350002/124875<11$. Retaining also the errors of Theorems~A and~C gives $6$, and $4+10^{-5}$ at the admissible scales (Proposition~\\ref{prop:abc-final}).",
        "Adds the citation of the final allowance required by the constants decision. The coefficient $35$ is no longer listed here: the decision keeps its derivation in sec-abc only.",
        [DEC], kind="correction")
    q = span("sec-det", "Corollary~\\ref{cor:B-sharp-rank} improves the translate budget as", "smaller than the $4/b^2$ allowed by Theorem~C.")
    add("sec-det", q,
        "Corollary~\\ref{cor:B-sharp-rank} improves the translate budget as well.\nIts selected family has $\\rho\\ge1-20b^{-4}$ and\n$\\delta\\le4D\\bigl(1+\\log(2b^4-38)\\bigr)faL^3$, so the doubled index\ncontributes $32+O(1/L)$ and the limiting coefficient becomes $34$;\nSection~\\ref{sec:abc} evaluates it in \\eqref{eq:sharp-main-constant}.\nIts missing share is $O(b^{-4})$, smaller than the $4/b^2$ allowed by Theorem~C.",
        "Removes the duplicate derivation of $34400/999$, which the constants decision keeps in sec-abc only, and keeps the limiting coefficient $34$ with the translate count that produces it, so that $42$ is visibly tied to the original budget (referee 09's critique).",
        [DEC, {"kind": "paper", "locator": "sec-abc, paragraph The smaller translate budget and eq:sharp-main-constant"}])
    for old, new, why in [
        ("\\subsection*{Why a Gram determinant}", "\\subsection*{Gram determinants and the product formula}", "Heading names the objects (copy editor 11)."),
        ("\\subsection*{How the vectors are built}", "\\subsection*{Source forms and theta lifts}", "Heading names the objects (copy editor 11)."),
        ("\\subsection*{How large $D$ and $n$ are}", "\\subsection*{The dimensions $D$ and $n$}", "Heading names the objects (copy editor 11)."),
        ("\\subsection*{How the inner products are used}", "\\subsection*{Archimedean and finite-place estimates}", "Heading names the estimates (copy editor 11)."),
        ("Here $h\\ge0$ is the common main amount, defined in \\eqref{eq:hmain}; its numerical value is never needed.",
         "Here $h\\ge0$ is the common main term, defined in \\eqref{eq:hmain}; the comparison uses only its sign.",
         "Uses the established name for $h$ and states the property used (copy editor 11)."),
        ("Thus upper bounds for the individual Gaussian norms from \\hyperref[step:7]{Step~7} give an upper bound for the volume. No angle between two vectors has to be computed.",
         "Thus the Gaussian squared-norm bounds from \\hyperref[step:7]{Step~7} bound the squared volume, without evaluating the off-diagonal Gram entries.",
         "Keeps squared norms and squared volume in one convention (copy editor 11)."),
        ("and the original family has covolume at most $c$. Fischer's inequality",
         "and the original family has logarithmic squared covolume at most $c$. Fischer's inequality",
         "Restates the logarithmic squared convention at the completion estimate (copy editor 11)."),
        ("The index gives their integral carrying matrices after the normalisation by $c_B$",
         "The index bounds the determinants of matrices that make these coordinates integral after normalisation by $c_B$",
         "Describes the matrices in local-lattice terms (copy editor 11)."),
        ("The index charge is proportional to $|T|\\dim S$.", "The logarithmic index bound is proportional to $|T|\\dim S$.",
         "Names the bounded quantity (copy editor 11)."),
        ("\\text{two integral carrying matrices}&2\\delta&", "\\text{two denominator-clearing matrices}&2\\delta&",
         "Describes the function of the matrices (copy editor 11)."),
        ("The index term pays for that remaining denominator.",
         "The index term $2\\delta=2\\log5$ is the logarithm of the remaining denominator $25$.",
         "Ties the sentence to the exact calculation: $G_1\\cdot49/72=1/25$ (copy editor 11; rechecked)."),
    ]:
        add("sec-det", old, new, why, [ED11])

    # ---------------- sec-sqrt ----------------
    add("sec-sqrt",
        "The level $N$ pays for the distinguished order-$a$ size terms, as shown in Section~\\ref{sec:thmA}.",
        "The normalised restriction at level $N$ contributes $-A_0a\\log N$ to logarithmic squared size; Section~\\ref{sec:thmA} compares this term with the distinguished order-$a$ contributions.",
        "Names the term that offsets the distinguished derivatives; it matches the restriction estimate $\\exp(x^{70}-(A_0a-fmr^8)\\log N)$ of sec-seesaw (copy editor 11).",
        [ED11, {"kind": "paper", "locator": "sec-seesaw, the final division and the factor $|\\sigma(c_N)|^2=N^{-A_0a+fmr^8}$"}])
    q = span("sec-sqrt", "Using also the sharper translate budget in Corollary~\\ref{cor:B-sharp-rank}", "again for $L\\ge40$.")
    add("sec-sqrt", q,
        "Stopping the translate recurrence of Corollary~\\ref{cor:B-sharp-rank} according to the completion cost gives $K=1350002/124875<11$ in \\eqref{eq:rank-budget-main-constant}, again for $L\\ge40$. Retaining also the errors of Theorems~A and~C and the full-source index gives $K=26626949/4562500<6$ for $L\\ge10$, and $K=4+10^{-5}$ for every admissible datum (Proposition~\\ref{prop:abc-final}).",
        "Applies the constants decision: the $11$ bound is no longer called the best, and the final allowance is cited. The $35$ and $19$ entries leave this list because the decision keeps them in sec-abc only.",
        [DEC], kind="correction")
    q = span("sec-sqrt", "\\paragraph{The sharper integer-cutoff estimate.}", "Each threshold is in addition to the admissibility conditions.")
    add("sec-sqrt", q,
        "\\paragraph{The sharper integer-cutoff estimate.}\nWith $L\\ge10$ and the family of Proposition~\\ref{prop:abc-final}, the same tail bounds and $L\\le2x^\\varepsilon$ give\n\\[\n \\begin{aligned}\n R(x)&\\le\\frac{26626949}{4562500}\\,\\varphi(Q)\\frac{L^5}{m}\n          +x^{-2}+2x^{\\varepsilon-2}\\\\\n &\\le\\left(\\frac{213015592}{1140625}\\varphi(Q)+3\\right)\n           x^{-1/2+5\\varepsilon}\n <(187\\varphi(Q)+3)x^{-1/2+5\\varepsilon}.\n \\end{aligned}\n\\]\nThe coefficient $213015592/1140625$ is $2^5(26626949/4562500)$; with the admissible coefficient $4+10^{-5}$ it is below $129$.\nCeiling interpolation adds only $1/\\varphi(Q)$ to this coefficient.\nTaking $\\varepsilon=\\min(\\eta/6,1/200)$ and absorbing the fixed coefficient into $y^\\varepsilon$ proves the same coefficient-one conclusion. The completion-cost stop of \\eqref{eq:rank-budget-main-constant} gives the coefficient $352$ with $L\\ge40$, and the original retained-rank estimate gives $1440$ with $L\\ge45$. Each threshold is in addition to the admissibility conditions.",
        "Propagates the final allowance to the integer-cutoff estimate: $2^5\\cdot26626949/4562500=213015592/1140625<187$ and $2^5(4+10^{-5})<129$ (exact fractions). The $608$ and $1120$ coefficients, which came from the $19$ and $35$ allowances, are dropped with them.",
        [DEC, {"kind": "calculation", "locator": "Fraction(32)*Fraction(26626949,4562500)=213015592/1140625=186.75...; Fraction(32)*(4+Fraction(1,10**5))=400001/3125"}],
        kind="correction")
    q = span("sec-sqrt", "For a general modulus $Q$ prime to $d$, let", "although it cancels from $R(x)-R(x_1)$.")
    add("sec-sqrt", q,
        "For a modulus $Q$ with an inert prime divisor, the principal Euler factors leave a nonzero constant in $\\operatorname{Re}G_Q(1)-c_d$; Section~\\ref{sec:sum} states this correction. It cancels from $R(x)-R(x_1)$ but survives in an absolute tail estimate, which is why the identification above uses the splitting of every $p\\mid Q$.",
        "Conflict A5: the general-modulus centring identity is stated once, in sec-sum (owner 02); this section now refers to it and keeps only the consequence it needs.",
        [{"kind": "paper", "locator": "_shared/CONFLICTS.md, A5"}])

    # ---------------- sec-seesaw ----------------
    q = span("sec-seesaw", "The estimates of Sections~\\ref{sec:norm} and~\\ref{sec:cm} control the size", "the concluding comparison with the classical literature is marked separately.")
    add("sec-seesaw", q,
        "The seesaw identity expresses the lifts of a Poincar\\'e series as finite sums of CM theta derivatives on definite unitary groups. The estimates of Sections~\\ref{sec:norm} and~\\ref{sec:cm} then control their size and divisibility. This section fixes the common normalisation used by Theorems~A, B and~C in Sections~\\ref{sec:thmA}--\\ref{sec:thmC}. The specialised construction in this section and the unmarked inputs in those three sections are \\status{from the Lean}; the closing paragraphs state the classical formulas and their range hypotheses, marked separately.",
        "States the mathematical use first (copy editor 11). The scope sentence about unmarked inputs is kept, since it is the only place those sections' unmarked statements are attributed.",
        [ED11])
    add("sec-seesaw", "Theorem~A charges that cost to its index bound.",
        "Theorem~A includes this colength in its logarithmic index bound.",
        "Names the algebraic quantity entering the index bound (copy editor 11).", [ED11])
    add("sec-seesaw", "These indices are part of $\\Theta_\\xi$ and may depend on the twist.",
        "These level indices are included in $\\Theta_\\xi$ and may depend on the twist.",
        "Distinguishes integral level indices from logarithmic determinant indices (copy editor 11).", [ED11])
    return F
