"""Shared helpers for nutra-brand-from-zero scripts. Python 3.9+, standard library only.

Copied into each skill's scripts/ folder by tools/sync_shared.py. Edit the copy in
shared/scripts/, never the per-skill copies.
"""
import datetime
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(HERE)
DATA_DIR = os.path.join(SKILL_DIR, "data")
REF_DIR = os.path.join(SKILL_DIR, "references")

RULES_LAST_CHECKED = "2026-12-19"
AMENDMENT_2027 = datetime.date(2027, 7, 1)

DISCLAIMER = (
    "Checked against rules last reviewed %s. This is a draft check, not regulatory approval. "
    "Have your manufacturer's regulatory team or an FSSAI consultant review it before printing."
    % RULES_LAST_CHECKED
)


# ---------------------------------------------------------------- findings

class Findings(object):
    """Collects problems. severity: block | warn | ask | info."""

    def __init__(self):
        self.items = []

    def add(self, severity, code, message, source=None, where=None):
        self.items.append({"severity": severity, "code": code, "message": message,
                           "source": source, "where": where})

    def count(self, severity):
        return sum(1 for i in self.items if i["severity"] == severity)

    @property
    def blocked(self):
        return self.count("block") > 0

    def markdown(self, title):
        order = {"block": 0, "ask": 1, "warn": 2, "info": 3}
        icon = {"block": "BLOCK", "ask": "ASK", "warn": "WARN", "info": "info"}
        lines = ["## %s" % title, ""]
        if not self.items:
            lines.append("No problems found against the rules checked.")
        else:
            lines.append("| | Where | Finding | Source |")
            lines.append("|---|---|---|---|")
            for i in sorted(self.items, key=lambda x: order[x["severity"]]):
                lines.append("| %s | %s | %s | %s |" % (
                    icon[i["severity"]], _md(i["where"] or ""), _md(i["message"]), _md(i["source"] or "")))
        lines += ["", "Blockers: %d · Questions: %d · Warnings: %d" % (
            self.count("block"), self.count("ask"), self.count("warn")), "", "_%s_" % DISCLAIMER]
        return "\n".join(lines)


def _md(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


# ---------------------------------------------------------------- spec

def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_spec(path):
    spec = load_json(path)
    problems = validate_spec(spec)
    return spec, problems


REQUIRED = {
    "": ["spec_version", "product", "ingredients", "business", "commercial", "package"],
    "product": ["brand", "name", "declared_category", "form", "serving", "pack", "target_user", "veg"],
    "product.serving": ["size", "unit", "per_day"],
    "product.pack": ["count", "unit"],
    "business": ["brand_owner", "consumer_care"],
    "package": ["shape"],
}


def get(obj, dotted, default=None):
    cur = obj
    for part in [p for p in dotted.split(".") if p]:
        if not isinstance(cur, dict) or part not in cur:
            return default
        cur = cur[part]
    return cur


def validate_spec(spec):
    """Light structural validation (no jsonschema dependency). Returns a list of strings."""
    out = []
    if not isinstance(spec, dict):
        return ["spec is not a JSON object"]
    for base, keys in REQUIRED.items():
        node = get(spec, base) if base else spec
        if node is None:
            continue
        for k in keys:
            if not isinstance(node, dict) or k not in node:
                out.append("missing field: %s" % ((base + "." if base else "") + k))
    if get(spec, "spec_version") not in (None, "1"):
        out.append("spec_version must be \"1\"")
    if get(spec, "product.declared_category") not in (None, "health_supplement", "nutraceutical"):
        out.append("product.declared_category must be health_supplement or nutraceutical")
    for i, ing in enumerate(spec.get("ingredients") or []):
        for k in ("name", "kind", "amount", "unit"):
            if k not in ing:
                out.append("ingredients[%d] missing %s" % (i, k))
    for role in ("brand_owner", "manufacturer"):
        lic = get(spec, "business.%s.fssai_licence" % role)
        if lic is not None and not re.match(r"^[0-9]{14}$", str(lic)):
            out.append("business.%s.fssai_licence must be 14 digits" % role)
    return out


# ---------------------------------------------------------------- package geometry (Labelling reg 6)

def pdp_area_cm2(package):
    """Minimum principal display panel area per Labelling reg 6(2). Returns (area, how)."""
    shape = package.get("shape")
    h = package.get("height_mm")
    if package.get("pdp_area_cm2"):
        return float(package["pdp_area_cm2"]), "given in spec"
    if shape == "cylindrical" and h and package.get("diameter_mm"):
        circ = math.pi * package["diameter_mm"]
        return round(0.40 * h * circ / 100.0, 2), "reg 6(2)(b): 40% of height x circumference"
    if shape == "rectangular" and h and package.get("width_mm"):
        return round(0.40 * h * package["width_mm"] / 100.0, 2), "reg 6(2)(a): 40% of height x width of largest panel"
    if package.get("total_surface_cm2"):
        return round(0.20 * package["total_surface_cm2"], 2), "reg 6(2)(c): 20% of total surface"
    return None, "package dimensions missing"


def veg_mark_mm(pdp):
    """(circle diameter, square side) minimums, Labelling reg 5(4)(c)."""
    if pdp is None:
        return None
    if pdp <= 100:
        return (3.0, 6.0)
    if pdp <= 500:
        return (4.0, 8.0)
    if pdp <= 2500:
        return (6.0, 12.0)
    return (8.0, 16.0)


def min_letter_mm(pdp, moulded=False):
    """Minimum numeral/letter height on the PDP, Labelling reg 6(3) Table I."""
    if pdp is None:
        return None
    table = [(200, 1, 2), (500, 2, 4), (2500, 3, 5), (float("inf"), 6, 8)]
    for limit, normal, mould in table:
        if pdp <= limit:
            return float(mould if moulded else normal)


def brand_disclaimer_min_mm(pdp):
    """Advertising & Claims reg 4(7) disclaimer font minimum."""
    if pdp is None:
        return None
    if pdp <= 100:
        return 1.5
    if pdp <= 200:
        return 2.0
    return 3.0


# ---------------------------------------------------------------- dates

def parse_date(s):
    if not s:
        return None
    try:
        return datetime.date.fromisoformat(s)
    except ValueError:
        return None


def print_date(spec):
    return parse_date(get(spec, "commercial.print_date")) or datetime.date.today()


def label_month(yyyy_mm):
    """'2026-12' -> 'DEC 2026' (Labelling reg 5(10)(b)(i))."""
    if not yyyy_mm or not re.match(r"^\d{4}-\d{2}$", yyyy_mm):
        return None
    y, m = yyyy_mm.split("-")
    names = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    return "%s %s" % (names[int(m) - 1], y)


# ---------------------------------------------------------------- pack arithmetic

def servings_per_pack(spec):
    pack = get(spec, "product.pack.count")
    size = get(spec, "product.serving.size")
    if not pack or not size:
        return None
    return pack / float(size)


def days_per_pack(spec):
    sp = servings_per_pack(spec)
    per_day = get(spec, "product.serving.per_day")
    if not sp or not per_day:
        return None
    return sp / float(per_day)


def daily_amount(spec, ing):
    if ing.get("amount") is None:
        return None
    return ing["amount"] * float(get(spec, "product.serving.per_day", 1))


# ---------------------------------------------------------------- data

def load_salts():
    p = os.path.join(DATA_DIR, "salts.json")
    return load_json(p) if os.path.exists(p) else {"salts": []}


def salt_fraction(compound, salts=None):
    if not compound:
        return None
    salts = salts or load_salts()
    key = compound.strip().lower().replace(" ", "-")
    for row in salts.get("salts", []):
        if row["key"] == key or row["name"].lower() == compound.strip().lower():
            return row["fraction"]
    return None


def elemental_amount(ing, salts=None):
    """Return (amount, how) for the element/vitamer, or (None, reason)."""
    if ing.get("amount") is None:
        return None, "amount missing"
    basis = ing.get("basis")
    if basis == "elemental":
        return ing["amount"], "declared as elemental"
    if basis == "compound":
        frac = ing.get("elemental_fraction") or salt_fraction(ing.get("compound"), salts)
        if not frac:
            return None, "compound '%s' unknown: add elemental_fraction from the supplier CoA" % ing.get("compound")
        src = "CoA fraction" if ing.get("elemental_fraction") else "calculated fraction (data/salts.json)"
        return round(ing["amount"] * frac, 3), "%s x %.4f (%s)" % (ing["amount"], frac, src)
    return None, "basis not stated (elemental or compound?)"


def load_annexure():
    p = os.path.join(DATA_DIR, "annexure-i-botanicals.json")
    return load_json(p) if os.path.exists(p) else {"rows": []}


def norm_latin(name):
    if not name:
        return ""
    words = re.sub(r"[^A-Za-z ]", " ", name).lower().split()
    return " ".join(words[:2])


def annexure_matches(latin_name, part=None, annexure=None):
    """Rows of Annexure I matching genus+species (and part, if given)."""
    annexure = annexure or load_annexure()
    key = norm_latin(latin_name)
    hits = []
    for row in annexure.get("rows", []):
        if key and key in row["latin_keys"]:
            part_ok = True
            if part:
                p = part.strip().lower()
                part_ok = any(p == rp or p in rp or rp in p for rp in row["parts"])
            hits.append((row, part_ok))
    return hits


def caution_present(caution, printed):
    c = re.sub(r"\W+", " ", caution.lower()).strip()
    for p in printed or []:
        if c in re.sub(r"\W+", " ", p.lower()):
            return True
    return False
