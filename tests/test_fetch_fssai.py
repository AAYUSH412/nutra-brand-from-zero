import unittest

import _paths  # noqa: F401
import fetch_fssai as ff


class Extract(unittest.TestCase):
    def test_quoted_keys_with_href(self):
        js = 'x=[{"category":"Advisories / Orders","date":"14-12-2026","title":"Nodal Officer","href":"/docs/a b.pdf","kind":"pdf"}]'
        r = ff.extract(js, "index")
        self.assertEqual(r[0]["date"], "2026-12-14")
        self.assertEqual(r[0]["link"], "https://www.fssai.gov.in/docs/a%20b.pdf")
        self.assertEqual(r[0]["category"], "Advisories / Orders")

    def test_bare_keys_with_file_and_base(self):
        js = ('W="/docs/food-law/advisory",t={a:1};D=[{no:580,title:"Warning statements for botanicals",'
              'date:"15-10-2026",file:"Advisory dated 15.10.2026.pdf",division:["Regulatory Compliance"]}]')
        r = ff.extract(js, "Advisories-abc123.js")
        self.assertEqual(r[0]["link"], "https://www.fssai.gov.in/docs/food-law/advisory/Advisory%20dated%2015.10.2026.pdf")
        self.assertEqual(r[0]["category"], "Advisories")

    def test_relevance(self):
        self.assertTrue(ff.RELEVANT.search("Warning statements for plant and botanical ingredients"))
        self.assertTrue(ff.RELEVANT.search("Labelling and Display Second Amendment"))
        self.assertFalse(ff.RELEVANT.search("Tender for office furniture"))


if __name__ == "__main__":
    unittest.main()
