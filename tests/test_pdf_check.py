import unittest

import _paths  # noqa: F401
import pdf_check as pc


def tiny_pdf():
    objs = [b"<</Type /Catalog /Pages 2 0 R>>", b"<</Type /Pages /Kids [3 0 R] /Count 1>>",
            b"<</Type /Page\n/Parent 2 0 R\n/MediaBox [0 0 283.46 141.73]\n/Contents 4 0 R>>",
            b"<</Length 8>>\nstream\n0 0 m S\nendstream"]
    out, offs = bytearray(b"%PDF-1.4\n"), []
    for i, o in enumerate(objs, 1):
        offs.append(len(out))
        out += b"%d 0 obj\n" % i + o + b"\nendobj\n"
    x = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1)
    for o in offs:
        out += b"%010d 00000 n \n" % o
    out += b"trailer\n<</Size %d\n/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, x)
    return bytes(out)


class Boxes(unittest.TestCase):
    def test_set_boxes_incremental(self):
        b = tiny_pdf()
        nb, trim, bleed = pc.set_boxes(b, (80, 30), 3, 8)   # page 100 x 50 mm
        self.assertTrue(nb.startswith(b))                    # original bytes untouched
        i = pc.info(nb)
        self.assertEqual(i["pages"], 1)
        self.assertAlmostEqual(i["trim_box_pt"][0], 11 * 72 / 25.4, places=1)
        self.assertAlmostEqual(i["trim_box_pt"][2] - i["trim_box_pt"][0], 80 * 72 / 25.4, places=1)
        self.assertAlmostEqual(i["bleed_box_pt"][0], 8 * 72 / 25.4, places=1)
        self.assertIn(b"/Prev", nb[len(b):])


if __name__ == "__main__":
    unittest.main()
