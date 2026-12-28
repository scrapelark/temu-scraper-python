"""Product research: the best sellers on Temu for a few keywords, ranked by the number sold.

Run: python best_sellers.py
"""

from temu_scraper import run_temu, save_csv, show

KEYWORDS = ["phone case", "desk lamp", "dog toys"]
MAX_RESULTS = 40  # the Top sales list of each keyword, $0.0015 a product
MIN_SOLD = 1000  # only products that already sell
MAX_PRICE = None  # for example 10, in pounds

COLUMNS = [
    "sold", "soldText", "price", "originalPrice", "discountPercentage", "currency", "rating", "reviewCount",
    "keywords", "title", "productUrl", "productId",
]

products, _ = run_temu({"searchQueries": KEYWORDS, "maxResults": MAX_RESULTS, "sort": "top_sales"})

# The same product can come up for several keywords: keep it once and list its keywords.
best = {}
for p in products:
    if (p.get("sold") or 0) < MIN_SOLD or (MAX_PRICE is not None and (p.get("price") or 0) > MAX_PRICE):
        continue
    product = best.setdefault(p["productId"], {**p, "keywords": []})
    if p["searchQuery"] not in product["keywords"]:
        product["keywords"].append(p["searchQuery"])
for product in best.values():
    product["keywords"] = ", ".join(product["keywords"])

# `sold` is the number behind Temu's text: "9.8K+ sold" is 9800. Sort on it across the keywords.
ranked = sorted(best.values(), key=lambda p: p.get("sold") or 0, reverse=True)

print(f"{'Sold':>8} {'Price':>7} {'Was':>7} {'Stars':>5} {'Reviews':>7}  {'Keyword':<12} Title")
for p in ranked[:20]:
    print(
        f"{show(p.get('sold')):>8} {show(p['price'], 2):>7} {show(p.get('originalPrice'), 2):>7}"
        f" {show(p.get('rating'), 1):>5} {show(p.get('reviewCount')):>7}  {p['keywords'][:12]:<12} {p['title'][:50]}"
    )

save_csv("best_sellers.csv", ranked, COLUMNS)
