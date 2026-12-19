# 05 — Official sources

All links checked **19 Dec 2026**. FSSAI links come from FSSAI's own regulations index (fetched
through Firecrawl's `fssai-gov-in/food-safety/list_regulations` tool). The skill pack **links**
these documents and summarises them by section number. It never bundles the PDFs (directory
rules, size, and staleness).

Each rule file in `references/in/` will open with:

```
source: <URL>
document: <title, version/compendium date>
sections: <reg/clause numbers used>
in_force_from: <date>
last_checked: <date>
```

## FSSAI: regulations

| Regulation | Amendments page | Text / latest compendium |
|---|---|---|
| Health Supplements, Nutraceuticals, FSDU, FSMP, Functional Food and Novel Food Regulations (2016; operative 2022 version) | https://www.fssai.gov.in/food-law/regulations/amendments/nutraceuticals | https://www.fssai.gov.in/docs/food-law/regulations/Nutraceuticals_Regulations.pdf · https://www.fssai.gov.in/docs/food-law/regulations/Compendium_Nutra_29_09_2021.pdf |
| Labelling and Display Regulations, 2020 | https://www.fssai.gov.in/food-law/regulations/amendments/labelling-display | Compendium **Version IX, 04.12.2026**: https://www.fssai.gov.in/docs/food-law/regulations/Comp_Labelling_Display_Version_IX_04_12_2026.pdf |
| Advertising and Claims Regulations, 2018 | https://www.fssai.gov.in/food-law/regulations/amendments/advertising-claims | https://www.fssai.gov.in/docs/food-law/regulations/Compendium_Advertising_Claims_Regulations_14_12_2022.pdf |
| Licensing and Registration of Food Businesses, 2011 | https://www.fssai.gov.in/food-law/regulations/amendments/licensing-registration | https://www.fssai.gov.in/docs/food-law/regulations/Licensing_Regulations.pdf |
| Food Products Standards and Food Additives, 2011 | https://www.fssai.gov.in/food-law/regulations/amendments/food-products-standards | https://www.fssai.gov.in/docs/food-law/regulations/Food_Additives_Regulations.pdf |
| Contaminants, Toxins and Residues, 2011 | https://www.fssai.gov.in/food-law/regulations/amendments/contaminants-toxins | https://www.fssai.gov.in/docs/food-law/regulations/Contaminants_Regulations.pdf |
| Packaging Regulations, 2018 | https://www.fssai.gov.in/food-law/regulations/amendments/packaging | https://www.fssai.gov.in/docs/food-law/regulations/Compendium_Packaging_(VI).pdf |
| Fortification of Food, 2018 | https://www.fssai.gov.in/food-law/regulations/amendments/fortification-food | https://www.fssai.gov.in/docs/food-law/regulations/Compendium_Food_Fortification_Regulations_05_06_2022.pdf |
| Ayurveda Aahara Regulations, 2022 | — | https://www.fssai.gov.in/docs/food-law/regulations/62789a20b54bdGazette_Notification_Ayurveda_Aahara_09_05_2022.pdf |
| Vegan Foods Regulations, 2022 | https://www.fssai.gov.in/food-law/regulations/amendments/vegan-foods | https://www.fssai.gov.in/docs/food-law/regulations/Compendium-Vegan%20Foods(I).pdf |
| Organic Food Regulations, 2017 | https://www.fssai.gov.in/food-law/regulations/amendments/organic-food | https://www.fssai.gov.in/docs/food-law/regulations/Compendium_Organic_Food_05_06_2022.pdf |

## FSSAI: orders, advisories, approvals

| Item | Link | Why it matters |
|---|---|---|
| Advisory 15 Oct 2026, plant/botanical ingredients: plant part and warning statements (F.No. RCD-02004/7/2025) | found via `fssai-gov-in/food-safety/search_advisories` query "botanical"; the URL is pinned in the rule file when v0.1 is built | The rule change that triggered A1 |
| Office Order 06 May 2026, list of items needing prior approval (NSF&FI, claims, salts/chelates notification…) | https://fssai.gov.in/docs/food-law/regulations/Order%20dt%2006_05_2026.pdf | Which ingredients and claims need FSSAI approval first |
| Labelling & Display First Amendment 2026, in force **1 July 2027** | in the Version IX compendium above | Capsule supplements may drop the macronutrient table when energy is negligible; logos optional on small packs |
| FoSCoS (licence lookup and applications) | https://foscos.fssai.gov.in | Verify a licence number and the address registered against it |

## Other Indian law the pack checks against

| Law / body | Link | Used for |
|---|---|---|
| Drugs and Magic Remedies (Objectionable Advertisements) Act, 1954 (+1963 amendment) | https://www.indiacode.nic.in/handle/123456789/1412 | Schedule of diseases that may not be advertised as treatable |
| Trade Marks Act, 1999, s.107 | https://www.indiacode.nic.in (search "Trade Marks Act") | ™ vs ® |
| Legal Metrology (Packaged Commodities) Rules, 2011, amended up to 13 Feb 2026; Third Amendment in force 1 Jun 2026 | https://consumeraffairs.nic.in/latestnews/legal-metrology-packaged-commodities-rules-2011-all-amendments | Net quantity, MRP, unit sale price, e-commerce declarations |
| ASCI Code + Guidelines for Influencer Advertising; **draft F&B advertising guidelines, 8 Dec 2026** (comments close 10 Jan 2027) | https://www.ascionline.in · AdLaw Compendium: https://www.ascionline.in/wp-content/uploads/2026/03/The-AdLaw-Compendium.pdf | Website and social claims; human-study evidence for health claims (draft) |
| Dept. of Consumer Affairs: guidelines for health & wellness influencers | via https://consumeraffairs.nic.in | Influencer marketing |

## Nutrition reference values

| Source | Link | Note |
|---|---|---|
| ICMR-NIN, Nutrient Requirements for Indians (RDA & EAR), 2020: brief note | https://www.nin.res.in/rdabook/brief_note.pdf | Free official summary |
| ICMR-NIN full report (book, paid) | https://nin.res.in/RDA_Full_Report_2024.html | The only official full text; do **not** link Scribd copies |
| FSSAI Labelling Reg 5(1)(b): 2000 kcal / 67 g fat / 2000 mg sodium | Labelling compendium above | Nutrition-panel %RDA basis (average adult) |

## Research tools (optional, user brings own key)

| Tool | Use |
|---|---|
| Firecrawl `fssai-gov-in/food-safety/{latest_updates, search_advisories, list_regulations}` | Structured FSSAI feed. Tested 19 Dec 2026: the "botanical" query returned the 15 Oct 2026 advisory |
| `firecrawl scrape <pdf-url> --formats markdown` | Read long FSSAI PDFs with tables |
| DataForSEO | India keyword volumes for market research |
| NIH DSLD (dsld.od.nih.gov) | Reference for US-market labels (later jurisdiction) |

## Known paid competitors (for positioning, not for use)

- LabelBlind **FoLSol 2.0**: AI validation of finished artwork against 50+ FSSAI parameters
- **LabelSure** (labelsure.continentalarc.com): AI preliminary FSSAI screening for packaged food
