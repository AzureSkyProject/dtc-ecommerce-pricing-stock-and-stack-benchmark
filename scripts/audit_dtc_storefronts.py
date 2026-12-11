#!/usr/bin/env python3
"""
TLProject Lab — Wave 7 Public DTC & Shopify Storefront Benchmark Auditor (Google Colab Ready)

Purpose:
  Single-run empirical benchmark auditing 45 well-known public DTC / Shopify / WooCommerce
  storefronts using ONLY publicly accessible endpoints (homepage HTML, public /products.json
  or WooCommerce Store API / Schema.org JSON-LD, and public /sitemap.xml).

Outputs (saved in ./wave7_benchmark_output/ and zipped to tlproject_wave7_dtc_benchmark.zip):
  1. storepulse_dtc_pricing_stock_benchmark.csv   (UTF-8 BOM, for DR96 GitHub MIT dataset)
  2. storepulse_dtc_pricing_stock_benchmark.json
  3. shopstack_shopify_tech_stack_benchmark.csv   (UTF-8 BOM, for ShopStack Radar article)
  4. shopstack_app_adoption_ranking.csv           (UTF-8 BOM, ranked app & pixel adoption %)
  5. benchmark_summary_tables.md                  (Ready-to-paste English GFM stats tables)
  6. chart_1_top_shopify_apps_adoption.png        (300 DPI publication chart)
  7. chart_2_pricing_and_discount_distribution.png
  8. chart_3_app_bloat_by_category.png

Compliance & Ethics:
  - Strictly read-only public pages; zero authentication; zero personal/PII data extracted.
  - Polite rate limiting (1.0s delay between stores) and strict 12s HTTP timeouts.
  - Zero API keys or Google Cloud billing required; runs natively in standard Google Colab.
"""

from __future__ import annotations

import json
import math
import os
import re
import statistics
import time
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import requests

# ---------------------------------------------------------------------------
# 1. Configuration & Curated Public DTC Storefront Cohort (45 Brands)
# ---------------------------------------------------------------------------

OUTPUT_DIR = Path("wave7_benchmark_output")
ZIP_PATH = Path("tlproject_wave7_dtc_benchmark.zip")
REQUEST_TIMEOUT = 12
INTER_STORE_DELAY_SEC = 1.0
USER_AGENT = (
    "Mozilla/5.0 (compatible; TLProjectLab-PublicBenchmark/1.0; "
    "+https://tlprojectlab.xyz/tools/shopify-detector/)"
)

PUBLIC_DTC_STORES: List[Tuple[str, str, str]] = [
    # (Brand Name, Public Domain, Vertical)
    # Apparel & Footwear (12)
    ("Allbirds", "www.allbirds.com", "Apparel & Footwear"),
    ("Gymshark", "www.gymshark.com", "Apparel & Footwear"),
    ("Bombas", "bombas.com", "Apparel & Footwear"),
    ("Chubbies", "www.chubbiesshorts.com", "Apparel & Footwear"),
    ("Tentree", "www.tentree.com", "Apparel & Footwear"),
    ("Cotopaxi", "www.cotopaxi.com", "Apparel & Footwear"),
    ("Vuori", "vuoriclothing.com", "Apparel & Footwear"),
    ("Alo Yoga", "www.aloyoga.com", "Apparel & Footwear"),
    ("Faherty Brand", "fahertybrand.com", "Apparel & Footwear"),
    ("Tecovas", "www.tecovas.com", "Apparel & Footwear"),
    ("Ciele Athletics", "cieleathletics.com", "Apparel & Footwear"),
    ("Marine Layer", "www.marinelayer.com", "Apparel & Footwear"),
    # Beauty & Personal Care (9)
    ("ColourPop", "colourpop.com", "Beauty & Personal Care"),
    ("Glossier", "www.glossier.com", "Beauty & Personal Care"),
    ("Beardbrand", "www.beardbrand.com", "Beauty & Personal Care"),
    ("Native", "www.nativecos.com", "Beauty & Personal Care"),
    ("Kylie Cosmetics", "kyliecosmetics.com", "Beauty & Personal Care"),
    ("Rhode", "www.rhodeskin.com", "Beauty & Personal Care"),
    ("Summer Fridays", "summerfridays.com", "Beauty & Personal Care"),
    ("Dr. Squatch", "www.drsquatch.com", "Beauty & Personal Care"),
    ("Merit Beauty", "www.meritbeauty.com", "Beauty & Personal Care"),
    # Home & Lifestyle (9)
    ("Brooklinen", "www.brooklinen.com", "Home & Lifestyle"),
    ("Ruggable", "ruggable.com", "Home & Lifestyle"),
    ("Our Place", "fromourplace.com", "Home & Lifestyle"),
    ("Caraway", "www.carawayhome.com", "Home & Lifestyle"),
    ("Fellow", "fellowproducts.com", "Home & Lifestyle"),
    ("Solo Stove", "www.solostove.com", "Home & Lifestyle"),
    ("Parachute Home", "www.parachutehome.com", "Home & Lifestyle"),
    ("Boll & Branch", "www.bollandbranch.com", "Home & Lifestyle"),
    ("Great Jones", "greatjonesgoods.com", "Home & Lifestyle"),
    # Food & Beverage (7)
    ("Olipop", "drinkolipop.com", "Food & Beverage"),
    ("Liquid Death", "liquiddeath.com", "Food & Beverage"),
    ("Death Wish Coffee", "www.deathwishcoffee.com", "Food & Beverage"),
    ("Huel", "huel.com", "Food & Beverage"),
    ("Chamberlain Coffee", "chamberlaincoffee.com", "Food & Beverage"),
    ("Fly By Jing", "flybyjing.com", "Food & Beverage"),
    ("Magic Spoon", "magicspoon.com", "Food & Beverage"),
    # Accessories, Tech & Outdoor Gear (8)
    ("Ridge", "ridge.com", "Accessories & Gear"),
    ("Peak Design", "www.peakdesign.com", "Accessories & Gear"),
    ("Moment", "www.shopmoment.com", "Accessories & Gear"),
    ("Quad Lock", "www.quadlockcase.com", "Accessories & Gear"),
    ("BruMate", "www.brumate.com", "Accessories & Gear"),
    ("MVMT", "www.mvmt.com", "Accessories & Gear"),
    ("Pura Vida", "www.puravidabracelets.com", "Accessories & Gear"),
    ("Mejuri", "mejuri.com", "Accessories & Gear"),
]

# ---------------------------------------------------------------------------
# 2. Deterministic Storefront App, Pixel & Payment Fingerprints
# ---------------------------------------------------------------------------

APP_SIGNATURES: Dict[str, Tuple[str, List[str]]] = {
    # App Name: (Category, [regex patterns against lowercased HTML])
    "Klaviyo": ("Email & SMS", [r"static\.klaviyo\.com", r"klaviyo\.js", r"_learnq"]),
    "Omnisend": ("Email & SMS", [r"omnisnippet1\.com", r"omnisend\.com"]),
    "Attentive": ("Email & SMS", [r"cdn\.attn\.tv", r"attentivemobile\.com"]),
    "Postscript": ("Email & SMS", [r"sdk\.postscript\.io", r"postscript\.io"]),
    "Judge.me": ("Reviews & UGC", [r"cdn\.judge\.me", r"jdgm-widget"]),
    "Yotpo": ("Reviews & UGC", [r"staticw2\.yotpo\.com", r"cdn-widgetsrepository\.yotpo\.com"]),
    "Okendo": ("Reviews & UGC", [r"cdn-static\.okendo\.io", r"d3hw6dc1ow8pp2\.cloudfront\.net"]),
    "Loox": ("Reviews & UGC", [r"loox\.io/widget", r"loox-reviews"]),
    "Stamped": ("Reviews & UGC", [r"cdn1\.stamped\.io", r"stamped-main-widget"]),
    "Junip": ("Reviews & UGC", [r"juniphq\.com", r"junip-product-summary"]),
    "Bazaarvoice": ("Reviews & UGC", [r"apps\.bazaarvoice\.com", r"display\.ugc\.bazaarvoice\.com"]),
    "Recharge": ("Subscriptions", [r"static\.rechargecdn\.com", r"rechargeapps\.com"]),
    "Skio": ("Subscriptions", [r"skio\.com", r"cdn\.skio\.com"]),
    "Ordergroove": ("Subscriptions", [r"static\.ordergroove\.com"]),
    "Gorgias": ("Support & Chat", [r"config\.gorgias\.chat", r"gorgias-chat"]),
    "Zendesk": ("Support & Chat", [r"static\.zdassets\.com", r"zopim\.com"]),
    "Intercom": ("Support & Chat", [r"widget\.intercom\.io"]),
    "Gladly": ("Support & Chat", [r"cdn\.gladly\.com"]),
    "Loop Returns": ("Returns & Post-Purchase", [r"loopreturns\.com", r"onsite\.loopreturns"]),
    "AfterShip": ("Returns & Post-Purchase", [r"aftership\.com", r"am-cdn\.com"]),
    "Route": ("Returns & Post-Purchase", [r"cdn\.routeapp\.io", r"route-widget"]),
    "Narvar": ("Returns & Post-Purchase", [r"narvar\.com"]),
    "Smile.io": ("Loyalty & Conversion", [r"cdn\.sweettooth\.io", r"smile\.io"]),
    "LoyaltyLion": ("Loyalty & Conversion", [r"sdk\.loyaltylion\.net"]),
    "Rebuy": ("Loyalty & Conversion", [r"cdn\.rebuyengine\.com", r"rebuyengine\.com"]),
    "Nosto": ("Loyalty & Conversion", [r"connect\.nosto\.com"]),
    "Privy": ("Loyalty & Conversion", [r"widget\.privy\.com"]),
    "Algolia": ("Search & Merchandising", [r"algolia\.net", r"algoliasearch"]),
    "Searchspring": ("Search & Merchandising", [r"searchspring\.net"]),
    "Google Tag Manager": ("Analytics & Pixels", [r"googletagmanager\.com/gtm\.js"]),
    "Google Analytics 4": ("Analytics & Pixels", [r"googletagmanager\.com/gtag/js", r"google-analytics\.com"]),
    "Meta Pixel": ("Analytics & Pixels", [r"connect\.facebook\.net/[^\"']*fbevents\.js", r"fbq\("]),
    "TikTok Pixel": ("Analytics & Pixels", [r"analytics\.tiktok\.com"]),
    "Pinterest Tag": ("Analytics & Pixels", [r"s\.pinimg\.com/ct/core\.js", r"pintrk\("]),
    "Snap Pixel": ("Analytics & Pixels", [r"sc-static\.net/scevent\.min\.js"]),
    "Triple Whale": ("Analytics & Pixels", [r"api\.config-security\.com", r"triplewhale", r"triplepixel"]),
    "Elevar": ("Analytics & Pixels", [r"getelevar\.com", r"elevar"]),
    "Northbeam": ("Analytics & Pixels", [r"j\.northbeam\.io"]),
    "Hotjar": ("Analytics & Pixels", [r"static\.hotjar\.com"]),
    "Microsoft Clarity": ("Analytics & Pixels", [r"clarity\.ms/tag"]),
    "Shop Pay": ("Checkout & BNPL", [r"shop\.app/pay", r"shopify-payment-button", r"shop_pay"]),
    "Klarna": ("Checkout & BNPL", [r"x\.klarnacdn\.net", r"klarna-placement"]),
    "Afterpay": ("Checkout & BNPL", [r"static\.afterpay\.com", r"afterpay-placement"]),
    "Affirm": ("Checkout & BNPL", [r"cdn1\.affirm\.com"]),
}


# ---------------------------------------------------------------------------
# 3. Extraction & Normalization Helpers
# ---------------------------------------------------------------------------

def create_session() -> requests.Session:
    session = requests.Session()
    session.headers.update(
        {
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/json;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        }
    )
    return session


def detect_platform_and_theme(html: str, headers: Dict[str, str]) -> Dict[str, Any]:
    lower = html.lower()
    header_blob = " ".join(f"{k}:{v}" for k, v in headers.items()).lower()

    is_shopify = (
        "cdn.shopify.com" in lower
        or "shopify.theme" in lower
        or "x-shopid" in header_blob
        or "myshopify.com" in lower
    )
    is_shopify_plus = is_shopify and (
        "shopify plus" in lower
        or "checkout.shopifycs.com" in lower
        or "/checkouts/internal/" in lower
    )
    is_woo = (
        "woocommerce" in lower
        or "wp-content/plugins/woocommerce" in lower
        or "wc-blocks" in lower
    )

    platform = "shopify" if is_shopify else ("woocommerce" if is_woo else "generic")

    theme_name = ""
    theme_id = ""
    theme_store_id = ""
    theme_match = re.search(r"Shopify\.theme\s*=\s*(\{[^;]{1,800}\})", html)
    if theme_match:
        raw_theme = theme_match.group(1)
        m_name = re.search(r'"name"\s*:\s*"([^"]+)"', raw_theme)
        m_id = re.search(r'"id"\s*:\s*(\d+)', raw_theme)
        m_store_id = re.search(r'"theme_store_id"\s*:\s*(\d+|null)', raw_theme)
        if m_name:
            theme_name = m_name.group(1).strip()
        if m_id:
            theme_id = m_id.group(1)
        if m_store_id and m_store_id.group(1) != "null":
            theme_store_id = m_store_id.group(1)

    currency = ""
    cur_match = re.search(r'"active"\s*:\s*"([A-Z]{3})"', html)
    if cur_match:
        currency = cur_match.group(1)
    elif '"priceCurrency"' in html:
        cur2 = re.search(r'"priceCurrency"\s*:\s*"([A-Z]{3})"', html)
        if cur2:
            currency = cur2.group(1)

    return {
        "platform": platform,
        "is_shopify_plus_signal": is_shopify_plus,
        "theme_name": theme_name,
        "theme_id": theme_id,
        "theme_store_id": theme_store_id,
        "currency": currency or "USD",
    }


def detect_apps(html: str) -> List[Tuple[str, str]]:
    lower = html.lower()
    found: List[Tuple[str, str]] = []
    for app_name, (category, patterns) in APP_SIGNATURES.items():
        if any(re.search(pat, lower) for pat in patterns):
            found.append((app_name, category))
    return found


def safe_float(value: Any) -> Optional[float]:
    if value is None:
        return None
    try:
        cleaned = re.sub(r"[^0-9.\-]", "", str(value))
        if not cleaned:
            return None
        num = float(cleaned)
        return num if math.isfinite(num) and num >= 0 else None
    except ValueError:
        return None


def fetch_shopify_catalog(session: requests.Session, base_url: str) -> Tuple[str, List[Dict[str, Any]]]:
    try:
        resp = session.get(f"{base_url}/products.json?limit=250", timeout=REQUEST_TIMEOUT)
        if resp.status_code != 200:
            return f"http_{resp.status_code}", []
        data = resp.json()
        products = data.get("products", [])
        if not isinstance(products, list) or not products:
            return "empty_catalog", []
        normalized: List[Dict[str, Any]] = []
        for prod in products:
            variants = prod.get("variants") or []
            for var in variants:
                price = safe_float(var.get("price"))
                compare_at = safe_float(var.get("compare_at_price"))
                if compare_at is not None and price is not None and compare_at <= price:
                    compare_at = None
                normalized.append(
                    {
                        "product_id": str(prod.get("id", "")),
                        "product_type": str(prod.get("product_type") or "").strip(),
                        "price": price,
                        "compare_at_price": compare_at,
                        "available": bool(var.get("available", True)),
                    }
                )
        return "shopify_products_json", normalized
    except Exception:
        return "catalog_error", []


def fetch_woo_catalog(session: requests.Session, base_url: str) -> Tuple[str, List[Dict[str, Any]]]:
    try:
        resp = session.get(f"{base_url}/wp-json/wc/store/v1/products?per_page=100", timeout=REQUEST_TIMEOUT)
        if resp.status_code != 200:
            return f"http_{resp.status_code}", []
        products = resp.json()
        if not isinstance(products, list) or not products:
            return "empty_catalog", []
        normalized: List[Dict[str, Any]] = []
        for prod in products:
            prices = prod.get("prices") or {}
            minor = int(prices.get("currency_minor_unit", 2) or 2)
            scale = 10 ** minor
            price = safe_float(prices.get("price"))
            regular = safe_float(prices.get("regular_price"))
            if price is not None:
                price = price / scale
            if regular is not None:
                regular = regular / scale
            compare_at = regular if (regular and price and regular > price) else None
            normalized.append(
                {
                    "product_id": str(prod.get("id", "")),
                    "product_type": "",
                    "price": price,
                    "compare_at_price": compare_at,
                    "available": bool(prod.get("is_in_stock", True)),
                }
            )
        return "woo_store_api", normalized
    except Exception:
        return "catalog_error", []


def parse_jsonld_products(html: str) -> Tuple[str, List[Dict[str, Any]]]:
    blocks = re.findall(
        r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
        html,
        flags=re.IGNORECASE | re.DOTALL,
    )
    items: List[Dict[str, Any]] = []
    for raw in blocks:
        try:
            payload = json.loads(raw.strip())
        except Exception:
            continue
        nodes = payload if isinstance(payload, list) else [payload]
        expanded: List[Dict[str, Any]] = []
        for node in nodes:
            if isinstance(node, dict):
                if isinstance(node.get("@graph"), list):
                    expanded.extend([g for g in node["@graph"] if isinstance(g, dict)])
                else:
                    expanded.append(node)
        for node in expanded:
            node_type = str(node.get("@type", "")).lower()
            if "product" not in node_type:
                continue
            offers = node.get("offers")
            offer_list = offers if isinstance(offers, list) else ([offers] if isinstance(offers, dict) else [])
            for off in offer_list:
                if not isinstance(off, dict):
                    continue
                price = safe_float(off.get("price"))
                avail = str(off.get("availability", "")).lower()
                in_stock = "outofstock" not in avail
                if price is not None:
                    items.append(
                        {
                            "product_id": str(node.get("sku") or node.get("name") or len(items)),
                            "product_type": str(node.get("category") or ""),
                            "price": price,
                            "compare_at_price": None,
                            "available": in_stock,
                        }
                    )
    return ("jsonld_product", items) if items else ("no_public_catalog", [])


def estimate_sitemap_urls(session: requests.Session, base_url: str) -> Optional[int]:
    try:
        resp = session.get(f"{base_url}/sitemap.xml", timeout=REQUEST_TIMEOUT)
        if resp.status_code != 200 or "<loc>" not in resp.text:
            return None
        return len(re.findall(r"<loc>", resp.text))
    except Exception:
        return None


def summarize_catalog(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not rows:
        return {
            "unique_products_sampled": 0,
            "variants_sampled": 0,
            "min_price": None,
            "median_price": None,
            "avg_price": None,
            "max_price": None,
            "discounted_variant_pct": None,
            "avg_discount_depth_pct": None,
            "out_of_stock_variant_pct": None,
        }

    prices = [r["price"] for r in rows if r["price"] is not None and r["price"] > 0]
    unique_products = len({r["product_id"] for r in rows if r["product_id"]})
    discount_depths: List[float] = []
    oos_count = 0

    for r in rows:
        if not r["available"]:
            oos_count += 1
        p, cap = r["price"], r["compare_at_price"]
        if p is not None and cap is not None and cap > p > 0:
            discount_depths.append(((cap - p) / cap) * 100.0)

    total_variants = len(rows)
    return {
        "unique_products_sampled": unique_products,
        "variants_sampled": total_variants,
        "min_price": round(min(prices), 2) if prices else None,
        "median_price": round(statistics.median(prices), 2) if prices else None,
        "avg_price": round(statistics.mean(prices), 2) if prices else None,
        "max_price": round(max(prices), 2) if prices else None,
        "discounted_variant_pct": round((len(discount_depths) / total_variants) * 100.0, 2),
        "avg_discount_depth_pct": round(statistics.mean(discount_depths), 2) if discount_depths else 0.0,
        "out_of_stock_variant_pct": round((oos_count / total_variants) * 100.0, 2),
    }


# ---------------------------------------------------------------------------
# 4. Main Audit Runner
# ---------------------------------------------------------------------------

def audit_all_stores() -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, str]:
    session = create_session()
    audited_at_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    pricing_records: List[Dict[str, Any]] = []
    stack_records: List[Dict[str, Any]] = []
    app_counter: Counter = Counter()
    app_categories: Dict[str, str] = {}
    reachable_stores = 0

    print(f"[INFO] Starting Wave 7 benchmark audit across {len(PUBLIC_DTC_STORES)} public DTC stores ({audited_at_utc})")

    for idx, (brand, domain, vertical) in enumerate(PUBLIC_DTC_STORES, start=1):
        base_url = f"https://{domain}"
        print(f"  [{idx:02d}/{len(PUBLIC_DTC_STORES)}] Auditing {brand} ({domain}) ...", end=" ", flush=True)

        try:
            resp = session.get(base_url, timeout=REQUEST_TIMEOUT, allow_redirects=True)
            http_status = resp.status_code
            html = resp.text if http_status == 200 else ""
            headers = dict(resp.headers)
        except Exception:
            http_status = 0
            html = ""
            headers = {}

        if http_status != 200 or not html:
            print(f"SKIP (HTTP {http_status})")
            pricing_records.append(
                {
                    "audited_at_utc": audited_at_utc,
                    "brand": brand,
                    "domain": domain,
                    "vertical": vertical,
                    "audit_status": f"unreachable_http_{http_status}",
                    "platform": "unknown",
                    "currency": "",
                    "catalog_source": "none",
                    "unique_products_sampled": 0,
                    "variants_sampled": 0,
                    "min_price": None,
                    "median_price": None,
                    "avg_price": None,
                    "max_price": None,
                    "discounted_variant_pct": None,
                    "avg_discount_depth_pct": None,
                    "out_of_stock_variant_pct": None,
                    "sitemap_entries": None,
                }
            )
            time.sleep(INTER_STORE_DELAY_SEC)
            continue

        reachable_stores += 1
        meta = detect_platform_and_theme(html, headers)
        apps = detect_apps(html)

        for app_name, app_cat in apps:
            app_counter[app_name] += 1
            app_categories[app_name] = app_cat

        cat_source = "none"
        catalog_rows: List[Dict[str, Any]] = []
        if meta["platform"] == "shopify":
            cat_source, catalog_rows = fetch_shopify_catalog(session, base_url)
        elif meta["platform"] == "woocommerce":
            cat_source, catalog_rows = fetch_woo_catalog(session, base_url)

        if not catalog_rows:
            fb_source, fb_rows = parse_jsonld_products(html)
            if fb_rows:
                cat_source, catalog_rows = fb_source, fb_rows

        cat_stats = summarize_catalog(catalog_rows)
        sitemap_count = estimate_sitemap_urls(session, base_url)

        audit_status = "ok_full" if catalog_rows else "ok_html_only_catalog_restricted"
        print(
            f"OK ({meta['platform']}, apps={len(apps)}, "
            f"skus={cat_stats['unique_products_sampled']}, src={cat_source})"
        )

        pricing_records.append(
            {
                "audited_at_utc": audited_at_utc,
                "brand": brand,
                "domain": domain,
                "vertical": vertical,
                "audit_status": audit_status,
                "platform": meta["platform"],
                "currency": meta["currency"],
                "catalog_source": cat_source,
                **cat_stats,
                "sitemap_entries": sitemap_count,
            }
        )

        cat_counts = Counter(cat for _, cat in apps)
        stack_records.append(
            {
                "audited_at_utc": audited_at_utc,
                "brand": brand,
                "domain": domain,
                "vertical": vertical,
                "platform": meta["platform"],
                "shopify_plus_signal": meta["is_shopify_plus_signal"],
                "theme_name": meta["theme_name"],
                "theme_store_id": meta["theme_store_id"],
                "total_apps_detected": len(apps),
                "email_sms_count": cat_counts.get("Email & SMS", 0),
                "reviews_ugc_count": cat_counts.get("Reviews & UGC", 0),
                "analytics_pixels_count": cat_counts.get("Analytics & Pixels", 0),
                "checkout_bnpl_count": cat_counts.get("Checkout & BNPL", 0),
                "detected_apps": "; ".join(name for name, _ in apps),
            }
        )

        time.sleep(INTER_STORE_DELAY_SEC)

    pricing_df = pd.DataFrame(pricing_records)
    stack_df = pd.DataFrame(stack_records)

    ranking_rows = []
    denom = max(reachable_stores, 1)
    for app_name, count in app_counter.most_common():
        ranking_rows.append(
            {
                "app_name": app_name,
                "category": app_categories.get(app_name, "Other"),
                "stores_detected": count,
                "reachable_stores_audited": reachable_stores,
                "adoption_pct": round((count / denom) * 100.0, 1),
            }
        )
    ranking_df = pd.DataFrame(ranking_rows)

    return pricing_df, stack_df, ranking_df, audited_at_utc


# ---------------------------------------------------------------------------
# 5. Publication-Grade English Charts (300 DPI)
# ---------------------------------------------------------------------------

def generate_charts(pricing_df: pd.DataFrame, stack_df: pd.DataFrame, ranking_df: pd.DataFrame) -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.edgecolor": "#cbd5e1",
            "axes.linewidth": 0.8,
            "figure.facecolor": "#ffffff",
            "axes.facecolor": "#ffffff",
        }
    )

    # Chart 1: Top 15 Storefront Apps & Pixels Adoption (%)
    if not ranking_df.empty:
        top15 = ranking_df.head(15).iloc[::-1]
        fig, ax = plt.subplots(figsize=(10, 6.2))
        bars = ax.barh(top15["app_name"], top15["adoption_pct"], color="#2563eb", height=0.68)
        ax.set_xlabel("Adoption Rate Across Reachable DTC Storefronts (%)", fontsize=11, color="#1e293b")
        ax.set_title(
            "Top 15 Detected Storefront Apps, Pixels & Checkout Tools (Public DTC Benchmark)",
            fontsize=13,
            fontweight="bold",
            color="#0f172a",
            pad=14,
        )
        ax.set_xlim(0, min(108, max(top15["adoption_pct"].max() * 1.18, 25)))
        ax.grid(axis="x", linestyle="--", alpha=0.35, color="#94a3b8")
        ax.set_axisbelow(True)
        for bar, pct, cnt in zip(bars, top15["adoption_pct"], top15["stores_detected"]):
            ax.text(
                bar.get_width() + 1.2,
                bar.get_y() + bar.get_height() / 2,
                f"{pct:.1f}% ({cnt})",
                va="center",
                fontsize=9.5,
                color="#334155",
            )
        plt.tight_layout()
        fig.savefig(OUTPUT_DIR / "chart_1_top_shopify_apps_adoption.png", dpi=300)
        plt.close(fig)

    # Chart 2: Median Price & Discount/OOS Shares by Vertical
    valid_cat = pricing_df[pricing_df["variants_sampled"] > 0].copy()
    if not valid_cat.empty:
        by_vert = (
            valid_cat.groupby("vertical")
            .agg(
                median_price=("median_price", "median"),
                discounted_pct=("discounted_variant_pct", "mean"),
                oos_pct=("out_of_stock_variant_pct", "mean"),
                stores=("brand", "count"),
            )
            .reset_index()
        )
        fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.2))

        axes[0].barh(by_vert["vertical"], by_vert["median_price"].fillna(0), color="#0f766e", height=0.55)
        axes[0].set_title("Median Catalog Price by Vertical (USD)", fontsize=11.5, fontweight="bold", color="#0f172a")
        axes[0].set_xlabel("Median Unit Price ($)", fontsize=10, color="#334155")
        axes[0].grid(axis="x", linestyle="--", alpha=0.35)
        axes[0].set_axisbelow(True)

        y_pos = range(len(by_vert))
        axes[1].barh([y + 0.18 for y in y_pos], by_vert["discounted_pct"].fillna(0), height=0.34, label="Discounted Variants (%)", color="#4f46e5")
        axes[1].barh([y - 0.18 for y in y_pos], by_vert["oos_pct"].fillna(0), height=0.34, label="Out-of-Stock Variants (%)", color="#e11d48")
        axes[1].set_yticks(list(y_pos))
        axes[1].set_yticklabels(by_vert["vertical"])
        axes[1].set_title("Avg Discounted vs. Out-of-Stock Variant Share (%)", fontsize=11.5, fontweight="bold", color="#0f172a")
        axes[1].set_xlabel("Share of Sampled Variants (%)", fontsize=10, color="#334155")
        axes[1].legend(frameon=False, fontsize=9.5)
        axes[1].grid(axis="x", linestyle="--", alpha=0.35)
        axes[1].set_axisbelow(True)

        plt.tight_layout()
        fig.savefig(OUTPUT_DIR / "chart_2_pricing_and_discount_distribution.png", dpi=300)
        plt.close(fig)

    # Chart 3: Storefront Tech-Stack Density (Total Detected Integrations per Store)
    if not stack_df.empty:
        by_vert_stack = (
            stack_df.groupby("vertical")["total_apps_detected"]
            .mean()
            .sort_values()
            .reset_index()
        )
        fig, ax = plt.subplots(figsize=(9.5, 4.8))
        bars = ax.barh(by_vert_stack["vertical"], by_vert_stack["total_apps_detected"], color="#7c3aed", height=0.55)
        ax.set_title("Average Publicly Detected Apps & Pixels per Storefront by Vertical", fontsize=12.5, fontweight="bold", color="#0f172a", pad=12)
        ax.set_xlabel("Average Detected Third-Party Integrations per Store", fontsize=10.5, color="#334155")
        ax.set_xlim(0, max(by_vert_stack["total_apps_detected"].max() * 1.18, 2.0))
        ax.grid(axis="x", linestyle="--", alpha=0.35)
        ax.set_axisbelow(True)
        for bar, val in zip(bars, by_vert_stack["total_apps_detected"]):
            ax.text(bar.get_width() + 0.15, bar.get_y() + bar.get_height() / 2, f"{val:.1f}", va="center", fontsize=10, color="#1e293b")
        plt.tight_layout()
        fig.savefig(OUTPUT_DIR / "chart_3_app_bloat_by_category.png", dpi=300)
        plt.close(fig)


# ---------------------------------------------------------------------------
# 6. Markdown Summary Export (Pure English GFM)
# ---------------------------------------------------------------------------

def build_markdown_summary(
    pricing_df: pd.DataFrame,
    stack_df: pd.DataFrame,
    ranking_df: pd.DataFrame,
    audited_at_utc: str,
) -> str:
    total_stores = len(pricing_df)
    reachable = len(stack_df)
    shopify_count = int((stack_df["platform"] == "shopify").sum()) if not stack_df.empty else 0
    catalog_open = pricing_df[pricing_df["variants_sampled"] > 0]
    total_variants = int(catalog_open["variants_sampled"].sum()) if not catalog_open.empty else 0
    avg_apps = round(float(stack_df["total_apps_detected"].mean()), 2) if not stack_df.empty else 0.0
    median_apps = round(float(stack_df["total_apps_detected"].median()), 1) if not stack_df.empty else 0.0
    avg_oos = round(float(catalog_open["out_of_stock_variant_pct"].mean()), 2) if not catalog_open.empty else 0.0
    avg_disc = round(float(catalog_open["discounted_variant_pct"].mean()), 2) if not catalog_open.empty else 0.0

    lines: List[str] = [
        "# Public DTC & Shopify Storefront Benchmark Summary (Wave 7)",
        "",
        f"> **Audited At (UTC)**: `{audited_at_utc}` · **Cohort Size**: `{total_stores}` public DTC brands · **Reachable**: `{reachable}` · **Public Catalog Accessible**: `{len(catalog_open)}` (`{total_variants}` variants sampled)",
        "",
        "## 1. Headline Quantitative Takeaways",
        "",
        f"- **Shopify Dominance in Cohort**: `{shopify_count}/{reachable}` reachable storefronts expose Shopify storefront signals.",
        f"- **Storefront App & Pixel Density**: Average `{avg_apps}` integrations per store (median `{median_apps}`).",
        f"- **Public Catalog Accessibility**: `{len(catalog_open)}/{reachable}` reachable storefronts returned public product catalog feeds (`/products.json`, WooCommerce Store API, or Schema.org JSON-LD); the rest restricted public feed access.",
        f"- **Out-of-Stock Variant Rate**: Mean `{avg_oos}%` of sampled variants across catalog-accessible stores were out of stock at audit time.",
        f"- **Active Promotional Discounting**: Mean `{avg_disc}%` of sampled variants carried a valid `compare_at_price > price` markdown.",
        "",
        "## 2. Top 15 Storefront Apps, Pixels & Checkout Tools",
        "",
        "| Rank | App / Tool | Category | Stores Detected | Adoption % |",
        "| :---: | :--- | :--- | :---: | :---: |",
    ]

    for rank, row in enumerate(ranking_df.head(15).itertuples(index=False), start=1):
        lines.append(
            f"| {rank} | **{row.app_name}** | {row.category} | {row.stores_detected}/{row.reachable_stores_audited} | **{row.adoption_pct:.1f}%** |"
        )

    lines.extend(
        [
            "",
            "## 3. Store-Level Catalog & Pricing Snapshot (Accessible Feeds Only)",
            "",
            "| Brand | Domain | Vertical | Platform | Source | SKUs | Variants | Median Price | Discounted % | OOS % |",
            "| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )

    for row in catalog_open.sort_values(by="variants_sampled", ascending=False).itertuples(index=False):
        med = f"${row.median_price:.2f}" if pd.notna(row.median_price) else "—"
        disc = f"{row.discounted_variant_pct:.1f}%" if pd.notna(row.discounted_variant_pct) else "—"
        oos = f"{row.out_of_stock_variant_pct:.1f}%" if pd.notna(row.out_of_stock_variant_pct) else "—"
        lines.append(
            f"| {row.brand} | `{row.domain}` | {row.vertical} | `{row.platform}` | `{row.catalog_source}` | "
            f"{row.unique_products_sampled} | {row.variants_sampled} | {med} | {disc} | {oos} |"
        )

    return "\n".join(lines) + "\n"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    pricing_df, stack_df, ranking_df, audited_at_utc = audit_all_stores()

    # UTF-8 BOM CSVs for clean Excel/Sheets import
    pricing_df.to_csv(OUTPUT_DIR / "storepulse_dtc_pricing_stock_benchmark.csv", index=False, encoding="utf-8-sig")
    pricing_df.to_json(OUTPUT_DIR / "storepulse_dtc_pricing_stock_benchmark.json", orient="records", indent=2)
    stack_df.to_csv(OUTPUT_DIR / "shopstack_shopify_tech_stack_benchmark.csv", index=False, encoding="utf-8-sig")
    ranking_df.to_csv(OUTPUT_DIR / "shopstack_app_adoption_ranking.csv", index=False, encoding="utf-8-sig")

    summary_md = build_markdown_summary(pricing_df, stack_df, ranking_df, audited_at_utc)
    (OUTPUT_DIR / "benchmark_summary_tables.md").write_text(summary_md, encoding="utf-8")

    generate_charts(pricing_df, stack_df, ranking_df)

    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in sorted(OUTPUT_DIR.iterdir()):
            if file_path.is_file():
                zf.write(file_path, arcname=file_path.name)

    print(f"\n[DONE] Bundle written to: {ZIP_PATH.resolve()}")
    print("[FILES]", ", ".join(p.name for p in sorted(OUTPUT_DIR.iterdir())))

    # Trigger automatic download when executed inside Google Colab
    try:
        from google.colab import files  # type: ignore
        files.download(str(ZIP_PATH))
    except ImportError:
        pass


if __name__ == "__main__":
    main()
