#!/usr/bin/env python3
"""Turn a product spec into label-content.json + a mandatory-declarations checklist.

  python3 scripts/build_label_content.py spec.json --out out/
      -> out/label-content.json   (the single source the artwork skill renders)
      -> out/label-checklist.md   (every mandatory item, present or missing, with its rule)

Python 3.9+, standard library only. Nothing is invented: a missing fact becomes a visible
"MISSING" entry and the script exits 1. Rules: references/nutra-regulations.md,
references/labelling-display.md, references/botanical-advisory-2026-10-15.md.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nutra_common as nc  # noqa: E402

CATEGORY_WORD = {"health_supplement": "HEALTH SUPPLEMENT", "nutraceutical": "NUTRACEUTICAL"}
NUTRITION_BASIS = {"energy_kcal": 2000.0, "total_fat_g": 67.0, "added_sugars_g": 50.0, "sodium_mg": 2000.0}
NUTRITION_ROWS = [
    ("energy_kcal", "Energy", "kcal"), ("protein_g", "Protein", "g"), ("carbohydrate_g", "Carbohydrate", "g"),
    ("total_sugars_g", "Total sugars", "g"), ("added_sugars_g", "Added sugars", "g"),
    ("total_fat_g", "Total fat", "g"), ("sodium_mg", "Sodium", "mg"),
]


def fmt_amount(x, unit):
    if x is None:
        return None
    if x >= 100:
        s = "%.0f" % x
    elif x >= 10:
        s = ("%.1f" % x).rstrip("0").rstrip(".")
    else:
        s = ("%.2f" % x).rstrip("0").rstrip(".")
    return "%s %s" % (s, unit)


def ingredient_line(ing):
    if ing.get("kind") == "botanical":
        parts = [ing.get("name", "")]
        if ing.get("latin_name"):
            parts.append("(%s)" % ing["latin_name"])
        if ing.get("part"):
            parts.append(ing["part"].strip().capitalize())
        prep = (ing.get("preparation") or "").lower()
        parts.append("Ext." if prep == "extract" else (prep.capitalize() if prep else ""))
        line = " ".join(p for p in parts if p)
        extra = [x for x in (ing.get("extract_ratio"), ("std. to " + ing["standardisation"]) if ing.get("standardisation") else None) if x]
        if extra:
            line += " (" + ", ".join(extra) + ")"
    elif ing.get("kind") == "nutrient" and ing.get("basis") == "compound" and ing.get("compound"):
        line = "%s (as %s)" % (ing.get("name"), ing["compound"].replace("-", " "))
    else:
        line = ing.get("name", "")
    mark = (ing.get("branded") or {}).get("mark")
    if mark:
        line += " [%s]" % mark
    return line


def build(spec):
    f = nc.Findings()
    for p in nc.validate_spec(spec):
        f.add("block", "spec", p, "spec.schema.json")
    get = lambda k, d=None: nc.get(spec, k, d)  # noqa: E731
    pdate = nc.print_date(spec)
    after_2027 = pdate >= nc.AMENDMENT_2027
    pdp, pdp_how = nc.pdp_area_cm2(spec.get("package") or {})
    if pdp is None:
        f.add("block", "pdp", "Package dimensions missing: cannot size the veg mark or minimum letter height", "Labelling reg 6(2)", "package")
    veg = nc.veg_mark_mm(pdp)
    salts = nc.load_salts()

    cat = get("product.declared_category")
    form = get("product.form")
    per_day = get("product.serving.per_day", 1)
    size, sunit = get("product.serving.size"), get("product.serving.unit", "")
    count, punit = get("product.pack.count"), get("product.pack.unit", "")

    # ---- composition table
    comp_rows, rda_groups = [], set()
    for ing in spec.get("ingredients") or []:
        amt_show = ing.get("amount")
        rda_pct = None
        if ing.get("kind") == "nutrient":
            el, how = nc.elemental_amount(ing, salts)
            amt_show = el
            if el is None:
                f.add("block", "basis", "%s: %s" % (ing.get("name"), how), "rda-and-nutrition-panel.md", "composition")
            elif ing.get("rda_value"):
                rda_pct = round(el * per_day / ing["rda_value"] * 100)
                if ing.get("rda_group"):
                    rda_groups.add(ing["rda_group"])
            else:
                f.add("block", "rda", "%s: %%RDA missing (rda_value, rda_group, rda_source)" % ing.get("name"), "Nutra 2022 reg 5(12)(a)(ii)(I)", "composition")
        if ing.get("kind") == "botanical" and not ing.get("part"):
            f.add("block", "plant-part", "%s: plant part used missing" % ing.get("name"), "FSSAI advisory 15 Oct 2026", "composition")
        comp_rows.append({"line": ingredient_line(ing), "amount": fmt_amount(amt_show, ing.get("unit", "")),
                          "rda_pct": rda_pct, "kind": ing.get("kind")})
    if len(rda_groups) > 1:
        f.add("block", "rda-mixed", "Several RDA groups in one table: %s" % ", ".join(sorted(rda_groups)), "rda-and-nutrition-panel.md", "composition")
    rda_heading = ("%% RDA based on ICMR-NIN 2020, %s" % sorted(rda_groups)[0]) if rda_groups else None
    serving_label = "Each %s contains" % sunit if size == 1 else "Each serving (%s %s) contains" % (size, sunit)

    # ---- nutrition panel
    nut = spec.get("nutrition_per_serving") or {}
    exempt_possible = after_2027 and form in ("capsule", "tablet", "softgel")
    mass_g = get("product.serving.mass_g")
    nrows = []
    for key, label, unit in NUTRITION_ROWS:
        v = nut.get(key)
        if v is None and not exempt_possible:
            f.add("block", "nutrition", "Nutrition value missing: %s" % label, "Labelling reg 5(3)", "nutrition")
        per100 = round(v * 100.0 / mass_g, 2) if (v is not None and mass_g) else None
        pct = round(v / NUTRITION_BASIS[key] * 100, 1) if (v is not None and key in NUTRITION_BASIS) else None
        nrows.append({"nutrient": label, "unit": unit, "per_100g": per100, "per_serve": v, "rda_pct_per_serve": pct})
    if not mass_g:
        f.add("block" if not exempt_possible else "warn", "serving-mass", "product.serving.mass_g missing: per-100 g values cannot be computed", "Labelling reg 5(3)(b)", "nutrition")
    nutrition = {
        "required": not exempt_possible,
        "note": ("From 1 Jul 2027 capsule/tablet/pill supplements may omit macronutrients when sources of energy are insignificant "
                 "(Labelling reg 5(3)(c)(xiii)). Keep the panel if unsure." if exempt_possible else
                 "Required: print date is before 1 Jul 2027 or the format is not tablet/capsule/pill (Labelling reg 5(3))."),
        "basis_heading": "%RDA per serve based on 2000 kcal energy, 67 g total fat, 50 g added sugar and 2000 mg sodium for an average adult per day",
        "servings_per_pack": nc.servings_per_pack(spec),
        "serving": "%s %s%s" % (size, sunit, (" (%s g)" % mass_g) if mass_g else ""),
        "rows": nrows,
    }

    # ---- ingredients list (descending by weight)
    def weight_mg(ing):
        a, u = ing.get("amount") or 0, ing.get("unit")
        return a * {"g": 1000.0, "mg": 1.0, "mcg": 0.001}.get(u, 0)
    actives = sorted(spec.get("ingredients") or [], key=weight_mg, reverse=True)
    names = [ingredient_line(i) for i in actives]
    exc = ["%s%s" % (e["name"], (" (INS %s)" % e["ins"]) if e.get("ins") else "") for e in (spec.get("excipients") or [])]
    ingredients_list = "Ingredients: " + ", ".join(names + exc)
    f.add("ask", "ingredient-order", "Confirm the excipients' place in descending weight order with the manufacturer (excipient weights are not in the spec)", "Labelling reg 5(2)(b)", "ingredients")

    # ---- statements (Nutra 2022 reg 5(12) + 2016, stricter)
    directions = get("product.directions")
    duration = get("product.duration_of_use")
    statements = [
        {"text": "NOT FOR MEDICINAL USE", "style": "caps-bold", "source": "Nutra 2022 reg 5(12)(a)(ii)(A)"},
        {"text": "Recommended usage: %s" % directions if directions else "MISSING: recommended usage", "source": "Nutra 2022 reg 5(12)(a)(ii)(B)"},
        {"text": "Not to exceed the recommended daily usage.", "style": "bold", "source": "Nutra 2022 reg 5(12)(a)(ii)(D)"},
        {"text": "This product is not to be used as a substitute for a varied diet.", "source": "Nutra 2022 reg 5(12)(a)(ii)(G)"},
        {"text": "Store out of reach of children.", "source": "Nutra 2022 reg 5(12)(a)(ii)(H)"},
    ]
    if not directions:
        f.add("block", "directions", "Recommended usage (directions) missing", "Nutra 2022 reg 5(12)(a)(ii)(B)", "statements")
    if duration:
        statements.insert(2, {"text": "Duration of use: %s" % duration, "source": "Nutra 2022 reg 5(12)(a)(ii)(C)"})
    min_age = get("product.target_user.min_age_years")
    if min_age is not None and min_age < 5:
        statements.append({"text": "For children 2 to 5 years, use only on medical advice.", "source": "Nutra 2022 reg 5(10); 2016 reg 6(1)(i)"})
    f.add("ask", "excess-warning", "Does a danger exist with excess consumption? If yes, add an advisory warning (most labels print one)", "Nutra 2022 reg 5(12)(a)(ii)(E)", "statements")

    # cautions: spec + Annexure I
    cautions = list(spec.get("cautions") or [])
    annex = nc.load_annexure()
    for ing in spec.get("ingredients") or []:
        if ing.get("kind") != "botanical":
            continue
        for row, part_ok in nc.annexure_matches(ing.get("latin_name"), ing.get("part"), annex):
            if part_ok:
                for c in row["cautions"]:
                    if not nc.caution_present(c, cautions):
                        cautions.append("%s (%s)." % (c, ing.get("name")))
                        f.add("info", "annexure-added", "Added Annexure I caution for %s: %s" % (ing.get("name"), c), "FSSAI advisory 15 Oct 2026", "cautions")
    if not cautions:
        f.add("ask", "precautions", "No precautions, side effects, contraindications or interactions listed. Confirm with the manufacturer", "Nutra 2022 reg 5(12)(a)(ii)(F)", "cautions")

    # ---- allergens
    al = spec.get("allergens") or {}
    allergen_lines = []
    if al.get("contains"):
        allergen_lines.append("Contains: " + ", ".join(al["contains"]))
    if al.get("may_contain"):
        allergen_lines.append("May contain: " + ", ".join(al["may_contain"]))

    # ---- parties, licences, logo
    parties, lic_brand = [], get("business.brand_owner.fssai_licence")
    for key in ("brand_owner", "manufacturer"):
        p = get("business." + key)
        if not p:
            continue
        if not p.get("fssai_licence"):
            f.add("block", "licence", "%s FSSAI licence number missing" % key, "Labelling reg 5(7)", "parties")
        parties.append({"role": p.get("role"), "name": p.get("name"), "address": p.get("address"),
                        "licence_line": "Lic. No. %s" % p.get("fssai_licence") if p.get("fssai_licence") else "MISSING"})
    f.add("ask", "address-match", "Confirm each address matches its FSSAI licence exactly (check on foscos.fssai.gov.in)", "Labelling reg 5(6)", "parties")

    # ---- trademarks
    tm_lines = []
    for t in spec.get("trademarks") or []:
        if t.get("symbol") == "®" and not t.get("registration_no"):
            f.add("block", "registered", "'%s' uses ® with no registration number. Use ™ unless registered" % t["mark"], "Trade Marks Act 1999 s.107", "trademarks")
    branded = [i for i in (spec.get("ingredients") or []) if (i.get("branded") or {}).get("mark")]
    for i in branded:
        if not i["branded"].get("approval_received"):
            f.add("warn", "branded-approval", "%s: supplier label approval not recorded" % i["branded"]["mark"], "trademarks-branded-ingredients.md", "trademarks")
    if branded:
        tm_lines.append("® marks are the property of their respective owners.")

    # ---- legal metrology, batch, dates
    mrp = get("commercial.mrp_inr")
    lm = {
        "net_quantity": "%s %s" % (_n(count), (punit.capitalize() + "s") if count and count != 1 and not punit.endswith("s") else punit.capitalize()) if count else "MISSING",
        "mrp": "MRP ₹%.2f (inclusive of all taxes)" % mrp if mrp else "MISSING",
        "unit_sale_price": ("₹%.2f per %s" % (mrp / count, punit)) if (mrp and count) else "MISSING",
        "consumer_care": _care(get("business.consumer_care") or {}),
    }
    for k, v in lm.items():
        if v == "MISSING" or (k == "consumer_care" and not v):
            f.add("block", "lm-" + k, "%s missing" % k.replace("_", " "), "Labelling reg 5(8); Legal Metrology (PC) Rules", "legal metrology")
    batch = {"batch": get("commercial.batch"), "mfg": nc.label_month(get("commercial.mfg")), "exp": nc.label_month(get("commercial.exp"))}
    for k, v in batch.items():
        if not v:
            f.add("block", "date-" + k, "%s missing or not YYYY-MM" % k, "Labelling reg 5(9)/5(10)", "batch")

    category_word = CATEGORY_WORD.get(cat, "MISSING")
    target = get("product.target_user.description")
    if not target:
        f.add("warn", "target", "No target consumer statement (required if formulated for a specific group)", "Nutra 2022 reg 5(12)(a)(i)(B)", "front")

    content = {
        "meta": {"rules_last_checked": nc.RULES_LAST_CHECKED, "print_date": pdate.isoformat(),
                 "rule_set": "with 1 Jul 2027 amendments" if after_2027 else "before 1 Jul 2027 amendments",
                 "disclaimer": nc.DISCLAIMER},
        "geometry": {"pdp_area_cm2": pdp, "pdp_how": pdp_how,
                     "veg_mark_min": {"circle_mm": veg[0], "square_mm": veg[1]} if veg else None,
                     "min_letter_height_mm": nc.min_letter_mm(pdp),
                     "brand_disclaimer_min_mm": nc.brand_disclaimer_min_mm(pdp),
                     "label": (spec.get("package") or {}).get("label")},
        "front": {"brand": get("product.brand"), "brand_symbol": _symbol(spec, get("product.brand")),
                  "fancy_name": get("product.fancy_name"), "name": get("product.name"),
                  "category_word": category_word, "target": target, "veg": get("product.veg"),
                  "net_quantity": lm["net_quantity"]},
        "composition": {"serving_label": serving_label, "rows": comp_rows, "rda_heading": rda_heading},
        "nutrition": nutrition,
        "ingredients_list": ingredients_list,
        "statements": statements,
        "cautions": cautions,
        "allergens": allergen_lines,
        "parties": parties,
        "fssai_logo": {"licence": lic_brand, "artwork": "Insert the official FSSAI logo artwork"},
        "legal_metrology": lm,
        "batch": batch,
        "trademark_lines": tm_lines,
        "storage": get("product.storage"),
    }
    if not get("product.storage"):
        f.add("ask", "storage", "No storage condition. Declare it if the expiry depends on it (Labelling reg 5(10)(c))", "Labelling reg 5(10)(c)", "statements")
    return content, f


def _symbol(spec, brand):
    for t in spec.get("trademarks") or []:
        if brand and t.get("mark", "").lower() == brand.lower():
            return t.get("symbol", "")
    return ""


def _care(c):
    bits = [x for x in (c.get("phone"), c.get("email"), c.get("address")) if x]
    return ("Consumer care: " + " · ".join(bits)) if bits else ""


def _n(x):
    return ("%g" % x) if isinstance(x, (int, float)) else str(x)


def checklist(content, f):
    c = content
    rows = [
        ("Category word on front, caps + bold, next to the name", c["front"]["category_word"] != "MISSING", "Nutra 2022 5(12)(a)(i)(A)"),
        ("Name indicating true nature, front of pack", bool(c["front"]["name"]), "Labelling 5(1)"),
        ("Target consumer group statement", bool(c["front"]["target"]), "Nutra 2022 5(12)(a)(i)(B)"),
        ("Veg/non-veg mark sized for the PDP", c["geometry"]["veg_mark_min"] is not None, "Labelling 5(4)"),
        ("Composition: amount of each ingredient per serving", all(r["amount"] for r in c["composition"]["rows"]), "Nutra 2022 5(12)(a)(iii)(A)"),
        ("%RDA for nutrients with its ICMR-NIN group", c["composition"]["rda_heading"] is not None or not any(r["kind"] == "nutrient" for r in c["composition"]["rows"]), "Nutra 2022 5(12)(a)(ii)(I); Labelling 2(q)"),
        ("Plant part for every botanical", f.count("block") == 0 or not any(i["code"] == "plant-part" for i in f.items), "Advisory 15 Oct 2026"),
        ("Nutrition panel (or 2027 capsule exemption)", (not c["nutrition"]["required"]) or all(r["per_serve"] is not None for r in c["nutrition"]["rows"]), "Labelling 5(3)"),
        ("Ingredients list in descending order", True, "Labelling 5(2)"),
        ("NOT FOR MEDICINAL USE", True, "Nutra 2022 5(12)(a)(ii)(A)"),
        ("Recommended usage", not c["statements"][1]["text"].startswith("MISSING"), "Nutra 2022 5(12)(a)(ii)(B)"),
        ("Not to exceed the recommended daily usage", True, "Nutra 2022 5(12)(a)(ii)(D)"),
        ("Not a substitute for a varied diet", True, "Nutra 2022 5(12)(a)(ii)(G)"),
        ("Store out of reach of children", True, "Nutra 2022 5(12)(a)(ii)(H)"),
        ("Precautions / Annexure I cautions", bool(c["cautions"]), "Nutra 2022 5(12)(a)(ii)(F); Advisory 15 Oct 2026"),
        ("Allergen declaration (if any)", True, "Labelling 5(14)"),
        ("Name and complete address with role words", bool(c["parties"]), "Labelling 5(6)"),
        ("FSSAI logo + brand owner licence (+ manufacturer licence if different)", all(p["licence_line"] != "MISSING" for p in c["parties"]), "Labelling 5(7)"),
        ("Net quantity", c["legal_metrology"]["net_quantity"] != "MISSING", "Labelling 5(8); LM rules"),
        ("MRP inclusive of all taxes", c["legal_metrology"]["mrp"] != "MISSING", "LM rules"),
        ("Unit sale price", c["legal_metrology"]["unit_sale_price"] != "MISSING", "LM rules"),
        ("Consumer care details", bool(c["legal_metrology"]["consumer_care"]), "LM rules"),
        ("Batch number", bool(c["batch"]["batch"]), "Labelling 5(9)"),
        ("Date of manufacture + expiry (MON YYYY)", bool(c["batch"]["mfg"] and c["batch"]["exp"]), "Labelling 5(10)"),
    ]
    out = ["# Mandatory declarations checklist", "",
           "PDP area: %s cm² (%s) · veg mark min: %s · min letter height: %s mm · rule set: %s" % (
               c["geometry"]["pdp_area_cm2"], c["geometry"]["pdp_how"],
               ("circle %(circle_mm)s mm in square %(square_mm)s mm" % c["geometry"]["veg_mark_min"]) if c["geometry"]["veg_mark_min"] else "?",
               c["geometry"]["min_letter_height_mm"], c["meta"]["rule_set"]), "",
           "| | Item | Rule |", "|---|---|---|"]
    for item, ok, rule in rows:
        out.append("| %s | %s | %s |" % ("✓" if ok else "✗", item, rule))
    out += ["", f.markdown("Findings")]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--out", default="out")
    a = ap.parse_args()
    spec = nc.load_json(a.spec)
    content, f = build(spec)
    os.makedirs(a.out, exist_ok=True)
    content["findings"] = f.items
    with open(os.path.join(a.out, "label-content.json"), "w", encoding="utf-8") as fh:
        json.dump(content, fh, indent=2, ensure_ascii=False)
    md = checklist(content, f)
    with open(os.path.join(a.out, "label-checklist.md"), "w", encoding="utf-8") as fh:
        fh.write(md + "\n")
    print(md)
    print("\nWrote %s and %s" % (os.path.join(a.out, "label-content.json"), os.path.join(a.out, "label-checklist.md")))
    sys.exit(1 if f.blocked else 0)


if __name__ == "__main__":
    main()
