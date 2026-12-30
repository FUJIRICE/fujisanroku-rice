"""Validate shipping text on actual Hugo-rendered purchase journeys."""
import html
import json
import os
import re
import unittest
from pathlib import Path

RENDERED_DIR = os.environ.get("FUJI_RENDERED_DIR")
ROUTES = (
    "index.html",
    "reserve/index.html",
    "faq/index.html",
    "pages/products/index.html",
    "pages/contact/index.html",
    "pages/livecam/index.html",
)
PERMANENT = (
    "発送可能日の午前6時前にお支払い確認が済んだご注文は当日、"
    "それ以外は次の発送可能日に発送します。土日祝・郵便局の休業日は発送しません。"
)

def visible_text(source):
    no_scripts = re.sub(r"<script\b.*?</script>", "", source, flags=re.S | re.I)
    return html.unescape(re.sub(r"<[^>]*>", "", no_scripts))


@unittest.skipUnless(RENDERED_DIR, "FUJI_RENDERED_DIR is unset")
class ShippingPolicyTest(unittest.TestCase):
    def test_current_shipping_policy_across_purchase_routes(self):
        for route in ROUTES:
            with self.subTest(route=route):
                source = (Path(RENDERED_DIR) / route).read_text(encoding="utf-8")
                visible = visible_text(source)
                self.assertIn(PERMANENT, visible)
                self.assertNotIn("翌日発送", visible)
                self.assertNotIn("当日発送できる場合もあります", visible)
                self.assertNotIn("お支払い確認の翌日までに発送", visible)

    def test_faq_structured_data_matches_shipping_policy(self):
        source = (Path(RENDERED_DIR) / "faq/index.html").read_text(encoding="utf-8")
        documents = []
        for raw in re.findall(r'<script[^>]+type=(?:"application/ld\+json"|application/ld\+json)[^>]*>(.*?)</script>', source, flags=re.S | re.I):
            documents.append(json.loads(raw))
        faq = next(doc for doc in documents if doc.get("@type") == "FAQPage")
        answer = next(entry["acceptedAnswer"]["text"] for entry in faq["mainEntity"] if entry["name"] == "いつ発送されますか？")
        self.assertTrue(answer.startswith(PERMANENT))
        self.assertIn(answer, visible_text(source))
        self.assertIn("到着日はお届け先・配送状況により異なります。", answer)

    def test_base_order_confirmation_and_paid_order_distinction(self):
        source = (Path(RENDERED_DIR) / "index.html").read_text(encoding="utf-8")
        visible = visible_text(source)
        self.assertIn("クレジットカード・PayPayは注文確定、それ以外はお支払い確認を基準に", visible)
        self.assertIn("発送可能日の午前6時前であれば当日、それ以外は次の発送可能日に発送します", visible)
        self.assertIn("https://iwatayacom.thebase.in/law", source)

if __name__ == "__main__":
    unittest.main()
