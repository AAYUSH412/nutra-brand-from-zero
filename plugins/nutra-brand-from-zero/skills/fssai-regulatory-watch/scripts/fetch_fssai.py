#!/usr/bin/env python3
"""List FSSAI publications (advisories, orders, notifications, amendments) newer than a date.

  python3 scripts/fetch_fssai.py                       # since the pack's rules_last_checked date
  python3 scripts/fetch_fssai.py --since 2026-10-01
  python3 scripts/fetch_fssai.py --relevant-only --json
  python3 scripts/fetch_fssai.py --state seen.json --update-state   # for the monthly GitHub Action

Python 3.9+, standard library only. No account or key. Reads public pages of www.fssai.gov.in
only and sends no user data.

How it works: fssai.gov.in is a JavaScript app whose listings ship inside its script files. The
script loads the home page, finds the main bundle, then the listing chunks (Advisories,
Notifications, the Nutraceuticals / Labelling / Claims amendments, What's New), and extracts every
record that has a title and a DD-MM-YYYY date. If FSSAI changes its site this can break: the
script then says so plainly (exit 3) instead of reporting "nothing new". Fallback: the Firecrawl
CLI's FSSAI tools, e.g. `firecrawl scrape fssai-gov-in/food-safety/search_advisories --options '{"query":"nutraceutical"}'`.
"""
import argparse
import datetime
import json
import os
import re
import sys
import urllib.request

BASE = "https://www.fssai.gov.in"
UA = "nutra-brand-from-zero-regulatory-watch/0.1 (+https://github.com/AAYUSH412/nutra-brand-from-zero)"
RULES_LAST_CHECKED = "2026-12-19"
CHUNK_WANTED = re.compile(
    r"assets/((?:Advisories|AdvisoriesDirectionsOrders|AdvisoryArchive|Notifications|NutraceuticalsAmendments|"
    r"LabellingDisplayAmendments|AdvertisingClaimsAmendments|NonSpecificFoodAmendments|RecentWhatsNew|WhatsNew)"
    r"-[A-Za-z0-9_-]+\.js)")
RELEVANT = re.compile(
    r"nutraceutic|health supplement|supplement|label|botanical|plant|claim|advertis|\bRDA\b|schedule|nutra\b|"
    r"FSDU|special dietary|probiotic|prebiotic|vitamin|mineral|ayurveda|aahara|non-specified|NSF|approval of",
    re.I)
RECORD = re.compile(r"\{[^{}]*?(?:\"date\"|\bdate):\"(\d\d-\d\d-\d{4})\"[^{}]*\}")
FIELD = {k: re.compile(r'(?:"%s"|\b%s):"((?:[^"\\]|\\.)*)"' % (k, k)) for k in ("title", "href", "file", "url", "category", "no")}


def get(url, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="replace")


def unescape(s):
    try:
        return json.loads('"%s"' % s)
    except ValueError:
        return s


def extract(js, chunk_name):
    bases = (re.findall(r'"(/docs/[A-Za-z0-9/_.-]+/)"\s*\+', js) + re.findall(r'`(/docs/[A-Za-z0-9/_.-]+/)\$\{', js)
             + [b + "/" for b in re.findall(r'=\s*"(/docs/[A-Za-z0-9/_.-]+[A-Za-z0-9_-])"\s*[,;]', js)])
    base = bases[0] if bases else None
    out = []
    for m in RECORD.finditer(js):
        rec = m.group(0)
        title = FIELD["title"].search(rec)
        if not title:
            continue
        link = None
        for k in ("href", "url"):
            v = FIELD[k].search(rec)
            if v:
                link = unescape(v.group(1))
                break
        if not link:
            v = FIELD["file"].search(rec)
            if v:
                f = unescape(v.group(1))
                link = (base + f) if base else ("file: " + f)
        if link and link.startswith("/"):
            link = BASE + link
        if link:
            link = link.replace(" ", "%20")
        cat = FIELD["category"].search(rec)
        d, mth, y = m.group(1).split("-")
        out.append({
            "date": "%s-%s-%s" % (y, mth, d),
            "title": unescape(title.group(1)).strip(),
            "category": unescape(cat.group(1)) if cat else re.sub(r"-[A-Za-z0-9_-]+\.js$", "", chunk_name),
            "link": link,
            "source_chunk": chunk_name,
        })
    return out


def collect():
    home = get(BASE + "/")
    main = re.search(r'src="(/assets/index-[A-Za-z0-9_-]+\.js)"', home)
    if not main:
        raise RuntimeError("could not find the main script on fssai.gov.in (site changed?)")
    bundle = get(BASE + main.group(1))
    items = extract(bundle, "index")
    chunks = sorted(set(CHUNK_WANTED.findall(bundle)))
    if not chunks:
        raise RuntimeError("no listing chunks found in the FSSAI bundle (site changed?)")
    errors = []
    for ch in chunks:
        try:
            items += extract(get(BASE + "/assets/" + ch), ch)
        except Exception as e:  # keep going; report at the end
            errors.append("%s: %s" % (ch, e))
    uniq, seen = [], set()
    for it in items:
        k = (it["date"], it["title"].lower())
        if k not in seen:
            seen.add(k)
            uniq.append(it)
    if len(uniq) < 50:
        raise RuntimeError("only %d records parsed (expected thousands); the site format has probably changed" % len(uniq))
    uniq.sort(key=lambda x: x["date"], reverse=True)
    return uniq, chunks, errors


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--since", default=RULES_LAST_CHECKED, help="YYYY-MM-DD (default: pack rules_last_checked)")
    ap.add_argument("--relevant-only", action="store_true")
    ap.add_argument("--state", help="JSON file of already-reviewed items (for the GitHub Action)")
    ap.add_argument("--update-state", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        items, chunks, errors = collect()
    except Exception as e:
        print("COULD NOT CHECK FSSAI: %s" % e, file=sys.stderr)
        print("Say so in the verdict, with the pack's last-checked date (%s). Try the Firecrawl FSSAI tools as a fallback." % RULES_LAST_CHECKED, file=sys.stderr)
        sys.exit(3)
    seen = set()
    if a.state and os.path.exists(a.state):
        seen = set(json.load(open(a.state, encoding="utf-8")).get("seen", []))
    new = [i for i in items if i["date"] > a.since and ("%s|%s" % (i["date"], i["title"])) not in seen]
    for i in new:
        i["relevant"] = bool(RELEVANT.search(i["title"]))
    if a.relevant_only:
        new = [i for i in new if i["relevant"]]
    result = {"checked_on": datetime.date.today().isoformat(), "since": a.since, "records_parsed": len(items),
              "newest_record": items[0]["date"] if items else None, "chunks": chunks, "errors": errors, "new": new}
    if a.update_state and a.state:
        allseen = sorted(seen | {"%s|%s" % (i["date"], i["title"]) for i in items if i["date"] > a.since})
        json.dump({"updated": result["checked_on"], "seen": allseen}, open(a.state, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    if a.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return
    print("FSSAI checked on %s: %d records parsed, newest %s. Publications after %s: %d%s" % (
        result["checked_on"], len(items), result["newest_record"], a.since, len(new), " (relevant only)" if a.relevant_only else ""))
    for i in new:
        print("%s %s [%s] %s\n    %s" % ("*" if i.get("relevant") else " ", i["date"], i["category"], i["title"], i["link"] or ""))
    if errors:
        print("\nSome listings could not be read: " + "; ".join(errors))
    print("\n* = mentions a topic this pack covers. Read those documents before relying on the pack's rules.")


if __name__ == "__main__":
    main()
