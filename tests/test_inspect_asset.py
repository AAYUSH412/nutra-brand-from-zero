import os
import struct
import tempfile
import unittest
import zlib

import _paths  # noqa: F401
import inspect_asset as ia


def png(w, h, ctype):
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    bpp = 4 if ctype == 6 else 3
    raw = b"".join(b"\x00" + b"\x80" * (w * bpp) for _ in range(h))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, ctype, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


class Assets(unittest.TestCase):
    def tmp(self, data, suffix):
        fd, p = tempfile.mkstemp(suffix=suffix)
        os.write(fd, data)
        os.close(fd)
        self.addCleanup(os.remove, p)
        return p

    def test_png_alpha(self):
        self.assertTrue(ia.png_info(self.tmp(png(4, 4, 6), ".png"))["has_alpha"])
        self.assertFalse(ia.png_info(self.tmp(png(4, 4, 2), ".png"))["has_alpha"])

    def test_svg_raster_in_disguise(self):
        p = self.tmp(b'<svg viewBox="0 0 10 10"><image href="data:image/png;base64,AAAA"/><path d="M0 0"/></svg>', ".svg")
        self.assertEqual(ia.svg_info(p)["embedded_images"], 1)

    def test_svg_colours_and_fonts(self):
        p = self.tmp(b'<svg><rect fill="#0B5CAD"/><rect fill="#0b5cad"/><text font-family="Fraunces" font-size="12">A</text></svg>', ".svg")
        i = ia.svg_info(p)
        self.assertEqual(i["colours"][0], ("#0b5cad", 2))
        self.assertEqual(i["font_families"][0][0], "Fraunces")


if __name__ == "__main__":
    unittest.main()
