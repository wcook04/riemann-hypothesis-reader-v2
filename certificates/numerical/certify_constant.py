#!/usr/bin/env python3
"""Rigorous c_9239 certificate, using python-flint ball arithmetic.

Run: python3 certify_constant.py --output constant_certificate

All primitive inducing characters with conductor f | 18480 are enumerated.
Their completed L-functions and derivatives are evaluated by the theta
functional equation, with explicit Gaussian-tail and complex-step bounds.
Group DFTs share the real kernels between characters of the same conductor.
See certificate_method.md for the proof and the error budget.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import sys
import time
from pathlib import Path

import flint
from flint import acb, acb_series, arb, ctx, dirichlet_char, fmpz

Q = 18480
D = 9239
PHI_Q = 3840
FACTORS = (2, 3, 5, 7, 11)


def divisors(n):
    return [j for j in range(1, n + 1) if n % j == 0]


def character_dimensions(f):
    """Cyclic factors in the same order as FLINT's character index."""
    ds = []
    q = f
    v = 0
    while q % 2 == 0:
        q //= 2
        v += 1
    if v == 2:
        ds += [2]
    elif v >= 3:
        ds += [2, 2 ** (v - 2)]
    for p in (3, 5, 7, 11):
        if q % p == 0:
            ds.append(p - 1)
            q //= p
    assert q == 1
    return ds


def decode_index(i, dims):
    result = []
    for d in reversed(dims):
        result.append(i % d)
        i //= d
    assert i == 0
    return list(reversed(result))


def group_data(f):
    dims = character_dimensions(f)
    size = math.prod(dims)
    residues = [1] if f == 1 else [r for r in range(1, f) if math.gcd(r, f) == 1]
    chars = {r: dirichlet_char(f, r) for r in residues}
    by_index = [None] * size
    lookup = {}
    for r, ch in chars.items():
        i = ch.index()
        assert 0 <= i < size and by_index[i] is None
        by_index[i] = r
        lookup[r % f if f > 1 else 0] = i
    assert len(chars) == size and all(r is not None for r in by_index)
    # Independently check the index convention on enough generators to
    # determine every character. Character exponents are exact integers.
    generators = []
    stride = size
    for d in dims:
        stride //= d
        generators.append((stride, d))
    for ch in chars.values():
        coords = decode_index(ch.index(), dims)
        exponent = ch.group().exponent()
        for coord, (idx, d) in zip(coords, generators):
            observed = ch.chi_exponent(by_index[idx])
            assert observed == (coord * (exponent // d)) % exponent
    primitives = [ch for ch in chars.values() if ch.conductor() == f]
    return dims, by_index, lookup, primitives


def positive_dft(values, dims):
    """Sum with exp(+2*pi*i*j*k/d), unnormalised on every cyclic factor."""
    result = list(values)
    size = len(result)
    stride = 1
    for d in reversed(dims):
        block = d * stride
        for start in range(0, size, block):
            for offset in range(stride):
                v = [result[start + offset + j * stride] for j in range(d)]
                v = acb.dft(v, inverse=True)
                for j in range(d):
                    result[start + offset + j * stride] = v[j] * d
        stride *= d
    assert stride == size
    return [acb(v) for v in result]


def primitive_root_numbers(f, dims, by_index, chars):
    if f == 1:
        return {0: acb(1)}
    v = [(acb(0, arb(2 * r) / f) * arb.pi()).exp() for r in by_index]
    gauss = positive_dft(v, dims)
    root = {}
    for ch in chars:
        a = ch.parity()
        eps = gauss[ch.index()] / (acb(0, 1) ** a * arb(f).sqrt())
        # Gauss-sum norm is f for a primitive character. This verifies
        # the convention and encloses the root number with |eps| = 1.
        assert (eps.real ** 2 + eps.imag ** 2).contains(1)
        root[ch.index()] = eps
    return root


def enclose_gamma_parameter_derivative(x, b, h):
    """Enclose d/db Gamma(b,x), for b=0 or 1/2, using complex step.

    |sin(h log t)/h - log t| <= h^2 |log t|^3 / 6.
    Integral from x to 1 is bounded by log(1/x)^4/4; from 1 to
    infinity by integral e^-t t^3 dt <= 6, for 0 <= b <= 1.
    """
    v = acb(x).gamma_upper(acb(b, h)).imag / h
    if x < 1:
        u = -x.log()
        bound = u ** 4 / 4 + 6
    else:
        # If an interval overlaps 1, use a valid (slightly larger) bound.
        u = x.log()
        bound = u ** 4 / 4 + 6 if not (x >= 1) else arb(6)
    err = h * h * bound / 6
    return v + arb(0, err)


def kernel_transform(f, q, quadratic, dims, lookup, required_parities, args):
    """Completed-L half-sums and their s derivatives, indexed by chi_f."""
    size = math.prod(dims)
    c = arb.pi() / q
    # This float supplies a proposal only. The following ball inequality
    # verifies that the chosen integer has the required exact property.
    N = math.ceil(math.sqrt(args.cutoff * q / math.pi))
    while not (c * N * N >= args.cutoff):
        N += 1
    assert c * N * N >= 1
    assert 2 * c * N * N >= 1  # n exp(-c n^2) decreases beyond N.
    h = arb(2) ** (-args.step_bits)
    A = {a: [[arb(0) for _ in range(size)] for _ in range(4)] for a in required_parities}
    used = 0
    for n in range(1, N + 1):
        idx = lookup.get(n % f if f > 1 else 0)
        if idx is None:
            continue
        weight = quadratic[n % D] if q != f else 1
        if not weight:
            continue
        used += 1
        x = c * n * n
        logx = x.log()
        ex = (-x).exp()
        g0 = x.gamma_upper(0)
        gh = arb.pi().sqrt() * x.sqrt().erfc()
        dh = enclose_gamma_parameter_derivative(x, arb(1) / 2, h)
        ih = gh / x.sqrt()
        jh = (dh - logx * gh) / x.sqrt()
        if 0 in A:
            d0 = enclose_gamma_parameter_derivative(x, arb(0), h)
            vals = (ih, jh / 2, g0, (d0 - logx * g0) / 2)
            for acc, v in zip(A[0], vals):
                acc[idx] += weight * v
        if 1 in A:
            # At b=1, Gamma(1,x)=exp(-x) and
            # d/db Gamma(1,x)=exp(-x)log(x)+Gamma(0,x).
            i1 = ex / x
            j1 = g0 / x
            vals = (n * i1, n * j1 / 2, n * ih, n * jh / 2)
            for acc, v in zip(A[1], vals):
                acc[idx] += weight * v
    transforms = {a: [positive_dft(acc, dims) for acc in arrays] for a, arrays in A.items()}
    # One half of Lambda has tail <= e^(-c N^2)/(2c). Each half of
    # Lambda' includes the factor 1/2, so its tail is at most half this.
    tail = (-c * N * N).exp() / (2 * c)
    tail_d = tail / 2
    for a, arrays in transforms.items():
        for j, arr in enumerate(arrays):
            err = tail if j in (0, 2) else tail_d
            ball = acb(arb(0, err), arb(0, err))
            for k in range(size):
                arr[k] += ball
    return transforms, {
        "q": q,
        "N": N,
        "used_n": used,
        "c_N_squared": str(c * N * N),
        "Lambda_half_tail_bound": str(tail),
        "Lambda_prime_half_tail_bound": str(tail_d),
    }


def evaluate_logderivatives(f, q, primitives, roots, transforms, twisted):
    result = {}
    for ch in primitives:
        idx = ch.index()
        a = (1 - ch.parity()) if twisted else ch.parity()
        eps = roots[idx]
        if twisted and f != 1:
            eps *= ch((-D) % f)
        AA, Ader, BB, Bder = transforms[a]
        lam = AA[idx] + eps * BB[idx].conjugate()
        lamp = Ader[idx] - eps * Bder[idx].conjugate()
        assert not lam.contains(0), (f, ch.number(), "denominator includes zero", str(lam))
        logder = lamp / lam - (arb(q) / arb.pi()).log() / 2 - arb((1 + a) / 2).digamma() / 2
        # Convert the completed value into L(1,chi), retaining an
        # independent nonvanishing check suitable for the saved ledger.
        gamma = arb((1 + a) / 2).gamma()
        scale = (arb(q) / arb.pi()) ** (arb(1 + a) / 2)
        lvalue = lam / (scale * gamma)
        assert not lvalue.contains(0)
        result[ch.number()] = (logder, lvalue, lam, lamp)
    return result


def ball_json(z):
    z = acb(z)
    return {"real": z.real.str(55, more=True), "imag": z.imag.str(55, more=True)}


def ball_read(row):
    return acb(arb(row["real"]), arb(row["imag"]))


def certify_conductor(f, quadratic, args, out):
    start = time.monotonic()
    dims, residues, lookup, primitives = group_data(f)
    roots = primitive_root_numbers(f, dims, residues, primitives)
    if not primitives:
        raise ValueError(f"no primitive characters at {f}")
    parities = {ch.parity() for ch in primitives}
    twisted_transform, twisted_meta = kernel_transform(
        f, f * D, quadratic, dims, lookup, {1-a for a in parities}, args)
    twisted = evaluate_logderivatives(f, f * D, primitives, roots, twisted_transform, True)
    if f > 1:
        plain_transform, plain_meta = kernel_transform(f, f, quadratic, dims, lookup, parities, args)
        plain = evaluate_logderivatives(f, f, primitives, roots, plain_transform, False)
    else:
        plain = {}
        plain_meta = None
    rows = []
    for ch in primitives:
        r = ch.number()
        tw, value_tw, _, _ = twisted[r]
        un = plain[r][0] if f > 1 else acb(0)
        rows.append({
            "conductor": f,
            "conrey_number": r,
            "group_index": ch.index(),
            "parity": ch.parity(),
            "order": ch.order(),
            "root_number": ball_json(roots[ch.index()]),
            "twisted_conductor": f * D,
            "twisted_L_at_1": ball_json(value_tw),
            "twisted_log_derivative": ball_json(tw),
            "untwisted_L_at_1": ball_json(plain[r][1]) if f > 1 else None,
            "untwisted_log_derivative": ball_json(un) if f > 1 else None,
            "difference": ball_json(tw-un),
        })
    # Every non-real character appears with its conjugate. Check their
    # independently computed balls overlap after conjugation.
    by_r = {r["conrey_number"]: r for r in rows}
    for r in rows:
        rr = pow(r["conrey_number"], -1, f) if f > 1 else 1
        assert rr in by_r
        for key in ("difference", "twisted_log_derivative", "twisted_L_at_1"):
            assert ball_read(r[key]).overlaps(ball_read(by_r[rr][key]).conjugate())
    payload = {
        "schema": "rubinstein-centring-conductor-certificate/1",
        "precision_bits": args.precision,
        "step_bits": args.step_bits,
        "gaussian_cutoff": args.cutoff,
        "f": f,
        "dimensions": dims,
        "primitive_characters": len(primitives),
        "twisted": twisted_meta,
        "untwisted": plain_meta,
        "elapsed_seconds": time.monotonic() - start,
        "rows": rows,
    }
    target = out / f"conductor_{f:05}.json"
    target.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"f={f:5} primitive={len(primitives):4} n={twisted_meta['used_n']:5} seconds={payload['elapsed_seconds']:.2f}", flush=True)
    return payload


def native_crosschecks(payloads, out):
    """Compare independent Arb Hurwitz-jet evaluations at small moduli."""
    ctx.cap = 2
    checks = []
    # The q=9239 direct jet evaluates the quadratic twist of f=1.
    if 1 in payloads:
        jet = acb_series([1, 1]).dirichlet_l(dirichlet_char(D, D-1))
        native = jet[1] / jet[0]
        ours = ball_read(payloads[1]["rows"][0]["twisted_log_derivative"])
        assert native.overlaps(ours)
        checks.append({"q": D, "conrey_number": D-1, "native": ball_json(native), "batched": ball_json(ours), "overlap": True})
    # Small and large inducing conductors test both parities and complex
    # characters without ever invoking a huge-modulus native Hurwitz sum.
    for f in (3, 4, 5, 8, 16, 15, 77, Q):
        if f not in payloads:
            continue
        for row in payloads[f]["rows"][:2]:
            ch = dirichlet_char(f, row["conrey_number"])
            jet = acb_series([1, 1]).dirichlet_l(ch)
            native = jet[1] / jet[0]
            ours = ball_read(row["untwisted_log_derivative"])
            assert native.overlaps(ours), (f, row["conrey_number"], str(native), str(ours))
            checks.append({"q": f, "conrey_number": row["conrey_number"], "native": ball_json(native), "batched": ball_json(ours), "overlap": True})
    (out / "independent_hurwitz_jet_checks.json").write_text(json.dumps(checks, indent=2) + "\n")
    return checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("constant_certificate"))
    parser.add_argument("--precision", type=int, default=192)
    parser.add_argument("--step-bits", type=int, default=40)
    parser.add_argument("--cutoff", type=int, default=80)
    parser.add_argument("--conductors", help="comma-separated pilot conductors; omit for the complete certificate")
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    ctx.prec = args.precision
    args.output.mkdir(parents=True, exist_ok=True)
    assert fmpz(D).is_prime()
    assert Q == 16 * 3 * 5 * 7 * 11
    assert 8 * 2 * 4 * 6 * 10 == PHI_Q
    assert pow(2, (D-1)//2, D) == 1
    assert all(pow(p, (D-1)//2, D) == 1 for p in FACTORS)
    quadratic = [0] + [1 if pow(n, (D-1)//2, D) == 1 else -1 for n in range(1, D)]
    fs = [f for f in divisors(Q) if f % 4 != 2]
    if args.conductors:
        fs = [int(s) for s in args.conductors.split(",")]
    started = time.monotonic()
    payloads = {}
    for f in fs:
        path = args.output / f"conductor_{f:05}.json"
        if args.resume and path.exists():
            row = json.loads(path.read_text())
            assert row["schema"] == "rubinstein-centring-conductor-certificate/1" and row["f"] == f
            assert row["precision_bits"] == args.precision
            assert row["step_bits"] == args.step_bits and row["gaussian_cutoff"] == args.cutoff
            payloads[f] = row
            print(f"resumed f={f}", flush=True)
        else:
            payloads[f] = certify_conductor(f, quadratic, args, args.output)
    checks = native_crosschecks(payloads, args.output)
    all_rows = [row for f in fs for row in payloads[f]["rows"]]
    total = sum((ball_read(row["difference"]) for row in all_rows), acb(0))
    c = (total - arb.const_euler() - 1) / PHI_Q
    assert c.imag.contains(0)
    full = not args.conductors
    if full:
        assert len(all_rows) == PHI_Q
        assert sum(row["order"] <= 2 for row in all_rows) == 64
    summary = {
        "schema": "rubinstein-centring-certificate/1",
        "complete": full,
        "Q": Q,
        "d": D,
        "phi_Q": PHI_Q,
        "characters_checked": len(all_rows),
        "primitive_conductors": len(fs),
        "all_denominators_certified_nonzero": True,
        "all_conjugate_pairs_overlap": True,
        "native_Hurwitz_jet_crosschecks": len(checks),
        "precision_bits": args.precision,
        "complex_step_h": f"2^-{args.step_bits}",
        "gaussian_cutoff": args.cutoff,
        "c_ball": ball_json(c),
        "elapsed_seconds": time.monotonic()-started,
        "python_version": platform.python_version(),
        "python_flint_version": flint.__version__,
        "FLINT_version": flint.__FLINT_VERSION__,
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
