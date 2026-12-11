# DTC E-Commerce Pricing, Stockout & Storefront App-Stack Benchmark (MIT Open Dataset)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Snapshot Date](https://img.shields.io/badge/Snapshot-2026--12--11%20UTC-0f766e.svg)](#methodology--reproducibility)
[![Variants Sampled](https://img.shields.io/badge/Variants%20Sampled-23%2C773-4f46e5.svg)](#dataset-files)

An open, reproducible, read-only public benchmark of **45 well-known global DTC e-commerce brands** captured on `2026-12-11T08:41:24Z`.

- **42 / 45** storefronts publicly reachable (`42 / 42` Shopify signals detected)
- **29 / 42 (69.0%)** publicly exposing `/products.json`, covering **`23,773` live SKU variants**
- **`23.83%`** mean out-of-stock variant rate across accessible catalogs
- **`32.32%`** mean discounted variant share (strictly validated `compare_at_price > price`)
- **`4.62` avg (`5.0` median)** publicly detected frontend apps & pixels per storefront (peaking at `5.9` avg in Beauty & Personal Care)

---

## Visual Benchmarks

### 1. Top 15 Detected Storefront Apps, Pixels & Checkout Tools

![Top 15 Detected Storefront Apps, Pixels & Checkout Tools](./charts/chart_1_top_shopify_apps_adoption.png)

### 2. Median Catalog Price & Discount vs. Out-of-Stock Rates by Vertical

![Median Catalog Price and Discount vs Out-of-Stock Rates](./charts/chart_2_pricing_and_discount_distribution.png)

### 3. Average Detected Integrations per Storefront by Vertical

![Average Detected Integrations per Storefront by Vertical](./charts/chart_3_app_bloat_by_category.png)

---

## Dataset Files

All CSVs are encoded as **UTF-8 with BOM (`utf-8-sig`)** for clean Microsoft Excel and Google Sheets™ imports, with ISO-8601 `UTC` timestamps.

| File | Description |
| :--- | :--- |
| [`data/storepulse_dtc_pricing_stock_benchmark.csv`](./data/storepulse_dtc_pricing_stock_benchmark.csv) | 45-store pricing, markdown depth, variant stockout rates, catalog accessibility & sitemap counts |
| [`data/storepulse_dtc_pricing_stock_benchmark.json`](./data/storepulse_dtc_pricing_stock_benchmark.json) | Structured JSON mirror of the pricing & stockout benchmark |
| [`data/shopstack_shopify_tech_stack_benchmark.csv`](./data/shopstack_shopify_tech_stack_benchmark.csv) | 42-store detected platform, theme metadata, category counts & full detected app/pixel list |
| [`data/shopstack_app_adoption_ranking.csv`](./data/shopstack_app_adoption_ranking.csv) | Ranked storefront app, analytics pixel & BNPL adoption rates across all 42 reachable stores |
| [`scripts/audit_dtc_storefronts.py`](./scripts/audit_dtc_storefronts.py) | Standalone, zero-API-key Python script to reproduce or refresh this benchmark |

---

## Top 15 Storefront Apps & Pixels (`n = 42` Reachable Shopify Stores)

| Rank | App / Tool | Category | Stores Detected | Adoption % |
| :---: | :--- | :--- | :---: | :---: |
| 1 | **Klaviyo** | Email & SMS | 22 / 42 | **52.4%** |
| 2 | **Google Tag Manager** | Analytics & Pixels | 15 / 42 | **35.7%** |
| 3 | **Elevar** | Analytics & Pixels | 15 / 42 | **35.7%** |
| 4 | **Yotpo** | Reviews & UGC | 15 / 42 | **35.7%** |
| 5 | **Attentive** | Email & SMS | 14 / 42 | **33.3%** |
| 6 | **Google Analytics 4** | Analytics & Pixels | 12 / 42 | **28.6%** |
| 7 | **Rebuy** | Loyalty & Conversion | 11 / 42 | **26.2%** |
| 8 | **Triple Whale** | Analytics & Pixels | 9 / 42 | **21.4%** |
| 9 | **Shop Pay** | Checkout & BNPL | 9 / 42 | **21.4%** |
| 10 | **Gorgias** | Support & Chat | 9 / 42 | **21.4%** |
| 11 | **Microsoft Clarity** | Analytics & Pixels | 7 / 42 | **16.7%** |
| 12 | **Okendo** | Reviews & UGC | 7 / 42 | **16.7%** |
| 13 | **Recharge** | Subscriptions | 7 / 42 | **16.7%** |
| 14 | **Bazaarvoice** | Reviews & UGC | 6 / 42 | **14.3%** |
| 15 | **Gladly** | Support & Chat | 4 / 42 | **9.5%** |

---

## Accessible Store Catalog Snapshot (`n = 29`, `23,773` Variants)

| Brand | Domain | Vertical | SKUs | Variants | Median Price | Discounted % | Out-of-Stock % | Live Check |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Allbirds | `www.allbirds.com` | Apparel & Footwear | 250 | 2,869 | $91.00 | 59.1% | 34.5% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://www.allbirds.com) |
| Brooklinen | `www.brooklinen.com` | Home & Lifestyle | 250 | 2,719 | $229.00 | 20.1% | 16.5% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://www.brooklinen.com) |
| Moment | `www.shopmoment.com` | Accessories & Gear | 250 | 2,315 | $112.58 | 91.3% | 9.9% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://www.shopmoment.com) |
| Cotopaxi | `www.cotopaxi.com` | Apparel & Footwear | 250 | 2,070 | $75.00 | 64.8% | 65.0% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://www.cotopaxi.com) |
| Faherty Brand | `fahertybrand.com` | Apparel & Footwear | 250 | 1,507 | $119.00 | 41.5% | 32.2% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://fahertybrand.com) |
| Marine Layer | `www.marinelayer.com` | Apparel & Footwear | 250 | 1,308 | $118.00 | 27.0% | 27.2% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://www.marinelayer.com) |
| Alo Yoga | `www.aloyoga.com` | Apparel & Footwear | 250 | 1,281 | $128.00 | 18.3% | 54.8% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://www.aloyoga.com) |
| Tentree | `www.tentree.com` | Apparel & Footwear | 250 | 1,007 | $88.00 | 9.9% | 21.2% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://www.tentree.com) |
| Quad Lock | `www.quadlockcase.com` | Accessories & Gear | 248 | 998 | $54.98 | 1.5% | 0.3% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://www.quadlockcase.com) |
| Ciele Athletics | `cieleathletics.com` | Apparel & Footwear | 250 | 954 | $80.00 | 38.0% | 11.8% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://cieleathletics.com) |
| Kylie Cosmetics | `kyliecosmetics.com` | Beauty & Personal Care | 225 | 671 | $28.00 | 12.5% | 22.5% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://kyliecosmetics.com) |
| Parachute Home | `www.parachutehome.com` | Home & Lifestyle | 250 | 661 | $149.50 | 15.1% | 32.4% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://www.parachutehome.com) |
| Our Place | `fromourplace.com` | Home & Lifestyle | 134 | 610 | $99.00 | 86.6% | 29.5% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://fromourplace.com) |
| Liquid Death | `liquiddeath.com` | Food & Beverage | 202 | 556 | $40.00 | 11.3% | 51.3% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://liquiddeath.com) |
| Pura Vida | `www.puravidabracelets.com` | Accessories & Gear | 250 | 529 | $11.20 | 87.0% | 17.6% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://www.puravidabracelets.com) |
| Native | `www.nativecos.com` | Beauty & Personal Care | 105 | 513 | $13.00 | 35.7% | 8.2% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://www.nativecos.com) |
| Fellow | `fellowproducts.com` | Home & Lifestyle | 250 | 474 | $29.95 | 13.7% | 38.0% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://fellowproducts.com) |
| Death Wish Coffee | `www.deathwishcoffee.com` | Food & Beverage | 145 | 405 | $35.00 | 32.6% | 12.8% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://www.deathwishcoffee.com) |
| Glossier | `www.glossier.com` | Beauty & Personal Care | 118 | 357 | $24.00 | 6.4% | 2.2% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://www.glossier.com) |
| Great Jones | `greatjonesgoods.com` | Home & Lifestyle | 53 | 319 | $56.00 | 96.5% | 39.8% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://greatjonesgoods.com) |
| ColourPop | `colourpop.com` | Beauty & Personal Care | 250 | 250 | $14.00 | 0.4% | 12.4% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://colourpop.com) |
| MVMT | `www.mvmt.com` | Accessories & Gear | 250 | 250 | $75.00 | 75.6% | 21.6% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://www.mvmt.com) |
| Merit Beauty | `www.meritbeauty.com` | Beauty & Personal Care | 93 | 246 | $34.20 | 36.6% | 4.9% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://www.meritbeauty.com) |
| Magic Spoon | `magicspoon.com` | Food & Beverage | 140 | 241 | $15.45 | 5.4% | 8.3% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://magicspoon.com) |
| Rhode | `www.rhodeskin.com` | Beauty & Personal Care | 145 | 201 | $25.00 | 0.0% | 41.8% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://www.rhodeskin.com) |
| Summer Fridays | `summerfridays.com` | Beauty & Personal Care | 162 | 194 | $32.00 | 19.1% | 20.6% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://summerfridays.com) |
| Olipop | `drinkolipop.com` | Food & Beverage | 44 | 104 | $35.99 | 0.0% | 33.6% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://drinkolipop.com) |
| Beardbrand | `www.beardbrand.com` | Beauty & Personal Care | 65 | 96 | $35.50 | 6.2% | 8.3% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://www.beardbrand.com) |
| Fly By Jing | `flybyjing.com` | Food & Beverage | 35 | 68 | $42.98 | 25.0% | 11.8% | [Inspect](https://tlprojectlab.xyz/tools/shopify-detector/?url=https://flybyjing.com) |

---

## Methodology & Reproducibility

- **Scope**: Publicly accessible homepage HTML, public `/products.json?limit=250` (or WooCommerce Store API / Schema.org JSON-LD fallback), and `/sitemap.xml`. Zero authentication, zero personal data (PII), polite `1.0s` delay per store, `12s` timeout.
- **Honest Caveats**: Static HTML detection represents a lower bound (client-side scripts injected post-load via GTM are not executed); `13/42` reachable stores intentionally restrict `/products.json` (`403`/`404`) and `3/45` (`Bombas`, `Solo Stove`, `Ridge`) returned edge `403`/`429`.

```bash
pip install requests pandas matplotlib
python scripts/audit_dtc_storefronts.py
```

---

## Companion Open & Free Tools

- **Automated Competitor Price, Stock & App Tracking in Google Sheets™**: [StorePulse for Google Sheets™](https://workspace.google.com/marketplace/app/storepulse/942749009920) ([Product Page](https://tlprojectlab.xyz/storepulse/)) — Zero-CASA add-on (zero Google Drive™ or Gmail™ scopes) with 4-tab longitudinal price history, stockout alerts & Slack/Discord webhooks.
- **Instant Browser Tech-Stack Inspector**: [ShopStack Radar](https://tlprojectlab.xyz/shopstack-radar/) ([Microsoft Edge Add-ons](https://microsoftedge.microsoft.com/addons/detail/bejklphjplahojahihhgbokmgjnejbmo)) or try the zero-signup web tool at [tlprojectlab.xyz/tools/shopify-detector/](https://tlprojectlab.xyz/tools/shopify-detector/).

---

*Maintained by [TLProject Lab](https://tlprojectlab.xyz) (`hello@tlprojectlab.xyz`). Shopify® is a registered trademark of Shopify Inc.; Google Sheets™, Google Drive™, and Gmail™ are trademarks of Google LLC.*
