#!/usr/bin/env python3
"""Build shared/data/*.json from sources in the repo, so data never drifts from its reference.

  python3 tools/build_data.py

- annexure-i-botanicals.json  <- parsed from shared/references/botanical-advisory-2026-10-15.md
- salts.json                  <- elemental / active fractions calculated from molecular formulas
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(ROOT, "shared", "references")
OUT = os.path.join(ROOT, "shared", "data")

# IUPAC standard atomic weights (abridged, conventional values)
ATOMIC = {
    "H": 1.008, "C": 12.011, "N": 14.007, "O": 15.999, "Na": 22.990, "Mg": 24.305,
    "P": 30.974, "S": 32.06, "Cl": 35.45, "K": 39.098, "Ca": 40.078, "Cr": 51.996,
    "Mn": 54.938, "Fe": 55.845, "Cu": 63.546, "Zn": 65.38, "Se": 78.971, "Mo": 95.95,
    "I": 126.904, "Co": 58.933,
}


def mass(formula):
    """Molar mass of a formula like 'C12H22O14Zn' or 'Mg3(C6H5O7)2' or 'ZnSO4.H2O'."""
    total = 0.0
    for part in formula.split("."):
        m = re.match(r"^(\d+)(.*)$", part)
        mult, part = (int(m.group(1)), m.group(2)) if m else (1, part)
        total += mult * _mass(part)
    return total


def _mass(f):
    stack = [0.0]
    i = 0
    while i < len(f):
        ch = f[i]
        if ch == "(":
            stack.append(0.0)
            i += 1
        elif ch == ")":
            i += 1
            n = re.match(r"\d+", f[i:])
            k = int(n.group()) if n else 1
            i += len(n.group()) if n else 0
            inner = stack.pop()
            stack[-1] += inner * k
        else:
            m = re.match(r"([A-Z][a-z]?)(\d*)", f[i:])
            if not m:
                raise ValueError("bad formula " + f)
            el, n = m.group(1), m.group(2)
            stack[-1] += ATOMIC[el] * (int(n) if n else 1)
            i += len(m.group())
    return stack[0]


# (key, display name, formula, nutrient, element or active formula, count of element/active per formula unit)
SALTS = [
    ("magnesium-oxide", "Magnesium oxide", "MgO", "magnesium", "Mg", 1),
    ("magnesium-citrate", "Magnesium citrate (trimagnesium dicitrate, anhydrous)", "Mg3(C6H5O7)2", "magnesium", "Mg", 3),
    ("magnesium-bisglycinate", "Magnesium bisglycinate", "C4H8MgN2O4", "magnesium", "Mg", 1),
    ("magnesium-carbonate", "Magnesium carbonate", "MgCO3", "magnesium", "Mg", 1),
    ("magnesium-malate", "Magnesium malate", "C4H4MgO5", "magnesium", "Mg", 1),
    ("zinc-oxide", "Zinc oxide", "ZnO", "zinc", "Zn", 1),
    ("zinc-gluconate", "Zinc gluconate (anhydrous)", "C12H22O14Zn", "zinc", "Zn", 1),
    ("zinc-citrate", "Zinc citrate (anhydrous)", "Zn3(C6H5O7)2", "zinc", "Zn", 3),
    ("zinc-bisglycinate", "Zinc bisglycinate", "C4H8N2O4Zn", "zinc", "Zn", 1),
    ("zinc-picolinate", "Zinc picolinate", "C12H8N2O4Zn", "zinc", "Zn", 1),
    ("zinc-sulphate-monohydrate", "Zinc sulphate monohydrate", "ZnSO4.H2O", "zinc", "Zn", 1),
    ("calcium-carbonate", "Calcium carbonate", "CaCO3", "calcium", "Ca", 1),
    ("calcium-citrate", "Calcium citrate (anhydrous)", "Ca3(C6H5O7)2", "calcium", "Ca", 3),
    ("ferrous-fumarate", "Ferrous fumarate", "C4H2FeO4", "iron", "Fe", 1),
    ("ferrous-sulphate", "Ferrous sulphate (anhydrous)", "FeSO4", "iron", "Fe", 1),
    ("ferrous-bisglycinate", "Ferrous bisglycinate", "C4H8FeN2O4", "iron", "Fe", 1),
    ("ferrous-gluconate", "Ferrous gluconate (anhydrous)", "C12H22FeO14", "iron", "Fe", 1),
    ("sodium-selenite", "Sodium selenite", "Na2SeO3", "selenium", "Se", 1),
    ("selenomethionine", "L-Selenomethionine", "C5H11NO2Se", "selenium", "Se", 1),
    ("chromium-picolinate", "Chromium picolinate", "C18H12CrN3O6", "chromium", "Cr", 1),
    ("potassium-iodide", "Potassium iodide", "KI", "iodine", "I", 1),
    ("copper-gluconate", "Copper gluconate (anhydrous)", "C12H22CuO14", "copper", "Cu", 1),
    ("manganese-gluconate", "Manganese gluconate (anhydrous)", "C12H22MnO14", "manganese", "Mn", 1),
    # vitamins: active vitamer per compound
    ("pyridoxine-hcl", "Pyridoxine hydrochloride", "C8H12ClNO3", "vitamin B6 (as pyridoxine)", "C8H11NO3", 1),
    ("thiamine-hcl", "Thiamine hydrochloride", "C12H18Cl2N4OS", "vitamin B1 (as thiamine)", "C12H17N4OS", 1),
    ("thiamine-mononitrate", "Thiamine mononitrate", "C12H17N5O4S", "vitamin B1 (as thiamine)", "C12H17N4OS", 1),
    ("calcium-pantothenate", "Calcium D-pantothenate", "C18H32CaN2O10", "vitamin B5 (as pantothenic acid)", "C9H17NO5", 2),
    ("nicotinamide", "Nicotinamide", "C6H6N2O", "vitamin B3 (as niacin equivalent, 1:1 by weight)", "C6H6N2O", 1),
]

VITAMIN_UNITS = {
    "vitamin_d": {"note": "1 mcg cholecalciferol (D3) = 40 IU", "iu_per_mcg": 40},
    "vitamin_a_retinol": {"note": "1 mcg retinol = 3.33 IU", "iu_per_mcg": 3.33},
    "vitamin_e_d_alpha_tocopherol": {"note": "1 mg d-alpha-tocopherol = 1.49 IU", "iu_per_mg": 1.49},
    "vitamin_e_dl_alpha_tocopheryl_acetate": {"note": "1 mg dl-alpha-tocopheryl acetate = 1 IU (USP)", "iu_per_mg": 1.0},
    "folate_dfe": {"note": "1 mcg folic acid (with food) = 1.7 mcg DFE; 1 mcg food folate = 1 mcg DFE. State which form the RDA uses"},
}


def build_salts():
    rows = []
    for key, name, formula, nutrient, active, n in SALTS:
        mw = mass(formula)
        act = ATOMIC[active] if active in ATOMIC else mass(active)
        rows.append({
            "key": key, "name": name, "formula": formula, "nutrient": nutrient,
            "molar_mass": round(mw, 3), "active": active,
            "fraction": round(n * act / mw, 4),
        })
    return {
        "note": "Calculated from molecular formulas with standard atomic weights. Anhydrous unless stated; "
                "hydrates, and real raw materials, differ. The supplier's certificate of analysis wins.",
        "salts": rows,
        "vitamin_units": VITAMIN_UNITS,
    }


def build_annexure():
    path = os.path.join(REF, "botanical-advisory-2026-10-15.md")
    rows = []
    in_table = False
    for line in open(path, encoding="utf-8"):
        if line.startswith("| # | Botanical name"):
            in_table = True
            continue
        if in_table:
            if not line.startswith("|"):
                break
            if line.startswith("|---"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            num, botanical, part, names, rng, caution = cells
            latin = [re.sub(r"\(syn\)", "", x).replace("*", "").strip()
                     for x in botanical.split(" / ")]
            # keep genus + species only, for matching
            latin_keys = []
            genus = None
            for x in latin:
                words = x.split()
                if not words:
                    continue
                g = words[0].rstrip(".")
                if len(g) <= 2 and genus:   # "C. indica" style abbreviation
                    g = genus
                genus = g
                if len(words) > 1:
                    latin_keys.append((g + " " + words[1]).lower())
            rows.append({
                "annexure_no": int(num),
                "botanical": botanical.replace("*", ""),
                "latin_keys": latin_keys,
                "parts": [p.strip().lower() for p in re.split(r"/", part)],
                "common_names": [n.strip() for n in names.split("/")],
                "permitted_range_raw_herb": rng,
                "cautions": [c.strip() for c in caution.split(";")],
            })
    return {
        "source": "FSSAI advisory 15 Oct 2026, Annexure I",
        "url": "https://fssai.gov.in/docs/food-law/advisory/Advisory%20dated%2015.10.2026%20-%20Warning%20statement%20on%20botanicals.pdf",
        "rows": rows,
    }


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, data in (("salts.json", build_salts()), ("annexure-i-botanicals.json", build_annexure())):
        p = os.path.join(OUT, name)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write("\n")
        print("wrote", os.path.relpath(p, ROOT))


if __name__ == "__main__":
    main()
