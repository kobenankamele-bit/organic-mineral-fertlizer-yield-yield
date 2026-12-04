import argparse
import csv
import math
import sys
from collections import defaultdict


REQUIRED_COLUMNS = ("crop", "treatment", "yield_t_ha")


def analyze(rows, reference="Mineral", nutrient_column="n_kg_ha"):
    """Summarize replicate yields and yield per unit of applied nutrient."""
    groups = defaultdict(lambda: {"yields": [], "nutrients": []})
    for row_number, row in enumerate(rows, start=2):
        crop = row.get("crop", "").strip()
        treatment = row.get("treatment", "").strip()
        if not crop or not treatment:
            raise ValueError(f"row {row_number}: crop and treatment are required")
        try:
            yield_value = float(row["yield_t_ha"])
            nutrient_value = float(row[nutrient_column])
        except (KeyError, TypeError, ValueError):
            raise ValueError(
                f"row {row_number}: yield_t_ha and {nutrient_column} must be numbers"
            ) from None
        if not math.isfinite(yield_value) or yield_value < 0:
            raise ValueError(
                f"row {row_number}: yield_t_ha must be finite and non-negative"
            )
        if not math.isfinite(nutrient_value) or nutrient_value < 0:
            raise ValueError(
                f"row {row_number}: {nutrient_column} must be finite and non-negative"
            )
        group = groups[(crop, treatment)]
        group["yields"].append(yield_value)
        group["nutrients"].append(nutrient_value)

    if not groups:
        raise ValueError("input CSV contains no data rows")

    summaries = {}
    for key, values in groups.items():
        mean_yield = sum(values["yields"]) / len(values["yields"])
        mean_nutrient = sum(values["nutrients"]) / len(values["nutrients"])
        summaries[key] = {
            "replicates": len(values["yields"]),
            "mean_yield_t_ha": mean_yield,
            f"mean_{nutrient_column}": mean_nutrient,
            "yield_per_nutrient_kg": (
                mean_yield / mean_nutrient if mean_nutrient > 0 else None
            ),
        }

    crops = sorted({crop for crop, _ in summaries})
    for crop in crops:
        reference_key = (crop, reference)
        if reference_key not in summaries:
            raise ValueError(f"crop {crop!r} has no reference treatment {reference!r}")
        reference_yield = summaries[reference_key]["mean_yield_t_ha"]
        for treatment in sorted(t for c, t in summaries if c == crop):
            summary = summaries[(crop, treatment)]
            summary["relative_yield_pct"] = (
                summary["mean_yield_t_ha"] / reference_yield * 100
                if reference_yield > 0
                else None
            )
    return [
        {"crop": crop, "treatment": treatment, **summaries[(crop, treatment)]}
        for crop, treatment in sorted(summaries)
    ]


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Compare crop yields and yield per applied nutrient by treatment."
    )
    parser.add_argument("input", help="CSV file containing replicate observations")
    parser.add_argument(
        "--reference", default="Mineral", help="reference treatment (default: Mineral)"
    )
    parser.add_argument(
        "--nutrient",
        default="n_kg_ha",
        help="CSV column for applied nutrient (default: n_kg_ha)",
    )
    args = parser.parse_args(argv)

    try:
        with open(args.input, newline="", encoding="utf-8") as source:
            reader = csv.DictReader(source)
            missing = set(REQUIRED_COLUMNS) - set(reader.fieldnames or ())
            if args.nutrient not in (reader.fieldnames or ()):
                missing.add(args.nutrient)
            if missing:
                raise ValueError(
                    f"CSV is missing required columns: {', '.join(sorted(missing))}"
                )
            results = analyze(reader, args.reference, args.nutrient)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    columns = [
        "crop",
        "treatment",
        "replicates",
        "mean_yield_t_ha",
        f"mean_{args.nutrient}",
        "yield_per_nutrient_kg",
        "relative_yield_pct",
    ]
    writer = csv.DictWriter(sys.stdout, fieldnames=columns)
    writer.writeheader()
    writer.writerows(results)


if __name__ == "__main__":
    main()
