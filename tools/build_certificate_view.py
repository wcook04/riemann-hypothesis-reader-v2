"""Bind the released numerical certificates to the phrases that discuss them."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import shutil


BINDINGS = {
    "twists": {
        "expansions": ["intro-certificates", "density-prime-9239-certificate"],
        "records": ["01-n027", "02-n057"],
    },
    "remainder": {
        "expansions": ["intro-certificates", "sum-finite-remainder-certificate"],
        "records": ["02-n024"],
    },
    "theta": {
        "expansions": ["cm-theta-valuations", "cm-elliptic-census"],
        "records": ["03-n049"],
    },
    "cofactor": {
        "expansions": ["abc-integer-model", "r7-06-a1"],
        "records": ["06-n010"],
    },
    "density": {
        "expansions": ["density-explicit-bound"],
        "records": ["02-n063"],
    },
}

RECEIPT = "certificates/verification.json"


def read(path):
    return json.loads(path.read_bytes())


def checked_cards(root):
    r = read(root / RECEIPT)
    generated = r["end_to_end_regeneration"]
    secondary = r["independent_rectangle_replay"]
    deposited = r["deposited_input_replay"]
    examples = r["exact_examples"]
    density = r["density_comparison"]
    family_path = "certificates/" + secondary["result_file"]
    family = read(root / family_path)
    if hashlib.sha256((root / family_path).read_bytes()).hexdigest() != secondary["result_file_sha256"]:
        raise ValueError("Independent orbit receipt does not match its published digest")
    if not generated["regenerated_inputs"] or not generated["all_winding_numbers_zero"]:
        raise ValueError("Fresh zero-exclusion replay is incomplete")
    if secondary["orbits"] != generated["conjugation_orbits"] or secondary["characters"] != generated["characters"]:
        raise ValueError("The two numerical families disagree about coverage")
    if not examples["composite"] or examples["gcd_with_primorial"] != "1":
        raise ValueError("Published cofactor evidence changed")
    cofactor_path = "paper/calculations/cofactor/Cstarstar.txt"
    digits = (root / cofactor_path).read_bytes().strip()
    if hashlib.sha256(digits).hexdigest() != examples["cofactor_decimal_sha256"] or len(digits) != examples["lemniscate_cofactor_digits"]:
        raise ValueError("Published cofactor and its certificate disagree")
    for path, expected in r["verification_program_sha256"].items():
        if hashlib.sha256((root / path).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Rerun the numerical verification for {path}")

    total = sum(examples[k] for k in ("theta_valuation_zero", "theta_valuation_one", "theta_undetermined"))
    d, q = family["d"], family["Q"]
    lo, hi = generated["range"]
    exponent = density["first_decimal_exponent_passing_printed_bound"]
    return {
        "twists": {
            "title": f"A zero-free box at d = {d}",
            "input": f"All {generated['characters']:,} characters modulo {q:,}, twisted by the quadratic character of {d}.",
            "check": f"The contour replay enclosed {generated['contour_segments']:,} boundary segments for {secondary['orbits']:,} conjugation orbits. A second program covered the rectangle with {secondary['boxes']:,} interval boxes.",
            "result": f"Every winding number was zero. All {secondary['characters']:,} twists are zero-free for Re s ≥ ¾ and |Im s| ≤ 1. The Euler product covers the part to the right of the tested rectangle.",
            "command": "python certificates/replay.py --regenerate --independent",
            "source": "certificates/replay.py", "evidence": family_path, "evidenceLabel": "Results for every orbit",
        },
        "remainder": {
            "title": "The remainder between prime-sum cutoffs",
            "input": f"The prime sum at d = {d}, its centring constant, and {deposited['cutoffs']:,} cutoffs from {lo:,} to {hi:,}.",
            "check": f"The sieve regenerated the cutoff values. Monotonicity of the weighted prime count bounds the remainder throughout all {generated['covered_intervals']:,} intervals between them.",
            "result": f"√y |R(y)| < {generated['strict_remainder_bound']} for every real y in this finite range. The eventual estimate in the paper requires a separate argument.",
            "command": "python certificates/replay.py --regenerate",
            "source": "certificates/numerical/continuous_remainder_bound.py",
            "evidence": "certificates/numerical/dense_remainder.output.json", "evidenceLabel": "All prime-sum cutoffs",
        },
        "theta": {
            "title": "Which theta derivatives are settled?",
            "input": f"At d = {d}, there are {total:,} pairs of an even order up to 480 and an inert prime up to 71.",
            "check": "For orders divisible by p + 1, the program evaluates the factorial-valuation formula using integer division.",
            "result": f"{examples['theta_valuation_zero']:,} derivatives are units and {examples['theta_valuation_one']:,} have valuation one. The other {examples['theta_undetermined']:,} pairs still require an algebraic identification of the initial value θ″(0).",
            "command": "python certificates/check_examples.py",
            "source": "certificates/check_examples.py",
        },
        "cofactor": {
            "title": "The composite lemniscate cofactor",
            "input": "The integer recurrence for derivative order 2001 and the two known split prime factors.",
            "check": f"The recurrence reconstructs the remaining integer. A base-two Fermat test proves compositeness, and the primorial check excludes prime divisors through {examples['trial_prime_limit']:,}.",
            "result": f"The cofactor has {examples['lemniscate_cofactor_digits']:,} digits. Its remaining prime factorisation is open.",
            "command": "python certificates/check_examples.py\npython paper/calculations/cofactor/primorial_1e8_replay.py",
            "source": "certificates/check_examples.py",
            "evidence": cofactor_path, "evidenceLabel": "Full cofactor",
        },
        "density": {
            "title": "The separate prime-supply estimate",
            "input": f"The fixed zero-free box, modulus {q:,}, and the two printed parameters {' and '.join(density['epsilon_by_parity'])}.",
            "check": f"At {density['precision_bits']} bits the program compares prime supply with the bad-prime bound for {density['conductor_parity_cells']} conductor and parity groups.",
            "result": f"At X = 10^{exponent}, the ratio of the bad-prime bound to the lower bound on supply is below {density['printed_bound_ratio_at_204_less_than']}. This gives existence below X. The separate twist calculation identifies {d}.",
            "command": "python paper/calculations/density/check.py",
            "source": "paper/calculations/density/check.py",
            "evidence": "paper/calculations/density/prime_bound.output.json", "evidenceLabel": "Conductor bounds",
        },
    }


def build_certificate_view(root, site):
    root, site = Path(root), Path(site)
    reader = read(site / "data/reader.json")
    expansions = {entry["id"]: entry for entry in reader["expansions"]}
    records = reader["rowLocations"]
    section_pages = {entry["id"]: read(site / entry["file"]) for entry in reader["sections"]}
    cards = checked_cards(root)
    by = {kind: defaultdict(list) for kind in ("expansion", "record", "anchor")}
    for key, binding in BINDINGS.items():
        for expansion in binding["expansions"]:
            meta = expansions[expansion]
            matches = [anchor for anchor, mark in section_pages[meta["section"]]["anchors"].items()
                       if expansion in mark["expansions"]]
            if len(matches) != 1:
                raise ValueError(f"Expected a unique printed anchor for {expansion}")
            by["expansion"][expansion].append(key)
            by["anchor"][matches[0]].append(key)
        for rid in binding["records"]:
            where = records[rid]
            by["record"][rid].append(key)
            by["anchor"][where["anchor"]].append(key)
    files = {RECEIPT} | {card["evidence"] for card in cards.values() if card.get("evidence")}
    for path in files:
        dest = site / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / path, dest)
    for card in cards.values():
        if not (root / card["source"]).is_file():
            raise ValueError(f"Missing verification source: {card['source']}")
    output = {"receipt": RECEIPT, "by": by, "cards": cards}
    (site / "data/certificates.json").write_text(json.dumps(output, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(f"Bound {len(cards)} numerical checks to {len(by['expansion'])} expansions and {len(by['record'])} notes.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    root = Path(__file__).resolve().parents[1]
    parser.add_argument("site", type=Path, nargs="?", default=root / "build/site")
    build_certificate_view(root, parser.parse_args().site)
