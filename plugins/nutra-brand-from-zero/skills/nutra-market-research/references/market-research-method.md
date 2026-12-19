# Market research method (India, supplements)

Goal: decide **what to make, for whom, at what price, and what you can honestly say**, from
evidence, before anything is designed.

## 1. Competitor set (10–20 products)

Where to look (use web search; the user's own Firecrawl/DataForSEO accounts if they have them):
- Amazon.in and Flipkart search results and best-seller lists for the ingredient/benefit
- Nykaa, 1mg, Netmeds, PharmEasy (health stores) and Blinkit/Zepto (quick commerce)
- D2C brand sites (check their sitemaps for the full range)

Record per product: brand, product, form, units per pack, serving, servings/day, key ingredient
and mg per serving, **selling price**, MRP, rating and review count, date seen, URL.
Save as CSV → `price_per_serving.py competitors.csv`.

## 2. Demand

- Search volumes for ingredient and benefit keywords in India (DataForSEO, Google Keyword
  Planner, or Google Trends for relative interest).
- Note seasonality and whether demand is ingredient-led ("ashwagandha capsules") or
  benefit-led. Benefit-led terms often cannot legally be used on the label: see step 4.

## 3. Price position

From the price table: ₹/day low, median, high. Pick a position (value / mainstream / premium)
and say what justifies it (dose, standardisation, branded ingredient, format, pack size).
Check the margin: manufacturing quote + packaging + GST + marketplace fees + shipping + ads.

## 4. Claims audit

Run every competitor's title and bullet points through `claims_scan.py`. Many top listings use
words that are **blockers** on a compliant label (disease names, sexual-performance wording,
"doctor recommended"). Don't copy them. Note which honest, ingredient-led claims competitors
make that you **can** make.

## 5. Regulatory pre-screen (before talking to manufacturers)

For every candidate ingredient: `find_ingredient.py <name>`. Not listed → prior approval needed
→ usually drop it. Note schedule daily ranges and duration limits; they shape dose and pack size.

## 6. Output: the brief

Write `market-brief.md` from `assets/market-brief-template.md`: target user, product concept,
key ingredients and doses (within schedule), format, pack, price band, positioning line written
in compliant language, competitor table, risks.
