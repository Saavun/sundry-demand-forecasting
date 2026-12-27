"""Forecast sundry demand from who is booked, then suggest an order.

Demo rebuild on synthetic data. Run:  python forecast.py --regular 300 --school 80
"""
import argparse
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).parent

# name: (label, shelf life in days; invented for the demo)
ITEMS = {
    "ice_cream": ("Ice cream", 90), "energy_drink": ("Energy drinks", 180),
    "candy": ("Candy", 180), "hot_pocket": ("Hot Pockets", 90),
    "instant_noodles": ("Instant noodles", 180), "frozen_pizza": ("Frozen pizza", 90),
    "salad": ("Salads", 4),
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
    """Suggested order for one week. Short-dated items are never ordered past what
    can sell before they expire."""
    on_hand = on_hand or {}
    plan = []
    for item, (label, shelf_days) in ITEMS.items():
        m = model[item]
        demand = max(0.0, m["regular"] * regular + m["school"] * school)
        target = math.ceil(demand + SAFETY * m["sd"]) if demand else 0
        short_dated = shelf_days < 7
        if short_dated:
            target = min(target, math.floor(demand * shelf_days / 7))
        plan.append({
            "item": item, "label": label, "forecast": round(demand),
            "order": max(0, target - on_hand.get(item, 0)), "short_dated": short_dated,
        })
    return plan


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--regular", type=int, required=True, help="regular-guest room-nights booked")
    p.add_argument("--school", type=int, default=0, help="school-group room-nights booked")
    p.add_argument("--on-hand", type=json.loads, default={}, help='e.g. \'{"candy": 20}\'')
    args = p.parse_args()
    for r in recommend(fit(load()), args.regular, args.school, args.on_hand):
        note = "  (short-dated: top up midweek)" if r["short_dated"] else ""
        print(f'{r["label"]:<16} forecast {r["forecast"]:>4}   order {r["order"]:>4}{note}')


if __name__ == "__main__":
    main()
