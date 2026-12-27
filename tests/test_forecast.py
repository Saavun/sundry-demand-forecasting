import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from forecast import fit, load, recommend  # noqa: E402
from generate_data import TRUE_RATES  # noqa: E402


class ForecastTest(unittest.TestCase):
    def setUp(self):
        self.model = fit(load())

    def test_recovers_planted_rates(self):
        for item, (regular, school) in TRUE_RATES.items():
            self.assertAlmostEqual(self.model[item]["regular"], regular, delta=0.03)
            self.assertAlmostEqual(self.model[item]["school"], school, delta=0.08)

    def test_school_group_shifts_the_mix(self):
        base = {r["item"]: r["order"] for r in recommend(self.model, 300, 0)}
        group = {r["item"]: r["order"] for r in recommend(self.model, 200, 100)}
        self.assertGreater(group["candy"], base["candy"])
        self.assertLess(group["hot_pocket"], base["hot_pocket"])

    def test_salads_never_exceed_what_sells_before_expiry(self):
        salad = next(r for r in recommend(self.model, 400, 0) if r["item"] == "salad")
        self.assertLessEqual(salad["order"], salad["forecast"] * 4 / 7 + 1)

    def test_stock_on_hand_is_subtracted(self):
        order = next(r for r in recommend(self.model, 300, 0, {"candy": 10000}) if r["item"] == "candy")
        self.assertEqual(order["order"], 0)


if __name__ == "__main__":
    unittest.main()
