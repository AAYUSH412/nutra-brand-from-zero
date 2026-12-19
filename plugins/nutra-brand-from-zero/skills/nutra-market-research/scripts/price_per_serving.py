#!/usr/bin/env python3
"""Compare competitor prices per serving, per day and per mg of a key ingredient.

  python3 scripts/price_per_serving.py competitors.csv
  python3 scripts/price_per_serving.py competitors.csv --sort per_day --json

CSV columns (header row required; extra columns are kept):
  brand,product,price_inr,units_per_pack,units_per_serving,servings_per_day,key_ingredient_mg_per_serving,url

Python 3.9+, standard library only. Prices are what you saw on the date you saw them: record the
date in the file name or a column. Selling price, not MRP, unless you say otherwise.
"""
import argparse
import csv
import json
import statistics
import sys


def fnum(x):
    try:
        return float(str(x).replace(",", "").replace("₹", "").strip())
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--sort", default="per_day", choices=["per_serving", "per_day", "per_100mg_key"])
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    rows = []
    with open(a.csv, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            price, units, ups = fnum(r.get("price_inr")), fnum(r.get("units_per_pack")), fnum(r.get("units_per_serving")) or 1
            spd, key = fnum(r.get("servings_per_day")) or 1, fnum(r.get("key_ingredient_mg_per_serving"))
            if not price or not units:
                print("skipping row without price/units: %s" % r.get("product"), file=sys.stderr)
                continue
            servings = units / ups
            r.update(servings_per_pack=round(servings, 1), days_per_pack=round(servings / spd, 1),
                     per_serving=round(price / servings, 2), per_day=round(price / servings * spd, 2),
                     per_100mg_key=round(price / servings / key * 100, 2) if key else None)
            rows.append(r)
    rows.sort(key=lambda r: (r[a.sort] is None, r[a.sort] or 0))
    if a.json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
        return
    print("| Brand | Product | ₹ | Days/pack | ₹/serving | ₹/day | ₹/100 mg key |\n|---|---|---|---|---|---|---|")
    for r in rows:
        print("| %s | %s | %s | %s | %s | %s | %s |" % (r.get("brand"), r.get("product"), r.get("price_inr"), r["days_per_pack"],
                                                     r["per_serving"], r["per_day"], r["per_100mg_key"] if r["per_100mg_key"] is not None else "-"))
    per_day = [r["per_day"] for r in rows]
    if per_day:
        q = statistics.quantiles(per_day, n=4) if len(per_day) >= 4 else [min(per_day), statistics.median(per_day), max(per_day)]
        print("\n₹/day: low %.2f · median %.2f · high %.2f (n=%d)" % (min(per_day), statistics.median(per_day), max(per_day), len(per_day)))
        if len(per_day) >= 4:
            print("quartiles: %.2f / %.2f / %.2f" % tuple(q))


if __name__ == "__main__":
    main()
