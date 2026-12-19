import math
import unittest

import _paths  # noqa: F401
import nutra_common as nc


class Geometry(unittest.TestCase):
    def test_pdp_cylinder(self):
        a, how = nc.pdp_area_cm2({"shape": "cylindrical", "height_mm": 95, "diameter_mm": 52})
        self.assertAlmostEqual(a, round(0.4 * 95 * math.pi * 52 / 100, 2))
        self.assertIn("6(2)(b)", how)

    def test_pdp_rect_and_other(self):
        self.assertEqual(nc.pdp_area_cm2({"shape": "rectangular", "height_mm": 100, "width_mm": 50})[0], 20.0)
        self.assertEqual(nc.pdp_area_cm2({"shape": "other", "total_surface_cm2": 300})[0], 60.0)
        self.assertIsNone(nc.pdp_area_cm2({"shape": "cylindrical"})[0])

    def test_veg_mark_boundaries(self):
        self.assertEqual(nc.veg_mark_mm(100), (3.0, 6.0))
        self.assertEqual(nc.veg_mark_mm(100.01), (4.0, 8.0))
        self.assertEqual(nc.veg_mark_mm(500), (4.0, 8.0))
        self.assertEqual(nc.veg_mark_mm(2500), (6.0, 12.0))
        self.assertEqual(nc.veg_mark_mm(2500.5), (8.0, 16.0))

    def test_letter_height(self):
        self.assertEqual(nc.min_letter_mm(200), 1.0)
        self.assertEqual(nc.min_letter_mm(201), 2.0)
        self.assertEqual(nc.min_letter_mm(201, moulded=True), 4.0)
        self.assertEqual(nc.min_letter_mm(3000), 6.0)

    def test_brand_disclaimer(self):
        self.assertEqual(nc.brand_disclaimer_min_mm(90), 1.5)
        self.assertEqual(nc.brand_disclaimer_min_mm(150), 2.0)
        self.assertEqual(nc.brand_disclaimer_min_mm(250), 3.0)


class Chemistry(unittest.TestCase):
    def test_elemental_from_salt(self):
        amt, _ = nc.elemental_amount({"amount": 50, "basis": "compound", "compound": "zinc-gluconate"})
        self.assertAlmostEqual(amt, 7.175, places=2)

    def test_coa_fraction_wins(self):
        amt, how = nc.elemental_amount({"amount": 100, "basis": "compound", "compound": "zinc-gluconate", "elemental_fraction": 0.13})
        self.assertEqual(amt, 13.0)
        self.assertIn("CoA", how)

    def test_basis_required(self):
        amt, how = nc.elemental_amount({"amount": 100})
        self.assertIsNone(amt)
        self.assertIn("basis", how)

    def test_known_fractions(self):
        s = nc.load_salts()
        f = {r["key"]: r["fraction"] for r in s["salts"]}
        self.assertAlmostEqual(f["magnesium-oxide"], 0.603, places=3)
        self.assertAlmostEqual(f["calcium-carbonate"], 0.400, places=3)
        self.assertAlmostEqual(f["ferrous-fumarate"], 0.329, places=3)


class Annexure(unittest.TestCase):
    def test_match_part(self):
        hits = nc.annexure_matches("Carica papaya L.", "Leaf")
        self.assertTrue(any(ok for _, ok in hits))

    def test_wrong_part(self):
        hits = nc.annexure_matches("Lepidium sativum", "Leaf")
        self.assertTrue(hits)
        self.assertFalse(any(ok for _, ok in hits))

    def test_synonym_genus_abbrev(self):
        self.assertTrue(nc.annexure_matches("Coccinia indica", "Leaf"))

    def test_no_match(self):
        self.assertEqual(nc.annexure_matches("Withania somnifera", "Root"), [])

    def test_sixteen_entries(self):
        self.assertEqual(len({r["annexure_no"] for r in nc.load_annexure()["rows"]}), 16)


class Dates(unittest.TestCase):
    def test_label_month(self):
        self.assertEqual(nc.label_month("2026-12"), "DEC 2026")
        self.assertIsNone(nc.label_month("12/2026"))


if __name__ == "__main__":
    unittest.main()
