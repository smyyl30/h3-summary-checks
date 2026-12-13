"""Recompute selected report summaries from the two small files in data/."""

import argparse
import csv
import json
from fractions import Fraction
from pathlib import Path

from plot import draw_shifts

ROOT = Path(__file__).resolve().parent


def check_count(n, label):
    if type(n) is not int or n < 0:
        raise ValueError(f"{label}: expected a non-negative integer")


def read_counts(path):
    groups = {"region": {}, "host": {}}
    with path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["dimension", "category", "earlier", "current"]:
            raise ValueError("Unexpected CSV header")
        for row in reader:
            group, name = row["dimension"], row["category"]
            if group not in groups or not name or None in row or None in row.values():
                raise ValueError(f"Malformed entry at line {reader.line_num}")
            if name in groups[group]:
                raise ValueError(f"Duplicate category in {group}: {name}")
            groups[group][name] = (int(row["earlier"]), int(row["current"]))
    return groups


def compare(counts, totals):
    """Return share changes and total variation, in fractions of one.

    The two columns are paired by category. Each column has its own
    independently reported denominator. Do not round before summing.
    """
    for col, total in enumerate(totals):
        check_count(total, "denominator")
        if total == 0:
            raise ValueError("A distribution needs a positive denominator")
        for label, pair in counts.items():
            check_count(pair[col], label)
        observed = sum(pair[col] for pair in counts.values())
        if observed != total:
            raise ValueError(f"Column {col}: counted {observed}, expected {total}")

    earlier, current = totals
    changes = {
        name: Fraction(b, current) - Fraction(a, earlier)
        for name, (a, b) in counts.items()
    }
    return changes, sum(map(abs, changes.values())) / 2


def partition(sh_alrt, ufboot, both):
    """Recover the four disjoint shares from rounded percentages."""
    a, b, ab = (Fraction(str(x)) for x in (sh_alrt, ufboot, both))
    parts = {"sh_alrt_only": a - ab, "ufboot_only": b - ab,
             "both": ab, "neither": 100 - a - b + ab}
    if min(parts.values()) < 0:
        raise ValueError("Incompatible marginal and joint percentages")
    return {key: float(value) for key, value in parts.items()}


def utilisation(cpu_minutes, wall_minutes, threads):
    for x in (cpu_minutes, wall_minutes, threads):
        check_count(x, "timing")
    if not wall_minutes or not threads:
        raise ValueError("Wall time and thread count must be positive")
    average = cpu_minutes / wall_minutes
    return {"mean_cpus": round(average, 4),
            "utilisation_pct": round(100 * average / threads, 4)}


def calculate(data, groups):
    for key in ("earlier", "current"):
        run = data[key]
        for stage in ("merged", "inference", "display"):
            check_count(run[stage], stage)
        if not run["merged"] >= run["inference"] >= run["display"] > 0:
            raise ValueError(f"Unexpected order of report counts in {key}")

    size = data["current"]["inference"]
    baseline = {"published": data["published_inference"],
                "earlier": data["earlier"]["inference"]}
    differences = {}
    for name, n in baseline.items():
        check_count(n, name)
        if not n:
            raise ValueError("Reference count must be positive")
        differences[name] = {"records": size - n,
                             "relative_pct": round(100 * (size - n) / n, 6)}

    totals = data["earlier"]["display"], data["current"]["display"]
    composition = {}
    for name, counts in groups.items():
        delta, tv = compare(counts, totals)
        composition[name] = {
            "tv_pct": round(float(100 * tv), 6),
            "change_pp": {k: round(float(100 * v), 6) for k, v in delta.items()}
        }

    support = data["branch_support_pct"]
    return {
        "inference_difference": differences,
        "display_totals": {"earlier": totals[0], "current": totals[1]},
        "composition": composition,
        "support_partition_pct": partition(**support["corrected"]),
        "sh_alrt_ratio_from_rounded_rates": round(
            support["corrected"]["sh_alrt"] / support["initial"]["sh_alrt"], 4
        ),
        "timing": utilisation(**data["timing"]),
    }


def outputs(root=ROOT):
    data = json.loads((root / "data/summary.json").read_text(encoding="utf-8"))
    summary = calculate(data, read_counts(root / "data/categories.csv"))
    return {
        "summary.json": json.dumps(summary, indent=2, allow_nan=False) + "\n",
        "shifts.svg": draw_shifts(summary["composition"]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="report stale or missing results without writing")
    args = parser.parse_args()
    folder = ROOT / "results"
    files = outputs()
    if args.check:
        stale = [name for name, text in files.items()
                 if not (folder / name).is_file()
                 or (folder / name).read_text(encoding="utf-8") != text]
        if stale:
            parser.exit(1, "Missing or changed: " + ", ".join(stale) + "\n")
        print("Both outputs match the committed results.")
    else:
        folder.mkdir(exist_ok=True)
        for name, text in files.items():
            (folder / name).write_bytes(text.encode("utf-8"))
        print("Wrote results/summary.json and results/shifts.svg")
    print(files["summary.json"], end="")


if __name__ == "__main__":
    main()
