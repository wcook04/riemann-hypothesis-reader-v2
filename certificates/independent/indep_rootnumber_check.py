#!/usr/bin/env python3
"""Root-number and character-convention check by split-point independence.

For primitive chi of conductor q, parity a, c = pi/q and any w > 0,
  Lambda(s) = w^b  sum chi(n) n^a I_b(c n^2 w)
            + eps w^{-b'} sum conj(chi)(n) n^a I_{b'}(c n^2 / w),
with b = (s+a)/2, b' = (1-s+a)/2, I_b(x) = x^{-b} Gamma(b, x).
The right side is independent of w exactly when eps is the root number
(and chi is the primitive character the sums use). Comparing w = 1 and
w = 5/4 at two points bounds |eps_computed - eps_true| for every one of
the 3840 twists eta*chi_9239. Root numbers computed as in indep_zero_free.py.
"""
import argparse, json, math, time
from pathlib import Path
from flint import acb, arb, acb_mat, ctx, dirichlet_char

Q, D = 18480, 9239


def legendre(n):
    n %= D
    return 0 if n == 0 else (1 if pow(n, (D - 1) // 2, D) == 1 else -1)


def e_ball(num, den):
    return (acb(0, 2 * arb(num) / den) * arb.pi()).exp()


PERTURB = None


def run(f):
    t0 = time.monotonic()
    q = f * D
    c = arb.pi() / q
    units = [1] if f == 1 else [n for n in range(1, f) if math.gcd(n, f) == 1]
    chars = [ch for ch in (dirichlet_char(f, n) for n in units) if ch.conductor() == f]
    E = chars[0].group().exponent() if f > 1 else 1
    expo = (lambda ch, r: int(ch.chi_exponent(r % f))) if f > 1 else (lambda ch, r: 0)
    K = math.ceil(math.sqrt(50 * q / math.pi))
    while not (c * K * K >= 50):
        K += 1
    support = [n for n in range(1, K + 1) if math.gcd(n, q) == 1]
    wmin = arb(4) / 5
    tail = 2 * (-(wmin * c) * K * K).exp() / (wmin * c)
    tb = acb(arb(0, tail), arb(0, tail))
    pts = [acb(arb(6) / 5, arb(3) / 5), acb(arb(9) / 10, arb(-4) / 5)]
    ws = [arb(1), arb(5) / 4]
    leg = [legendre(n) for n in support]
    out = []
    for a in (0, 1):
        group = [ch for ch in chars if 1 - ch.parity() == a]
        if not group:
            continue
        # rows: (point, w, half)
        rowsA, rowsB = [], []
        for s in pts:
            bA, bB = (s + a) / 2, (1 - s + a) / 2
            for w in ws:
                rA, rB = [], []
                for n in support:
                    xA = c * n * n * w
                    xB = c * n * n / w
                    nn = n if a else 1
                    rA.append(nn * acb(xA).gamma_upper(bA) * (-bA * xA.log()).exp())
                    rB.append(nn * acb(xB).gamma_upper(bB) * (-bB * xB.log()).exp())
                rowsA.append((acb(w) ** bA, rA))
                rowsB.append((acb(w) ** (-bB), rB))
        KA = acb_mat([r for _, r in rowsA])
        KB = acb_mat([r for _, r in rowsB])
        for st in range(0, len(group), 60):
            chunk = group[st:st + 60]
            C = acb_mat(len(support), len(chunk))
            Cb = acb_mat(len(support), len(chunk))
            for j, ch in enumerate(chunk):
                tab = {}
                for k, n in enumerate(support):
                    r = n % f
                    if r not in tab:
                        tab[r] = e_ball(expo(ch, n), E)
                    C[k, j] = tab[r] * leg[k]
                    Cb[k, j] = C[k, j].conjugate()
            SA, SB = KA * C, KB * Cb
            for j, ch in enumerate(chunk):
                if f > 1:
                    tau = sum((e_ball(expo(ch, r), E) * e_ball(r, f) for r in units), acb(0))
                    eta_d = e_ball(expo(ch, D % f), E)
                else:
                    tau, eta_d = acb(1), acb(1)
                eps = eta_d * legendre(f) * tau * acb(0, 1) * arb(D).sqrt() / (acb(0, 1) ** a * arb(q).sqrt())
                if PERTURB == 'neg':
                    eps = -eps
                elif PERTURB == 'conj':
                    eps = eps.conjugate()
                worst_eps_err = arb(0)
                for p in range(len(pts)):
                    i1, i2 = 2 * p, 2 * p + 1
                    A1 = rowsA[i1][0] * (SA[i1, j] + tb); A2 = rowsA[i2][0] * (SA[i2, j] + tb)
                    B1 = rowsB[i1][0] * (SB[i1, j] + tb); B2 = rowsB[i2][0] * (SB[i2, j] + tb)
                    diff = (A2 - A1) + eps * (B2 - B1)
                    G = abs(B2 - B1).lower()
                    assert G > 0, (f, ch.number(), 'insensitive')
                    # (eps_true - eps)(B2-B1) = diff  =>  |eps_true - eps| <= |diff|/|B2-B1|
                    bound = abs(diff).upper() / G
                    worst_eps_err = max(worst_eps_err, bound)
                out.append((ch.number(), float(worst_eps_err)))
    return dict(f=f, q=q, K=K, characters=len(chars), checked=len(out),
                max_eps_error_bound=max(e for _, e in out), seconds=round(time.monotonic() - t0, 1))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--f', type=int, nargs='+', required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--perturb', choices=['neg', 'conj'])
    args = p.parse_args()
    PERTURB = args.perturb
    ctx.prec = 128
    args.out.mkdir(parents=True, exist_ok=True)
    for f in args.f:
        r = run(f)
        (args.out / f'eps_{f:05}.json').write_text(json.dumps(r))
        print(json.dumps(r), flush=True)
