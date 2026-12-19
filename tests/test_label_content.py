import copy
import json
import os
import unittest

import _paths
import build_label_content as blc

with open(os.path.join(_paths.SHARED, "spec", "example-spec.json"), encoding="utf-8") as _fh:
    BASE = json.load(_fh)


def run(spec):
    content, f = blc.build(spec)
    return content, {i["code"] for i in f.items if i["severity"] == "block"}


class LabelContent(unittest.TestCase):
    def test_example_passes(self):
        content, blocks = run(BASE)
        self.assertEqual(blocks, set())
        self.assertEqual(content["front"]["category_word"], "NUTRACEUTICAL")
        self.assertEqual(content["geometry"]["veg_mark_min"], {"circle_mm": 3.0, "square_mm": 6.0})
        texts = [s["text"] for s in content["statements"]]
        self.assertIn("NOT FOR MEDICINAL USE", texts)
        self.assertIn("This product is not to be used as a substitute for a varied diet.", texts)
        self.assertEqual(content["batch"]["mfg"], "DEC 2026")
        self.assertEqual(content["legal_metrology"]["unit_sale_price"], "₹16.63 per capsule")

    def test_health_supplement_word(self):
        s = copy.deepcopy(BASE)
        s["product"]["declared_category"] = "health_supplement"
        self.assertEqual(run(s)[0]["front"]["category_word"], "HEALTH SUPPLEMENT")

    def test_registered_without_registration(self):
        s = copy.deepcopy(BASE)
        s["trademarks"][0]["symbol"] = "®"
        self.assertIn("registered", run(s)[1])

    def test_missing_licence(self):
        s = copy.deepcopy(BASE)
        s["business"]["manufacturer"]["fssai_licence"] = None
        self.assertIn("licence", run(s)[1])

    def test_annexure_caution_added(self):
        s = copy.deepcopy(BASE)
        s["ingredients"].append({"name": "Papaya", "kind": "botanical", "latin_name": "Carica papaya", "part": "Leaf",
                                 "preparation": "extract", "standardisation": "x", "amount": 50, "unit": "mg"})
        content, _ = run(s)
        self.assertTrue(any("Not recommended during pregnancy" in c for c in content["cautions"]))

    def test_2027_capsule_exemption(self):
        s = copy.deepcopy(BASE)
        s["commercial"]["print_date"] = "2027-07-01"
        s["nutrition_per_serving"] = {}
        content, blocks = run(s)
        self.assertFalse(content["nutrition"]["required"])
        self.assertNotIn("nutrition", blocks)
        s["commercial"]["print_date"] = "2027-06-30"
        self.assertIn("nutrition", run(s)[1])

    def test_ingredient_line(self):
        line = blc.ingredient_line(BASE["ingredients"][0])
        self.assertEqual(line, "Ashwagandha (Withania somnifera) Root Ext. (10:1, std. to 5% withanolides)")


if __name__ == "__main__":
    unittest.main()
