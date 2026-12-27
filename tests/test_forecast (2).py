import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from forecast import CATALOG, favorites, fit, load, recommend  # noqa: E402
from generate_data import TRUE_RATES  # noqa: E402


class ForecastTest(unittest.TestCase):
    def setUp(self):
        self.model = fit(load())

    def test_recovers_planted_rates(self):
        for item, (regular, school) in TRUE_RATES.items():
            self.assertAlmostEqual(self.model[item]["regular"], regular, delta=0.01)
            self.assertAlmostEqual(self.model[item]["school"], school, delta=0.03)

    def test_school_group_shifts_the_mix(self):
        base = {r["item"]: r["forecast"] for r in recommend(self.model, 3000, 0)}
        group = {r["item"]: r["forecast"] for r in recommend(self.model, 2000, 1000)}
        self.assertGreater(group["snickers"], base["snickers"])
        self.assertLess(group["hot_pocket"], base["hot_pocket"])

    def test_salads_never_exceed_what_sells_before_expiry(self):
        salad = next(r for r in recommend(self.model, 400, 0) if r["item"] == "salad")
        self.assertLessEqual(salad["units"], salad["forecast"] * 4 / 7 + 1)

    def test_orders_are_whole_boxes_that_cover_demand(self):
        for r in recommend(self.model, 300, 80):
            self.assertEqual(r["units"], r["boxes"] * r["pack"])
            if not r["short_dated"]:
                self.assertGreaterEqual(r["units"], r["forecast"])

    def test_box_life_and_expiry_flag(self):
        plan = {r["item"]: r for r in recommend(self.model, 300, 0, {"salad": 50})}
        self.assertTrue(plan["salad"]["may_expire"])
        self.assertFalse(plan["hot_pocket"]["may_expire"])
        self.assertGreater(plan["snickers"]["box_days"], 0)

    def test_stock_on_hand_is_subtracted(self):
        order = next(r for r in recommend(self.model, 300, 0, {"snickers": 10000}) if r["item"] == "snickers")
        self.assertEqual(order["boxes"], 0)

    def test_favorites_are_the_top_seller_in_each_category_every_month(self):
        history = load()
        months = favorites(history)
        self.assertEqual(len(months), 12)
        month, top = months[-1]
        for category, (label, sold) in top.items():
            totals = [sum(r[k] for r in history[-5:]) for k, v in CATALOG.items() if v[1] == category]
            self.assertEqual(sold, max(totals))


if __name__ == "__main__":
    unittest.main()
