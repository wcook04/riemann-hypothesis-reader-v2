#!/usr/bin/env python3
"""Independent zero-exclusion for the twists L(s, eta*chi_d), d=9239, Q=18480.

Written for adjudication, independently of return 07's generator:
 * characters evaluated directly per integer n (FLINT exact exponents), no
   residue-class grouping and no group DFT;
 * root number from the direct Gauss sum of eta and the product formula
   tau(eta chi_d) = eta(d) chi_d(f) tau(eta) tau(chi_d), tau(chi_d) = i sqrt(d);
 * different sampling: N=64 points on |s-1| = 11/10 (theirs: 48 on 17/16);
 * different exclusion criterion: a 2-D cover of the closed rectangle
   3/4<=Re s<=5/4, |Im s|<=1 by boxes on which |P| > E (direct
   nonvanishing; no winding number, no argument principle);
 * float Dirichlet-series diagnostic at Re s>1 for every character, and
   overlap with return 07's exported circle values at two of its points.

Analytic error (proof in ../theta-error-bound.md, same Cauchy/aliasing argument):
|Lambda(1+z)| <= M = 14 (q/pi)^4 on |z|<=6, and with u=r/6, t=rho/6,
E = M/(1-t) * (u^N/(1-u^N) + t^N) bounds |Lambda(1+z)-P(z)| on |z|<=rho=sqrt(17)/4.
"""
import argparse, json, math, time, hashlib, sys
from pathlib import Path
import numpy as np
from flint import acb, arb, acb_mat, acb_poly, ctx, dirichlet_char

Q, D = 18480, 9239
NPTS = 64
R_IN = arb(11) / 10
R_OUT = arb(6)
RHO = arb(17).sqrt() / 4
RET = Path(__file__).resolve().parents[1] / 'numerical' / 'theta_family'


def legendre(n):
    n %= D
    if n == 0:
        return 0
    return 1 if pow(n, (D - 1) // 2, D) == 1 else -1


def e_ball(num, den):
    return (acb(0, 2 * arb(num) / den) * arb.pi()).exp()


def primitive_chars(f):
    units = [1] if f == 1 else [n for n in range(1, f) if math.gcd(n, f) == 1]
    out = []
    for n in units:
        ch = dirichlet_char(f, n)
        if ch.conductor() == f:
            out.append(ch)
    return units, out


def run_conductor(f, args):
    t0 = time.monotonic()
    q = f * D
    c = arb.pi() / q
    units, chars = primitive_chars(f)
    E_grp = chars[0].group().exponent() if f > 1 else 1
    # exponent tables on residues mod f
    def expo(ch, r):
        if f == 1:
            return 0
        return ch.chi_exponent(r % f)
    # verify exponent convention against FLINT's own complex value on a few residues
    for ch in chars[:3]:
        for r in units[:5]:
            assert ch(r).overlaps(e_ball(expo(ch, r), E_grp)), (f, ch.number(), r)
    numbers = [ch.number() for ch in chars]
    conj = {n: (pow(n, -1, f) if f > 1 else 1) for n in numbers}
    reps = [n for n in numbers if n <= conj[n]]
    if args.only:
        reps = [n for n in reps if n in args.only]
    sel_numbers = sorted(set(reps) | {conj[n] for n in reps})
    bynum = {ch.number(): ch for ch in chars}
    # truncation
    K = math.ceil(math.sqrt(40 * q / math.pi))
    while not (c * K * K >= 40):
        K += 1
    assert 2 * c * K * K >= 1
    support = [n for n in range(1, K + 1) if math.gcd(n, q) == 1]
    tail = (-c * K * K).exp() / c
    tailball = acb(arb(0, tail), arb(0, tail))
    # sample points: ours (64 on radius 11/10) + two of return 07's (j=3, j=29 of 48 on 17/16)
    pts = [1 + R_IN * e_ball(j, NPTS) for j in range(NPTS)]
    theirs = {3: 1 + arb(17) / 16 * e_ball(3, 48), 29: 1 + arb(17) / 16 * e_ball(29, 48)}
    extra = [1 + R_IN, 1 + R_IN * e_ball(6, NPTS)]  # Dirichlet diagnostic points (also j=0, j=6)
    allpts = pts + [theirs[3], theirs[29]]
    # character tables: per selected character, exponent per support n, and Legendre
    leg = [legendre(n) for n in support]
    # twist parity a = 1 - parity(eta)  (chi_d odd)
    par = {n: 1 - bynum[n].parity() for n in sel_numbers}
    results = {}
    for a in sorted(set(par.values())):
        group = [n for n in sel_numbers if par[n] == a]
        # kernel matrices KA, KB: rows = points, cols = support n
        rows = len(allpts)
        KA = acb_mat(rows, len(support))
        KB = acb_mat(rows, len(support))
        for i, s in enumerate(allpts):
            bA = (s + a) / 2
            bB = (1 - s + a) / 2
            assert bA.real < 2 and bB.real < 2
            for k, n in enumerate(support):
                x = c * n * n
                lx = x.log()
                xa = acb(x)
                w = n if a else 1
                KA[i, k] = w * xa.gamma_upper(bA) * (-bA * lx).exp()
                KB[i, k] = w * xa.gamma_upper(bB) * (-bB * lx).exp()
        for chunk_start in range(0, len(group), 40):
            chunk = group[chunk_start:chunk_start + 40]
            C = acb_mat(len(support), len(chunk))
            Cb = acb_mat(len(support), len(chunk))
            for jj, num in enumerate(chunk):
                ch = bynum[num]
                tab = {}
                for k, n in enumerate(support):
                    r = n % f if f > 1 else 0
                    if r not in tab:
                        tab[r] = e_ball(expo(ch, n), E_grp) if f > 1 else acb(1)
                    v = tab[r] * leg[k]
                    C[k, jj] = v
                    Cb[k, jj] = v.conjugate()
            SA = KA * C
            SB = KB * Cb
            for jj, num in enumerate(chunk):
                ch = bynum[num]
                # root number: eps = tau(chi)/(i^a sqrt(q)), tau(chi)=eta(d)chi_d(f)tau(eta) i sqrt(d)
                if f > 1:
                    tau_eta = sum((e_ball(expo(ch, r), E_grp) * e_ball(r, f) for r in units), acb(0))
                    assert (abs(tau_eta) ** 2).overlaps(arb(f))
                    eta_d = e_ball(expo(ch, D % f), E_grp)
                else:
                    tau_eta, eta_d = acb(1), acb(1)
                tau_chi = eta_d * legendre(f) * tau_eta * acb(0, 1) * arb(D).sqrt()
                eps = tau_chi / (acb(0, 1) ** a * arb(q).sqrt())
                assert (abs(eps) ** 2).overlaps(arb(1))
                vals = [SA[i, jj] + tailball + eps * (SB[i, jj] + tailball) for i in range(rows)]
                bpart = {i: eps * (SB[i, jj] + tailball) for i in (0, 6)}
                results[num] = dict(a=a, eps=eps, vals=vals, bpart=bpart)
    # error bound
    M = 14 * (arb(q) / arb.pi()) ** 4
    u, t = R_IN / R_OUT, RHO / R_OUT
    assert RHO < R_IN < R_OUT
    E = M / (1 - t) * (u ** NPTS / (1 - u ** NPTS) + t ** NPTS)
    out_orbits = []
    # load return 07's exported values
    theirfile = RET / f'conductor_{f:05}.json'
    their = {r['inducing_conrey_number']: r for r in json.loads(theirfile.read_text())['results']}
    def rd(v):
        return acb(arb(v['real']), arb(v['imag']))
    for num in reps:
        res = results[num]
        vals = res['vals'][:NPTS]
        coeffs = []
        for k in range(NPTS):
            sk = acb(0)
            for j in range(NPTS):
                sk += vals[j] * e_ball(-j * k, NPTS)
            coeffs.append(sk / (NPTS * R_IN ** k))
        P = acb_poly(coeffs)
        # 2D cover of z = s-1 in [-1/4,1/4] x [-1,1]
        boxes = 0
        minlow = None
        stack = []
        nx, ny = 4, 16
        for ix in range(nx):
            for iy in range(ny):
                cx = arb(-1) / 4 + (arb(2 * ix + 1) / (2 * nx)) / 2
                cy = arb(-1) + arb(2 * iy + 1) / ny
                stack.append((cx, cy, arb(1) / (4 * nx), arb(1) / ny, 0))
        while stack:
            cx, cy, hx, hy, depth = stack.pop()
            z0 = acb(cx, cy)
            Ps = P(acb_poly([z0, 1]))
            img = Ps(acb(arb(0, hx), arb(0, hy)))
            low = abs(img).lower()
            if low > E:
                boxes += 1
                minlow = low if minlow is None or low < minlow else minlow
            else:
                if depth > 30:
                    raise RuntimeError(f'cover failed f={f} n={num}')
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        stack.append((cx + sx * hx / 2, cy + sy * hy / 2, hx / 2, hy / 2, depth + 1))
        # comparison with return 07's exported circle values (their j=3 direct, j=29 via conjugation)
        tr = their[num]
        cmp_ok = []
        for idx, j in ((NPTS, 3), (NPTS + 1, 29)):
            cmp_ok.append(bool(res['vals'][idx].overlaps(rd(tr['circle_values'][j]))))
        # same for the conjugate's values (if complex)
        cn = conj[num]
        out_orbits.append(dict(f=f, q=q, conrey=num, conjugate=cn, characters=1 if cn == num else 2,
                               twist_parity=res['a'], boxes=boxes,
                               min_box_lower=minlow.str(12, radius=False) if minlow else None,
                               margin_over_E=(minlow / E).str(8, radius=False),
                               overlap_with_their_circle_values_j3_j29=cmp_ok,
                               zero_free_rectangle=True))
    # Dirichlet-series diagnostic for every computed character (incl. conjugates)
    diag = []
    Mterms = args.dirichlet_terms
    nn = np.arange(1, Mterms + 1, dtype=np.float64)
    nint = np.arange(1, Mterms + 1, dtype=np.int64)
    legtab = np.array([legendre(n) for n in range(D)], dtype=np.float64)
    legv = legtab[nint % D]
    for num, res in results.items():
        ch = bynum[num]
        if f > 1:
            etab = np.zeros(f, dtype=np.complex128)
            for r in units:
                etab[r] = np.exp(2j * np.pi * int(expo(ch, r)) / int(E_grp))
            chiv = etab[nint % f] * legv
        else:
            chiv = legv.astype(np.complex128)
        a = res['a']
        worst = 0.0
        minsens = float('inf')
        # diagnostics at s = 2.1 (point j=0) and s = 1 + 1.1 e(6/64) (point j=6)
        for j in (0, 6):
            s_ball = pts[j]
            s = complex(float(s_ball.real.mid()), float(s_ball.imag.mid()))
            Ld = np.sum(chiv * np.exp(-s * np.log(nn)))
            sigma = s.real
            tailb = Mterms ** (1 - sigma) / (sigma - 1)
            gam = (arb(q) / arb.pi()) ** ((s_ball + a) / 2) * ((s_ball + a) / 2).gamma()
            Lt = res['vals'][j] / gam
            Ltc = complex(float(Lt.real.mid()), float(Lt.imag.mid()))
            diff = abs(Ltc - Ld)
            ok = diff <= tailb + 1e-9 + float(Lt.real.rad()) + float(Lt.imag.rad())
            worst = max(worst, diff / tailb)
            # sensitivity: changing the root number to -eps would move L by 2|B-part|/|gamma factor|
            sens = float((2 * abs(res['bpart'][j]) / abs(gam)).lower())
            minsens = min(minsens, sens / tailb)
            if not ok:
                raise RuntimeError(f'Dirichlet diagnostic failed f={f} n={num} j={j} diff={diff} tail={tailb}')
        diag.append(dict(conrey=num, worst_diff_over_tail=worst, min_sign_flip_shift_over_tail=minsens))
    return dict(f=f, q=q, K=K, support=len(support), primitive_characters=len(chars),
                orbits=len([n for n in numbers if n <= conj[n]]), orbits_checked=len(out_orbits),
                characters_in_checked_orbits=sum(o['characters'] for o in out_orbits),
                analytic_error_E=E.str(10, radius=False), tail_per_half=tail.str(5, radius=False),
                all_zero_free=all(o['zero_free_rectangle'] for o in out_orbits),
                all_overlap_with_return07=all(all(o['overlap_with_their_circle_values_j3_j29']) for o in out_orbits),
                dirichlet_diagnostic_max_diff_over_tail=max(d['worst_diff_over_tail'] for d in diag),
                dirichlet_characters_checked=len(diag),
                dirichlet_min_sign_flip_shift_over_tail=min(d['min_sign_flip_shift_over_tail'] for d in diag),
                seconds=round(time.monotonic() - t0, 1), orbits_detail=out_orbits)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--f', type=int, nargs='+', required=True)
    p.add_argument('--only', type=int, nargs='*')
    p.add_argument('--prec', type=int, default=128)
    p.add_argument('--dirichlet-terms', type=int, default=10 ** 6)
    p.add_argument('--outdir', type=Path, required=True)
    args = p.parse_args()
    ctx.prec = args.prec
    args.outdir.mkdir(parents=True, exist_ok=True)
    assert all(legendre(p_) == 1 for p_ in (2, 3, 5, 7, 11))
    for f in args.f:
        assert Q % f == 0 and f % 4 != 2
        r = run_conductor(f, args)
        r['source_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        r['precision_bits'] = args.prec
        (args.outdir / f'indep_{f:05}.json').write_text(json.dumps(r, indent=1))
        print(json.dumps({k: v for k, v in r.items() if k != 'orbits_detail'}), flush=True)


if __name__ == '__main__':
    main()
