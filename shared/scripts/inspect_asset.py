#!/usr/bin/env python3
"""Check a design asset before it goes on a label, and pull design tokens out of an approved SVG proof.

  python3 scripts/inspect_asset.py art.png --print-width-mm 52          # PNG: size, alpha, dpi at print size
  python3 scripts/inspect_asset.py proof.svg                           # SVG: raster-in-disguise, colours, fonts
  python3 scripts/inspect_asset.py proof.svg --tokens tokens.json      # write colours/fonts as starting tokens

Python 3.9+, standard library only.
PNG checks: has an alpha channel (no grey box when placed on a colour), effective dpi >= 300 at
the printed width, colour type. SVG checks: embedded <image> rasters (a PNG wearing an .svg name),
filters/masks (Chrome rasterises them into the PDF), path count, the fill/stroke colours by
frequency, and font families/sizes/weights used in the type. Exit 1 when a print problem is found.
"""
import argparse
import collections
import json
import re
import struct
import sys
import zlib

COLOR_TYPES = {0: "greyscale", 2: "RGB", 3: "palette", 4: "greyscale+alpha", 6: "RGBA"}


def png_info(path):
    with open(path, "rb") as fh:
        b = fh.read()
    if b[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    pos, info = 8, {"trns": False, "dpi": None}
    while pos < len(b):
        ln, typ = struct.unpack(">I4s", b[pos:pos + 8])
        data = b[pos + 8:pos + 8 + ln]
        if typ == b"IHDR":
            w, h, depth, ctype = struct.unpack(">IIBB", data[:10])
            info.update(width=w, height=h, bit_depth=depth, color_type=COLOR_TYPES.get(ctype, ctype))
        elif typ == b"tRNS":
            info["trns"] = True
        elif typ == b"pHYs":
            ppx, ppy, unit = struct.unpack(">IIB", data[:9])
            if unit == 1:
                info["dpi"] = round(ppx * 0.0254)
        elif typ == b"IEND":
            break
        pos += 12 + ln
    info["has_alpha"] = info.get("color_type") in ("RGBA", "greyscale+alpha") or info["trns"]
    return info


def svg_info(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        s = fh.read()
    colours = collections.Counter()
    for m in re.finditer(r'(?:fill|stroke|stop-color)\s*[:=]\s*"?\s*(#[0-9a-fA-F]{3,8}|rgb\([^)]+\))', s):
        c = m.group(1).lower()
        if re.match(r"^#[0-9a-f]{3}$", c):
            c = "#" + "".join(ch * 2 for ch in c[1:])
        colours[c] += 1
    fonts = collections.Counter()
    for m in re.finditer(r'font-family\s*[:=]\s*"?\'?([^;"\'>]+)', s):
        fonts[m.group(1).strip().strip("'\"")] += 1
    sizes = collections.Counter(re.findall(r'font-size\s*[:=]\s*"?([\d.]+(?:px|pt)?)', s))
    weights = collections.Counter(re.findall(r'font-weight\s*[:=]\s*"?(\w+)', s))
    return {
        "embedded_images": len(re.findall(r"<image\b", s)),
        "paths": len(re.findall(r"<path\b", s)),
        "text_elements": len(re.findall(r"<text\b", s)),
        "filters": len(re.findall(r"<filter\b", s)),
        "masks": len(re.findall(r"<mask\b", s)),
        "colours": colours.most_common(12),
        "font_families": fonts.most_common(8),
        "font_sizes": sizes.most_common(12),
        "font_weights": weights.most_common(6),
        "viewbox": (re.search(r'viewBox="([^"]+)"', s) or [None, None])[1],
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--print-width-mm", type=float, help="width the image will print at")
    ap.add_argument("--on-colour", action="store_true", help="the art sits on a coloured panel (alpha required)")
    ap.add_argument("--tokens", help="write starting design tokens from an SVG proof")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    problems, out = [], {}
    if a.file.lower().endswith(".png"):
        out = png_info(a.file)
        if a.print_width_mm:
            out["effective_dpi"] = round(out["width"] / (a.print_width_mm / 25.4))
            if out["effective_dpi"] < 300:
                problems.append("only %d dpi at %.1f mm wide: needs >= 300 dpi (%d px)" % (
                    out["effective_dpi"], a.print_width_mm, round(300 * a.print_width_mm / 25.4)))
        if not out["has_alpha"]:
            msg = "no alpha channel: on a coloured or non-white panel it prints as a rectangle"
            (problems if a.on_colour else out.setdefault("notes", [])).append(msg)
    elif a.file.lower().endswith(".svg"):
        out = svg_info(a.file)
        if out["embedded_images"]:
            problems.append("%d embedded raster image(s): this SVG is (partly) a bitmap. Redraw as paths for marks and logos" % out["embedded_images"])
        if out["filters"] or out["masks"]:
            problems.append("filters/masks present: Chrome rasterises them into the PDF")
        if a.tokens:
            cols = [c for c, _ in out["colours"] if c not in ("#ffffff", "#000000", "none")]
            tokens = {
                "_note": "Starting tokens sampled from %s. Check against the approved proof; Pantone/CMYK values from the printer win for print." % a.file,
                "font": (out["font_families"][0][0] + ", Helvetica, Arial, sans-serif") if out["font_families"] else "Helvetica, Arial, sans-serif",
                "accent": cols[0] if cols else "#0b5cad",
                "band": cols[0] if cols else "#0b5cad",
                "ink": "#1a1a1a",
                "palette_sampled": cols[:6],
            }
            json.dump(tokens, open(a.tokens, "w", encoding="utf-8"), indent=2)
            out["tokens_written"] = a.tokens
    else:
        sys.exit("give a .png or .svg file")
    out["problems"] = problems
    if a.json:
        print(json.dumps(out, indent=2))
    else:
        for k, v in out.items():
            if k != "problems":
                print("%-16s %s" % (k, v))
        for p in problems:
            print("PROBLEM: " + p)
        if not problems:
            print("OK for print on the checks above.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
