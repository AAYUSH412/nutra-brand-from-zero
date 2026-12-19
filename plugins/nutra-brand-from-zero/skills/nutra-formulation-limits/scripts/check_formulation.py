#!/usr/bin/env python3
"""Check a product spec's formulation against FSSAI limits. Python 3.9+, standard library only.

  python3 scripts/check_formulation.py spec.json            # markdown report
  python3 scripts/check_formulation.py spec.json --json     # machine-readable

Checks: botanical Latin name + plant part present; Annexure I cautions (FSSAI advisory 15 Oct 2026)
carried in spec.cautions; daily maximum and duration limits from the schedule (limit_* fields);
pack days vs duration limit; nutrients: salt vs elemental basis, %RDA arithmetic, >100% RDA,
<15% RDA with a content claim; declared category vs ingredients.

Exit code 1 when there is at least one BLOCK finding.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nutra_common as nc  # noqa: E402

ADV = "FSSAI advisory 15 Oct 2026"


def check(spec):
    f = nc.Findings()
    for p in nc.validate_spec(spec):
        f.add("block", "spec", p, "spec.schema.json")
    salts = nc.load_salts()
    annex = nc.load_annexure()
    per_day = nc.get(spec, "product.serving.per_day", 1)
    days = nc.days_per_pack(spec)
    cautions = spec.get("cautions") or []
    rows = []

    has_sch3 = False
    for ing in spec.get("ingredients") or []:
        name = ing.get("name", "?")
        kind = ing.get("kind")
        ref = (ing.get("schedule_ref") or "")
        if kind == "isolate" or "Sch III" in ref or "Sch VI" in ref:
            has_sch3 = True

        if not ref:
            f.add("ask", "schedule-ref", "Not yet located in a schedule. Run find_ingredient.py and record schedule_ref",
                  "2022 reg 5(2)(a)", name)

        if kind == "botanical":
            if not ing.get("latin_name"):
                f.add("block", "latin", "Botanical has no Latin name, so it cannot be matched to the schedule", "2022 Sch II / 2016 Sch IV", name)
            if not ing.get("part"):
                f.add("block", "plant-part", "Plant part used is not declared", ADV + " para 6", name)
            if ing.get("preparation") == "extract" and not ing.get("extract_ratio") and not ing.get("standardisation"):
                f.add("ask", "extract-ratio", "Extract with no ratio or standardisation: cannot compare with the raw-herb range",
                      "2022 reg 5(2)(a) note", name)
            for row, part_ok in nc.annexure_matches(ing.get("latin_name"), ing.get("part"), annex):
                if not part_ok:
                    f.add("ask", "annexure-part", "Plant is in Annexure I (#%d) for part(s) %s; this uses '%s'. Confirm whether the caution applies"
                          % (row["annexure_no"], "/".join(row["parts"]), ing.get("part")), ADV + " Annexure I", name)
                    continue
                for c in row["cautions"]:
                    if nc.caution_present(c, cautions):
                        f.add("info", "annexure-ok", "Annexure I #%d caution present: \"%s\"" % (row["annexure_no"], c), ADV, name)
                    else:
                        f.add("block", "annexure-caution", "Must print: \"%s\" (Annexure I #%d)" % (c, row["annexure_no"]), ADV + " Annexure I", name)

        # schedule limits recorded in the spec
        mx, unit, of = ing.get("limit_max_daily"), ing.get("limit_unit"), (ing.get("limit_of") or "ingredient")
        if mx is not None:
            measured = ing.get("active_amount") if of not in ("ingredient", "raw herb") else ing.get("amount")
            if of == "raw herb":
                f.add("ask", "raw-herb", "Limit is in raw-herb terms: convert using the extract ratio before comparing", "schedule row", name)
            elif measured is None:
                f.add("ask", "active-amount", "Limit is on %s: record active_amount (mg of %s per serving)" % (of, of), "schedule row", name)
            else:
                daily = measured * per_day
                if daily > mx:
                    f.add("block", "over-max", "%s %s/day of %s exceeds the schedule maximum %s %s" % (_n(daily), unit, of, _n(mx), unit), "schedule row", name)
                else:
                    f.add("info", "max-ok", "%s %s/day of %s within maximum %s" % (_n(daily), unit, of, _n(mx)), "schedule row", name)
        mn = ing.get("limit_min_daily")
        if mn is not None and ing.get("amount") is not None and of == "ingredient" and ing["amount"] * per_day < mn:
            f.add("warn", "under-min", "Below the schedule's minimum daily level (%s %s)" % (_n(mn), unit), "schedule row", name)
        dur = ing.get("limit_max_duration_days")
        if dur is not None:
            if days is None:
                f.add("ask", "pack-days", "Cannot work out days per pack", "", name)
            elif days > dur:
                f.add("block", "duration", "Pack lasts %s days but the schedule limits use to %s days. Shorten the pack or state duration of use"
                      % (_n(days), _n(dur)), "schedule row; 2022 reg 5(12)(a)(ii)(C)", name)
            else:
                f.add("info", "duration-ok", "Pack lasts %s days, within the %s-day limit. Print 'Duration of use'" % (_n(days), _n(dur)), "2022 reg 5(12)(a)(ii)(C)", name)
            if not nc.get(spec, "product.duration_of_use"):
                f.add("block", "duration-statement", "Schedule sets a duration limit: product.duration_of_use must be printed", "2022 reg 5(12)(a)(ii)(C)", name)

        if kind == "nutrient":
            amt, how = nc.elemental_amount(ing, salts)
            row = {"name": name, "declared": "%s %s" % (_n(ing.get("amount")), ing.get("unit")), "elemental": None, "rda_pct": None, "how": how}
            if amt is None:
                f.add("ask", "basis", "Cannot compute %%RDA: %s" % how, "rda-and-nutrition-panel.md", name)
            else:
                row["elemental"] = "%s %s" % (_n(amt), ing.get("unit"))
                rv = ing.get("rda_value")
                if not rv:
                    f.add("ask", "rda-value", "No RDA value recorded (rda_value, rda_group, rda_source from ICMR-NIN 2020)", "Labelling reg 2(q)", name)
                else:
                    if ing.get("rda_unit") and ing.get("rda_unit") != ing.get("unit"):
                        f.add("block", "rda-unit", "RDA unit %s differs from amount unit %s" % (ing["rda_unit"], ing.get("unit")), "", name)
                    pct = amt * per_day / rv * 100
                    row["rda_pct"] = round(pct, 1)
                    if not ing.get("rda_group") or not ing.get("rda_source"):
                        f.add("block", "rda-basis", "%RDA basis not recorded (rda_group + rda_source)", "Labelling reg 2(q)", name)
                    tg = nc.get(spec, "product.target_user.rda_group")
                    if tg and ing.get("rda_group") and tg.strip().lower() != ing["rda_group"].strip().lower():
                        f.add("block", "rda-group", "RDA group '%s' differs from the product's target '%s'" % (ing["rda_group"], tg), "rda-and-nutrition-panel.md", name)
                    if pct > 100.0001:
                        f.add("block", "over-rda", "%.1f%% of RDA: nutrients may not exceed 1 RDA" % pct, "2022 reg 6(1)(c)(i)/6(2)(c)(ii); 2016 reg 6(2)(iii)", name)
                    elif pct < 15:
                        f.add("warn", "under-15", "%.1f%% of RDA: below 15%%, so no nutrient-content claim may be made for it" % pct, "2022 reg 6(1)(c)(i)", name)
            rows.append(row)

    cat = nc.get(spec, "product.declared_category")
    if cat == "nutraceutical" and not has_sch3:
        f.add("warn", "category", "Declared NUTRACEUTICAL but no Schedule III (2022) / Schedule VI (2016) ingredient is recorded", "2022 reg 6(2)(b); 2016 reg 7(2)(i)", "product")
    if cat == "health_supplement" and has_sch3:
        f.add("warn", "category", "Declared HEALTH SUPPLEMENT but contains a Schedule III/VI ingredient. Check whether it should be NUTRACEUTICAL",
              "2022 reg 6(1)(b)", "product")
    if days is not None:
        f.add("info", "pack", "%s servings per pack, %s days at the stated use" % (_n(nc.servings_per_pack(spec)), _n(days)), "", "product")
    return f, rows


def _n(x):
    if x is None:
        return "?"
    return ("%.3f" % x).rstrip("0").rstrip(".") if isinstance(x, float) else str(x)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    spec = nc.load_json(a.spec)
    f, rows = check(spec)
    if a.json:
        print(json.dumps({"findings": f.items, "nutrients": rows, "disclaimer": nc.DISCLAIMER}, indent=2, ensure_ascii=False))
    else:
        print(f.markdown("Formulation check: %s" % nc.get(spec, "product.name", "")))
        if rows:
            print("\n### Nutrients\n\n| Nutrient | Declared | Elemental / active | % RDA | How |\n|---|---|---|---|---|")
            for r in rows:
                print("| %s | %s | %s | %s | %s |" % (r["name"], r["declared"], r["elemental"] or "?", r["rda_pct"] if r["rda_pct"] is not None else "?", r["how"]))
    sys.exit(1 if f.blocked else 0)


if __name__ == "__main__":
    main()
