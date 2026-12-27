"""Make three years of synthetic weekly sales, scaled to published hotel averages."""
import csv
import math
import random
from pathlib import Path

from forecast import CATALOG, ITEMS, ITEMS_PER_ROOM_NIGHT, SHARE

# No published figure exists for school groups, so these multipliers on the
# regular-guest rate are estimates.
SCHOOL_BY_CATEGORY = {"Water": 1.0, "Sodas": 1.0, "Chips": 1.0, "Energy drinks": 3.5, "Candy": 3.5}
SCHOOL_BY_ITEM = {"ice_cream": 4.0, "hot_pocket": 0.4, "instant_noodles": 0.5, "frozen_pizza": 0.4, "salad": 0.2}
SCHOOL_MULTIPLIER = {k: SCHOOL_BY_ITEM.get(k, SCHOOL_BY_CATEGORY.get(CATALOG[k][1])) for k in ITEMS}
# "True" units per room-night used to simulate sales: (regular guest, school group)
TRUE_RATES = {
    item: (ITEMS_PER_ROOM_NIGHT * SHARE[item], ITEMS_PER_ROOM_NIGHT * SHARE[item] * SCHOOL_MULTIPLIER[item])
    for item in ITEMS
}


def poisson(rng, mean):
    limit, k, p = math.exp(-mean), 0, rng.random()
    while p > limit:
        k += 1
        p *= rng.random()
    return k


def rows(weeks=156, seed=7):
    rng = random.Random(seed)
    for week in range(1, weeks + 1):
        regular = rng.randint(180, 420)
        school = rng.choice([0, 0, 0, rng.randint(40, 160)])
        row = {"week": week, "regular_room_nights": regular, "school_room_nights": school}
        for item in ITEMS:
            a, b = TRUE_RATES[item]
            expected = a * regular + b * school
            row[item] = poisson(rng, expected)
        yield row


if __name__ == "__main__":
    out = Path(__file__).parent / "data" / "sample_sales.csv"
    data = list(rows())
    with out.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    print(f"wrote {len(data)} synthetic weeks to {out}")
