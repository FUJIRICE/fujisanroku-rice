import json
import unittest
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path


ROOT = Path(__file__).parents[1]


class RicePricesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (ROOT / "data/rice_prices.json").open() as f:
            cls.data = json.load(f)

    def test_item_counts(self):
        self.assertEqual(len(self.data["base"]), 22)
        self.assertEqual(len(self.data["libe"]), 3)

    def test_prices_match_independent_fixture(self):
        base = {
            "hakumai1kg": (1490, 1), "hakumai2kg": (2070, 2), "hakumai3kg": (2500, 3), "hakumai4kg": (2930, 4),
            "hakumai4kgw": (3080, 4), "hakumai5kg": (3250, 5), "hakumai10kg": (5720, 10),
            "hakumai10kgw": (6020, 10), "hakumai20kg": (10740, 20), "hakumai20kgw": (11170, 20), "hakumai30kg": (16420, 30),
            "genmai1kg": (1360, 1), "genmai2kg": (1990, 2), "genmai3kg": (2450, 3), "genmai4kg": (2720, 4),
            "genmai4kgw": (2860, 4), "genmai5kg": (3030, 5), "genmai10kg": (5380, 10),
            "genmai10kgw": (5650, 10), "genmai20kg": (10530, 20), "genmai20kgw": (11050, 20), "genmai30kg": (15730, 30)
        }
        libe = {"hakumai5kg": (2990, 5), "hakumai10kg": (5300, 10), "hakumai20kg": (9990, 20)}
        for store, fixture in (("base", base), ("libe", libe)):
            self.assertEqual({k: (v["price"], v["kg"]) for k, v in self.data[store].items()}, fixture)

    def test_round_half_up_and_savings(self):
        def unit(price, kg):
            return int((Decimal(price) / Decimal(kg)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
        self.assertEqual(unit(2500, 3), 833)
        self.assertEqual(unit(5, 2), 3)
        p = self.data["base"]
        self.assertEqual(p["hakumai5kg"]["price"] * 2 - p["hakumai10kg"]["price"], 780)
        self.assertEqual(p["hakumai5kg"]["price"] * 2 - p["hakumai10kgw"]["price"], 480)
        self.assertEqual(p["hakumai5kg"]["price"] * 4 - p["hakumai20kg"]["price"], 2260)
        self.assertEqual(p["genmai5kg"]["price"] * 2 - p["genmai10kg"]["price"], 680)
        self.assertEqual(p["genmai5kg"]["price"] * 4 - p["genmai20kg"]["price"], 1590)


if __name__ == "__main__":
    unittest.main()
