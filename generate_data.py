"""Make a year of synthetic weekly sales. Every number here is invented."""
import csv
import random
from pathlib import Path

from forecast import ITEMS

# Invented "true" units sold per room-night: (regular guest, school group)
TRUE_RATES = {
    "ice_cream": (0.08, 0.34), "energy_drink": (0.11, 0.38), "candy": (0.14, 0.52),
    "hot_pocket": (0.19, 0.07), "instant_noodles": (0.16, 0.08),
    "frozen_pizza": (0.13, 0.05), "salad": (0.09, 0.02),
}


def rows(weeks=52, seed=7):
    rng = random.Random(seed)
    for week in range(1, weeks + 1):
        regular = rng.randint(180, 420)
        school = rng.choice([0, 0, 0, rng.randint(40, 160)])
        row = {"week": week, "regular_room_nights": regular, "school_room_nights": school}
        for item in ITEMS:
            a, b = TRUE_RATES[item]
            expected = a * regular + b * school
            row[item] = max(0, round(rng.gauss(expected, expected ** 0.5)))
        yield row


if __name__ == "__main__":
    out = Path(__file__).parent / "data" / "sample_sales.csv"
    data = list(rows())
    with out.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    print(f"wrote {len(data)} synthetic weeks to {out}")
