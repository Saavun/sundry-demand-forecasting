"""Forecast sundry demand from who is booked, then suggest an order.

Demo rebuild on synthetic data. Run:  python forecast.py --regular 300 --school 80
"""
import argparse
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).parent

# Published averages the demo is scaled to (links in README.md):
SALES_PER_OCCUPIED_ROOM = 1.14  # USD of pantry sales per occupied room (14 hotels, 2020 report)
AVERAGE_ITEM_PRICE = 5.00       # USD (hotel lobby market operator figure)
ITEMS_PER_ROOM_NIGHT = SALES_PER_OCCUPIED_ROOM / AVERAGE_ITEM_PRICE
# Share of pantry sales by category. Water, energy drinks, chips (salty snacks)
# and candy are published. Soda is the rest of the published 50% for beverages,
# so it is a rough estimate, and so is the 3.4% for each of the other items.
# The split between brands and flavors inside a category is an estimate.
CATEGORY_SHARE = {"Water": 0.22, "Sodas": 0.10, "Energy drinks": 0.18, "Chips": 0.15, "Candy": 0.08}
OTHER_SHARE = 0.034

# id: (label, category, share of its category, shelf life in days, units per box)
# Shelf lives and box sizes come from the sources in README.md.
CATALOG = {
    "water": ("Bottled water", "Water", 1.0, 547, 24),
    "coke": ("Coca-Cola", "Sodas", 0.4, 180, 24),
    "diet_coke": ("Diet Coke", "Sodas", 0.2, 90, 24),
    "sprite": ("Sprite", "Sodas", 0.2, 180, 24),
    "dr_pepper": ("Dr Pepper", "Sodas", 0.2, 180, 24),
    "red_bull": ("Red Bull", "Energy drinks", 0.6, 180, 24),
    "monster": ("Monster", "Energy drinks", 0.4, 180, 24),
    "lays": ("Lay's Classic", "Chips", 0.35, 60, 64),
    "doritos": ("Doritos Nacho Cheese", "Chips", 0.4, 60, 64),
    "cheetos": ("Cheetos Crunchy", "Chips", 0.25, 60, 64),
    "snickers": ("Snickers", "Candy", 0.3, 365, 48),
    "mms": ("M&M's Peanut", "Candy", 0.3, 365, 48),
    "reeses": ("Reese's Cups", "Candy", 0.25, 365, 36),
    "skittles": ("Skittles", "Candy", 0.15, 365, 36),
    "ice_cream": ("Ice cream pints", "Meals and frozen", None, 180, 8),
    "hot_pocket": ("Hot Pockets", "Meals and frozen", None, 365, 12),
    "instant_noodles": ("Cup noodles", "Meals and frozen", None, 180, 24),
    "frozen_pizza": ("Frozen pizza", "Meals and frozen", None, 365, 12),
    "salad": ("Salads", "Meals and frozen", None, 4, 6),
}
SHARE = {k: OTHER_SHARE if part is None else CATEGORY_SHARE[cat] * part
         for k, (_, cat, part, _, _) in CATALOG.items()}
ITEMS = {k: (label, shelf, pack) for k, (label, _, _, shelf, pack) in CATALOG.items()}
FAVORITE_CATEGORIES = ("Sodas", "Energy drinks", "Chips", "Candy")
SAFETY = 1.0  # standard deviations of past forecast error kept as buffer


def load(path=HERE / "data" / "sample_sales.csv"):
    with open(path, newline="") as f:
        return [{k: int(v) for k, v in row.items()} for row in csv.DictReader(f)]


def fit(history):
    """Least squares: sold = a * regular_room_nights + b * school_room_nights."""
    xs = [(r["regular_room_nights"], r["school_room_nights"]) for r in history]
    srr = sum(x * x for x, _ in xs)
    sss = sum(y * y for _, y in xs)
    srs = sum(x * y for x, y in xs)
    det = srr * sss - srs * srs
    if det == 0:
        raise ValueError("history needs weeks both with and without school groups")
    model = {}
    for item in ITEMS:
        ry = sum(x * row[item] for (x, _), row in zip(xs, history))
        sy = sum(y * row[item] for (_, y), row in zip(xs, history))
        a = (ry * sss - sy * srs) / det
        b = (sy * srr - ry * srs) / det
        errors = [row[item] - a * x - b * y for (x, y), row in zip(xs, history)]
        sd = math.sqrt(sum(e * e for e in errors) / max(1, len(errors) - 2))
        model[item] = {"regular": a, "school": b, "sd": sd}
    return model


def favorites(history, weeks=4):
    """Top seller in each category over the last few weeks of the history."""
    sold = {item: sum(row[item] for row in history[-weeks:]) for item in ITEMS}
    top = {}
    for category in FAVORITE_CATEGORIES:
        item = max((k for k in ITEMS if CATALOG[k][1] == category), key=sold.get)
        top[category] = (CATALOG[item][0], sold[item])
    return top


def recommend(model, regular, school, on_hand=None):
    """Suggested order for one week, in whole boxes. on_hand is in units.
    Short-dated items are never ordered past what can sell before they expire."""
    on_hand = on_hand or {}
    plan = []
    for item, (label, shelf_days, pack) in ITEMS.items():
        m = model[item]
        demand = max(0.0, m["regular"] * regular + m["school"] * school)
        target = math.ceil(demand + SAFETY * m["sd"]) if demand else 0
        short_dated = shelf_days < 7
        if short_dated:
            target = min(target, math.floor(demand * shelf_days / 7))
        needed = max(0, target - on_hand.get(item, 0))
        # Round up to cover demand, but round down when extra stock would expire.
        boxes = needed // pack if short_dated else math.ceil(needed / pack)
        daily = demand / 7
        stock = on_hand.get(item, 0) + boxes * pack
        plan.append({
            "box_days": round(pack / daily, 1) if daily else None,
            # True when one box, or the stock after ordering, would outlast its shelf life.
            "may_expire": stock > daily * shelf_days or pack > daily * shelf_days,
            "category": CATALOG[item][1], "item": item, "label": label, "forecast": round(demand),
            "boxes": boxes, "units": boxes * pack, "pack": pack, "short_dated": short_dated,
        })
    return plan


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--regular", type=int, required=True, help="regular-guest room-nights booked")
    p.add_argument("--school", type=int, default=0, help="school-group room-nights booked")
    p.add_argument("--on-hand", type=json.loads, default={}, help='e.g. \'{"candy": 20}\'')
    args = p.parse_args()
    history = load()
    for r in recommend(fit(history), args.regular, args.school, args.on_hand):
        lasts = f'{r["box_days"]:g} days' if r["box_days"] else "no demand"
        note = "  COULD EXPIRE FIRST" if r["may_expire"] else ""
        if r["short_dated"]:
            note += "  (short-dated: buy a smaller pack)" if r["box_days"] and r["box_days"] > 7 else "  (short-dated: top up midweek)"
        print(f'{r["label"]:<21} forecast {r["forecast"]:>4}   order {r["boxes"]:>2} box(es) of {r["pack"]:<2} = {r["units"]:>4}   1 box lasts {lasts}{note}')

    print("\nMost popular this month (last 4 weeks of simulated sales):")
    for category, (label, sold) in favorites(history).items():
        print(f"  {category:<14} {label} ({sold} sold)")


if __name__ == "__main__":
    main()
