import copy
import json
import os
import unittest

import _paths
import check_formulation as cf


def load(name):
    with open(os.path.join(_paths.SHARED, "spec", name), encoding="utf-8") as fh:
        return json.load(fh)

BASE = load("example-spec.json")


def codes(spec, sev=None):
    f, _ = cf.check(spec)
    return {i["code"] for i in f.items if sev is None or i["severity"] == sev}


class Formulation(unittest.TestCase):
    def test_example_has_no_blockers(self):
        self.assertEqual(codes(BASE, "block"), set())

    def test_duration_limit_vs_pack(self):
        s = copy.deepcopy(BASE)
        s["product"]["pack"]["count"] = 60
        self.assertIn("duration", codes(s, "block"))

    def test_over_max(self):
        s = copy.deepcopy(BASE)
        s["ingredients"][1]["active_amount"] = 20
        self.assertIn("over-max", codes(s, "block"))

    def test_missing_part(self):
        s = copy.deepcopy(BASE)
        s["ingredients"][0]["part"] = None
        self.assertIn("plant-part", codes(s, "block"))

    def test_annexure_caution_required(self):
        s = copy.deepcopy(BASE)
        s["ingredients"].append({"name": "Garden cress", "kind": "botanical", "latin_name": "Lepidium sativum", "part": "Seed",
                                 "preparation": "powder", "amount": 100, "unit": "mg", "schedule_ref": "test"})
        self.assertIn("annexure-caution", codes(s, "block"))
        s["cautions"].append("Not recommended during pregnancy.")
        self.assertNotIn("annexure-caution", codes(s, "block"))

    def test_rda_checks(self):
        s = load("example-spec-nutrients.json")
        self.assertIn("rda-value", codes(s, "ask"))
        mg = s["ingredients"][2]
        mg.update(rda_value=40, rda_unit="mg", rda_group="Adult woman, sedentary (example only)", rda_source="test value")
        self.assertIn("over-rda", codes(s, "block"))      # 49.35 mg vs 40 -> >100 %
        mg.update(rda_value=440, rda_group="Adult man")
        self.assertIn("rda-group", codes(s, "block"))
        self.assertIn("under-15", codes(s, "warn"))

    def test_basis_missing(self):
        s = load("example-spec-nutrients.json")
        s["ingredients"][2]["basis"] = None
        self.assertIn("basis", codes(s, "ask"))


if __name__ == "__main__":
    unittest.main()
