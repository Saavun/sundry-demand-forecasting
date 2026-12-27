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
# Share of pantry sales by item. Energy drinks and candy are published.
# The other five have no published figure: they evenly split the 17% left after
# beverages (50%), salty snacks (15%), essentials (10%) and candy (8%).
SHARE = {
    "ice_cream": 0.034, "energy_drink": 0.18, "candy": 0.08, "hot_pocket": 0.034,
    "instant_noodles": 0.034, "frozen_pizza": 0.034, "salad": 0.034,
}
PUBLISHED_SHARE = {"energy_drink", "candy"}

# name: (label, shelf life in days, units per box), from the sources in README.md
ITEMS = {
    "ice_cream": ("Ice cream pints", 180, 8), "energy_drink": ("Energy drinks", 180, 24),
    "candy": ("Candy bars", 365, 48), "hot_pocket": ("Hot Pockets", 365, 12),
    "instant_noodles": ("Cup noodles", 180, 24), "frozen_pizza": ("Frozen pizza", 365, 12),
    "salad": ("Salads", 4, 6),
}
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
            "published": item in PUBLISHED_SHARE, "item": item, "label": label, "forecast": round(demand),
            "boxes": boxes, "units": boxes * pack, "pack": pack, "short_dated": short_dated,
        })
    return plan


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--regular", type=int, required=True, help="regular-guest room-nights booked")
    p.add_argument("--school", type=int, default=0, help="school-group room-nights booked")
    p.add_argument("--on-hand", type=json.loads, default={}, help='e.g. \'{"candy": 20}\'')
    args = p.parse_args()
    for r in recommend(fit(load()), args.regular, args.school, args.on_hand):
        lasts = f'{r["box_days"]:g} days' if r["box_days"] else "no demand"
        note = "  COULD EXPIRE FIRST" if r["may_expire"] else ""
        if not r["published"]:
            note += "  (demand is an estimate)"
        if r["short_dated"]:
            note += "  (short-dated: buy a smaller pack)" if r["box_days"] and r["box_days"] > 7 else "  (short-dated: top up midweek)"
        print(f'{r["label"]:<16} forecast {r["forecast"]:>4}   order {r["boxes"]:>2} box(es) of {r["pack"]:<2} = {r["units"]:>4}   1 box lasts {lasts}{note}')


if __name__ == "__main__":
    main()
