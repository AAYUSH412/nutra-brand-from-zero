import unittest

import _paths  # noqa: F401
import claims_scan as cs

P = cs.load_patterns()


def groups(text, strict=False):
    return {(h["group"], h["severity"]) for h in cs.scan([("t", text)], strict, P)}


def gids(text, strict=False):
    return {g for g, _ in groups(text, strict)}


class Blockers(unittest.TestCase):
    def test_disease(self):
        for t in ["Supports diabetes management", "Thyroid care formula", "PCOS support", "Weight loss capsules",
                  "for high blood pressure", "Fertility booster", "Height growth formula"]:
            self.assertIn("disease", gids(t), t)

    def test_sexual(self):
        for t in ["Libido booster", "Boosts sexual stamina", "male enhancement pills", "performance in bed"]:
            self.assertIn("sexual", gids(t), t)

    def test_treat_cure(self):
        for t in ["Cures joint pain", "Prevents hair fall", "A natural remedy", "Heals the gut"]:
            self.assertIn("treat-cure", gids(t), t)

    def test_endorsement(self):
        for t in ["Doctor-recommended formula", "Recommended by doctors", "medically approved", "Expert approved"]:
            self.assertIn("professional-endorsement", gids(t), t)

    def test_fssai_claim(self):
        self.assertIn("fssai-logo-claim", gids("FSSAI approved formula"))
        self.assertIn("fssai-logo-claim", gids("Certified by FSSAI"))

    def test_hormone(self):
        self.assertIn("hormone-steroid", gids("Testosterone booster"))

    def test_home_made(self):
        self.assertIn("home-made", gids("Home-made goodness"))


class Warnings(unittest.TestCase):
    def test_number_one(self):
        # '#1' has no word boundary before '#': a classic regex hole
        self.assertIn("superlative", gids("India's #1 ashwagandha"))
        self.assertIn("superlative", gids("The No. 1 choice"))
        self.assertIn("superlative", gids("number one brand"))

    def test_superlatives(self):
        for t in ["Best ashwagandha", "Most bioavailable magnesium", "No side effects", "Guaranteed results"]:
            self.assertIn("superlative", gids(t), t)

    def test_clinical(self):
        self.assertIn("clinical", gids("Clinically proven formula"))

    def test_schedule_v_words(self):
        for w in ["natural", "pure", "authentic", "traditional", "original", "real", "genuine", "fresh"]:
            self.assertIn("restricted-adjective", gids("A %s blend" % w), w)

    def test_body_part_strict(self):
        self.assertIn(("body-part", "warn"), groups("Supports liver health"))
        self.assertIn(("body-part", "block"), groups("Supports liver health", strict=True))


class Negatives(unittest.TestCase):
    def test_mandatory_statements_do_not_flag(self):
        for t in ["NOT FOR MEDICINAL USE",
                  "Consult a physician if you are pregnant, nursing, or under medical treatment.",
                  "Not recommended for children below 5 years",
                  "Not to exceed the recommended daily usage.",
                  "Store out of reach of children.",
                  "This product is not to be used as a substitute for a varied diet.",
                  "Best before 24 months from manufacture"]:
            self.assertEqual(set(), gids(t), t)

    def test_neutral_copy(self):
        for t in ["Ashwagandha Root Extract Capsules", "Magnesium Bisglycinate with Vitamin D3", "Take 1 capsule a day with water"]:
            self.assertEqual(set(), gids(t), t)

    def test_word_boundaries(self):
        self.assertNotIn("treat-cure", gids("Secure packaging"))      # 'cure' inside 'secure'
        self.assertNotIn("superlative", gids("Bestseller list"))      # 'best' inside a word
        self.assertNotIn("disease", gids("Undeficiencyx"))


if __name__ == "__main__":
    unittest.main()
